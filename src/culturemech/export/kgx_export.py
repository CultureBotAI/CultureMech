"""
KGX edge exporter for CultureMech.

Transforms media recipe YAML files into KGX-format edges for the knowledge graph.
Follows the dismech pattern and cmm-ai-automation semantic modeling.

Semantic Model (following cmm-ai-automation):
==============================================

Primary Edges:
--------------
1. Organism (NCBITaxon) → grows_in_medium (METPO:2000517) → Medium
   - Subject: Organism/Taxon
   - Predicate: METPO:2000517 (grows in)
   - Object: Medium
   - Qualifiers: strain, growth_phase

2. Medium → has_part (biolink:has_part) → Solution
   - Subject: Medium
   - Predicate: biolink:has_part
   - Object: Solution
   - Qualifiers: concentration (volume added)

3. Solution → has_part (biolink:has_part) → Ingredient (MIM-resolved identity)
   - Subject: Solution
   - Predicate: biolink:has_part
   - Object: Ingredient (MIM-resolved ontology or registry CURIE)
   - Qualifiers: concentration, role

4. Medium → has_part (biolink:has_part) → Ingredient (MIM-resolved identity)
   - Subject: Medium
   - Predicate: biolink:has_part
   - Object: Ingredient (MIM-resolved ontology or registry CURIE)
   - Qualifiers: concentration, role

5. Medium → has_attribute (biolink:has_attribute) → Medium Type
   - Subject: Medium
   - Predicate: biolink:has_attribute
   - Object: Type node (e.g., CultureMech:medium_type_COMPLEX)
   - Qualifiers: attribute_type = "medium_type"

Legacy Edges (for backward compatibility):
-------------------------------------------
6. Medium → has_application → Use case
7. Medium → has_physical_state → State
8. Dataset → uses_medium → Medium
9. Medium → has_database_reference → Database ID
10. Variant → variant_of → Base Medium
"""

import hashlib
import os
import re
import uuid
import warnings
from collections.abc import Callable, Iterator, Mapping
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from culturemech import recipe_ingredients
from culturemech.ingredients.mim_label_index import GroundingDecision, resolve_ingredient
from culturemech.ingredients.source_conflicts import JCM1503_HOLD, jcm1503_hold_matches
from culturemech.utils.volume_units import unsupported_volume_fraction

try:
    import koza
    from koza import KozaTransform

    KOZA_AVAILABLE = True
except ImportError:
    KOZA_AVAILABLE = False
    print("Warning: Koza not installed. Install with: pip install koza")

# No biolink import. The export used to route every edge through
# `biolink_model`'s `Association`, which is exactly what broke it: that class
# declares `qualifiers: list[str] | None`, so each of our qualifier dicts raised
# and the edge was dropped. Rows are plain dataclasses now (see `Node` and
# `Edge`), the biolink vocabulary lives in the category and predicate strings,
# and the module no longer needs the package at import time.

KNOWLEDGE_SOURCE = "infores:culturemech"
# The one CURIE prefix for every id this export mints. Record nodes carry the
# record's own `CultureMech:NNNNNN`, so the auxiliary nodes use the same prefix
# rather than a lower-cased twin of it (#440). The schema's `culturemech:` is the
# LinkML class-URI prefix, a different artifact; both expand to
# https://w3id.org/culturemech/, which is the mapping kg-microbe should register.
PREFIX = "CultureMech"
NAMESPACE_UUID = uuid.uuid5(uuid.NAMESPACE_URL, "https://w3id.org/culturemech")

# A standalone stock-solution record is recognised by the same two explicit
# signals scripts/record_kinds.py uses: a curated `record_kind: SOLUTION`, or an
# upstream solution id in `term.id`. Shape heuristics would also match malformed
# media, so neither side uses them.
_SOLUTION_TERM_PREFIXES = ("mediadive.solution:", "MediaIngredientMech:")


def record_node_id(record: dict[str, Any]) -> str:
    """The node id for a record: its own permanent CultureMech identifier.

    Until #438 this was ``culturemech:{sanitized name}``, and node emission dedupes
    on id, so records sharing a name collapsed into one node with merged edges:
    3,181 media and 4,787 solutions on the 2026-09-09 corpus. The 4,784 MediaDive
    solution records carry ``preferred_term`` and no ``name`` at all, so every one
    of them sanitized to the empty string and none emitted a node.

    ``id`` is required by the schema, immutable, never reused, and pinned by
    ``just check-id-catalog``; it is the only identifier a node can safely carry.
    A record without one is a data error, not a case to paper over with a name.
    """
    record_id = record.get("id")
    if not isinstance(record_id, str) or not record_id.strip():
        raise ValueError(
            f"record has no id (name={record.get('name')!r}, "
            f"preferred_term={record.get('preferred_term')!r}); every record must "
            "carry its permanent CultureMech identifier"
        )
    return record_id.strip()


def record_label(record: dict[str, Any]) -> str:
    """Display label: ``name`` for media, ``preferred_term`` for solution records."""
    for key in ("name", "preferred_term", "original_name"):
        value = record.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return record_node_id(record)


def is_solution_record(record: dict[str, Any]) -> bool:
    """True for a standalone stock-solution record (see scripts/record_kinds.py)."""
    if record.get("record_kind") == "SOLUTION":
        return True
    term = record.get("term")
    tid = term.get("id") if isinstance(term, dict) else None
    return isinstance(tid, str) and tid.startswith(_SOLUTION_TERM_PREFIXES)


# Predicates following cmm-ai-automation schema
GROWS_IN_MEDIUM = "METPO:2000517"  # grows in
HAS_PART = "biolink:has_part"  # For medium→ingredient, solution→ingredient
HAS_SOLUTION_COMPONENT = "biolink:has_part"  # For medium→solution (also uses has_part)


# ================================================================
# PURE TRANSFORM FUNCTION (testable without Koza)
# ================================================================


IngredientResolver = Callable[[Mapping[str, Any]], GroundingDecision]


def transform(
    record: dict[str, Any],
    ingredient_resolver: IngredientResolver = resolve_ingredient,
) -> Iterator[dict[str, Any]]:
    """
    Pure transform function - testable without Koza.

    Extracts edges from a media recipe following cmm-ai-automation semantic modeling:
    1. organism → medium (grows_in_medium: METPO:2000517)
    2. medium → solution (has_part)
    3. solution → ingredient (has_part)
    4. medium → ingredient (has_part); a solution record's own composition too
    5. medium → type (as node attribute via has_attribute)
    6. Medium → has_application → Use case (legacy)
    7. Medium → has_physical_state → State (legacy)
    8. Dataset → uses_medium → Medium (legacy)
    9. Medium → has_database_reference → Database ID (legacy)
    10. Variant → variant_of → Base Medium (legacy)
    """
    medium_id = record_node_id(record)
    held_stock = None
    if medium_id == JCM1503_HOLD[0]:
        if not jcm1503_hold_matches(record):
            raise ValueError("JCM1503 held ingredient changed or moved; review MIM #1241")
        held_stock = record["solutions"][1]

    # NEW: Edge Type 1: Organism → Medium (grows_in_medium)
    for organism in record.get("target_organisms", []):
        edge = organism_grows_in_medium_edge(organism, medium_id)
        if edge:
            yield edge

    # NEW: Edge Type 2: Medium → Solution (has_solution_component)
    for parent_id, solution, target, minted in _walk_solutions(record, medium_id):
        edge = medium_to_solution_edge(parent_id, solution, target)
        if edge:
            yield edge

        # Shared records export their own composition. Only inline nodes and
        # copy-specific additions need ingredient edges here.
        if not minted:
            continue
        for index, ingredient in enumerate(solution.get("composition", [])):
            # Withhold this occurrence only. Another recipe can support the same edge.
            if (
                held_stock is not None
                and solution["_source_stock"] is held_stock
                and index == JCM1503_HOLD[2]
                and ingredient is held_stock["composition"][JCM1503_HOLD[2]]
            ):
                continue
            edge = solution_to_ingredient_edge(
                target, ingredient, ingredient_resolver=ingredient_resolver
            )
            if edge:
                yield edge

    # Edge Type 4: direct medium ingredients or the stock's own composition (#442, #444).
    for ingredient in recipe_ingredients.ingredient_rows(record):
        edge = medium_to_ingredient_edge(
            medium_id, ingredient, ingredient_resolver=ingredient_resolver
        )
        if edge:
            yield edge

    # NEW: Edge Type 5: Medium → Type (as node attribute). A medium's attribute,
    # so a stock-solution record (202 carry a medium_type) does not get one (#442).
    medium_type = record.get("medium_type")
    if medium_type and not is_solution_record(record):
        edge = medium_to_type_edge(medium_id, medium_type)
        if edge:
            yield edge

    # LEGACY: Edge Type 6: Medium → Applications
    for application in record.get("applications", []):
        edge = application_to_edge(medium_id, application)
        if edge:
            yield edge

    # LEGACY: Edge Type 7: Medium → Physical State
    physical_state = record.get("physical_state")
    if physical_state:
        edge = physical_state_to_edge(medium_id, physical_state)
        if edge:
            yield edge

    # LEGACY: Edge Type 8: Dataset → Medium
    for dataset in record.get("datasets", []):
        edge = dataset_to_edge(medium_id, dataset)
        if edge:
            yield edge

    # LEGACY: Edge Type 9: Medium → Database Reference
    media_term = record.get("media_term", {})
    if media_term.get("term"):
        edge = database_reference_to_edge(medium_id, media_term["term"])
        if edge:
            yield edge

    # LEGACY: Edge Type 10: Variant → Base Medium
    for variant in record.get("variants", []):
        edge = variant_to_edge(medium_id, variant)
        if edge:
            yield edge

    # Edge Type 11: Curated UniProt Protein Examples (#659)
    seen_protein_edge_ids: set[str] = set()
    for example, inherited_cofactor_id, inherited_substrate_id in _iter_protein_examples_for_export(
        record
    ):
        for edge in protein_example_to_edges(
            medium_id,
            example,
            inherited_cofactor_id=inherited_cofactor_id,
            inherited_substrate_id=inherited_substrate_id,
        ):
            edge_id = edge.get("id")
            if edge_id in seen_protein_edge_ids:
                continue
            if edge_id:
                seen_protein_edge_ids.add(edge_id)
            yield edge

    # Edge Type 12: Curated Growth-Media Causal Graphs (#658)
    seen_causal_edge_ids: set[str] = set()
    for causal_edge, inherited_organism_id in _iter_causal_edges_for_export(record):
        for edge in causal_edge_to_edges(
            medium_id,
            causal_edge,
            inherited_organism_id=inherited_organism_id,
        ):
            edge_id = edge.get("id")
            if edge_id in seen_causal_edge_ids:
                continue
            if edge_id:
                seen_causal_edge_ids.add(edge_id)
            yield edge


# ================================================================
# NODE EXTRACTION (#294)
# ================================================================
#
# The transform used to yield edges only, so every id CultureMech mints itself
# was a dangling reference in any nodes.tsv — four of the five distinct ids in a
# single lb_broth record.
#
# We declare nodes for the six id shapes we mint and NOTHING else. CHEBI,
# NCBITaxon, MICRO, FOODON and TOGO objects are supplied by KG-Microbe's ontology
# ingests, which carry the authoritative labels; minting half-populated rows for
# them here would put a competing, name-less node into the merge.
#
# Categories are taken from the consumer rather than invented. kg-microbe fixes
# them in kg_microbe/transform_utils/constants.py, and a medium node that does
# not match what the loader expects is worse than no node at all.

GROWTH_MEDIUM = "biolink:GrowthMedium"
CHEMICAL_MIXTURE = "biolink:ChemicalMixture"
COMPLEX_MOLECULAR_MIXTURE = "biolink:ComplexMolecularMixture"
ATTRIBUTE = "biolink:Attribute"
PROTEIN = "biolink:Protein"

# medium_type -> (medium node category, medium-type node category), mirroring
# kg-microbe's MEDIUM_DEFINED_CATEGORY / MEDIUM_COMPLEX_CATEGORY pair. Values
# outside this table (BUFFER, NEGATIVE_CONTROL, and the functional-role values
# MediumTypeEnum still permits) fall back to the generic categories rather than
# guessing at a composition they do not assert.
_MEDIUM_TYPE_CATEGORIES = {
    "DEFINED": ([GROWTH_MEDIUM, CHEMICAL_MIXTURE], [CHEMICAL_MIXTURE]),
    "COMPLEX": ([GROWTH_MEDIUM, COMPLEX_MOLECULAR_MIXTURE], [COMPLEX_MOLECULAR_MIXTURE]),
}
_DEFAULT_MEDIUM_CATEGORY = [GROWTH_MEDIUM]
_DEFAULT_MEDIUM_TYPE_CATEGORY = [CHEMICAL_MIXTURE]


@dataclass
class Node:
    """A KGX node row.

    Deliberately a plain dataclass rather than a biolink pydantic model. The
    installed biolink_model has no ``GrowthMedium`` class, and its classes pin
    ``category`` to a per-class literal, so ``NamedThing(category=[...])`` raises
    for every value we need. Koza supports this: ``KGXConverter.convert_node``
    falls back to ``asdict()`` for non-BaseModel entities, and ``split_entities``
    classifies anything carrying ``id`` and ``name`` (and no
    subject/predicate/object) as a node.
    """

    id: str
    category: list[str]
    name: str
    provided_by: str = KNOWLEDGE_SOURCE


# Qualifier CURIE -> KGX column. The transform models qualifiers as
# `{"qualifier_type_id": ..., "qualifier_value": ...}` dicts, which is the
# in-memory shape the unit tests assert on, but biolink's `Association.qualifiers`
# is `list[str] | None` — so `Association(**edge_dict)` raised for every qualified
# edge and the wrapper swallowed it with a print. The koza path had never run, so
# nobody saw it: a 249-record canary produced 10 edges out of ~1,500.
#
# Flattening into named columns rather than stuffing `key=value` strings into
# `qualifiers` keeps the values usable from a TSV, which is the point of the
# export.
_QUALIFIER_COLUMNS = {
    "biolink:concentration": "concentration",
    "biolink:role": "role",
    "biolink:strain": "strain",
    "biolink:growth_phase": "growth_phase",
    "biolink:attribute_type": "attribute_type",
    "biolink:relationship_type": "relationship_type",
}


@dataclass
class Edge:
    """A KGX edge row, with qualifiers flattened into columns.

    A plain dataclass for the same reason as ``Node``: koza's
    ``convert_association`` falls back to ``asdict()`` for non-BaseModel
    entities, and ``split_entities`` classifies anything with
    subject/object/predicate as an edge. Going through biolink's ``Association``
    would drop every qualified edge.
    """

    id: str
    subject: str
    predicate: str
    object: str
    category: str = "biolink:Association"
    primary_knowledge_source: str = KNOWLEDGE_SOURCE
    knowledge_level: str = "knowledge_assertion"
    agent_type: str = "manual_validation_of_automated_agent"
    publications: list[str] | None = None
    concentration: str | None = None
    # The quantity as two typed columns, the shape kg-microbe already ingests
    # from the MediaDive transform (#445). `concentration` keeps the joined
    # string for one release so no reader breaks on the same day.
    value: str | None = None
    unit: str | None = None
    role: str | None = None
    strain: str | None = None
    growth_phase: str | None = None
    attribute_type: str | None = None
    relationship_type: str | None = None


def to_edge(edge_dict: dict[str, Any]) -> Edge:
    """Turn one ``transform`` dict into a writable KGX edge row.

    Unknown qualifier types are dropped rather than silently mangled into an
    existing column; ``_QUALIFIER_COLUMNS`` is the declared contract and
    ``test_every_qualifier_type_has_a_column`` fails if the transform grows a
    type this does not cover.
    """
    columns: dict[str, Any] = {}
    for qualifier in edge_dict.get("qualifiers") or []:
        column = _QUALIFIER_COLUMNS.get(qualifier.get("qualifier_type_id", ""))
        if column:
            columns[column] = qualifier.get("qualifier_value")
    return Edge(
        id=edge_dict["id"],
        subject=edge_dict["subject"],
        predicate=edge_dict["predicate"],
        object=edge_dict["object"],
        publications=edge_dict.get("publications") or None,
        value=edge_dict.get("value"),
        unit=edge_dict.get("unit"),
        **columns,
    )


def nodes(record: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Every node this record mints, as dicts. Companion to ``transform``.

    Yields duplicates across records by design — ``CultureMech:medium_type_COMPLEX``
    belongs to all 8,850 COMPLEX media. Deduplication is the writer's job (see
    ``koza_transform``), because it is a property of the run, not of the record.
    """
    medium_id = record_node_id(record)
    name = record_label(record)
    medium_type = record.get("medium_type")

    medium_category, type_category = _MEDIUM_TYPE_CATEGORIES.get(
        str(medium_type or ""),
        (_DEFAULT_MEDIUM_CATEGORY, _DEFAULT_MEDIUM_TYPE_CATEGORY),
    )
    # A stock-solution record is a mixture, not a growth medium, matching the
    # `mediadive.solution:*` nodes kg-microbe already carries (#374).
    solution = is_solution_record(record)
    if solution:
        medium_category = [CHEMICAL_MIXTURE]

    yield asdict(Node(id=medium_id, category=medium_category, name=name))

    if medium_type and not solution:
        yield asdict(
            Node(
                id=f"{PREFIX}:medium_type_{medium_type}",
                category=type_category,
                name=str(medium_type),
            )
        )

    for _parent_id, solution, target, minted in _walk_solutions(record, medium_id):
        if minted:
            yield asdict(
                Node(
                    id=target,
                    category=[CHEMICAL_MIXTURE],
                    name=_stock_label(solution),
                )
            )

    for application in record.get("applications", []) or []:
        if application:
            yield asdict(
                Node(
                    id=f"{PREFIX}:application_{_sanitize_id(str(application))}",
                    category=[ATTRIBUTE],
                    name=str(application),
                )
            )

    physical_state = record.get("physical_state")
    if physical_state:
        yield asdict(
            Node(
                id=f"{PREFIX}:state_{str(physical_state).lower()}",
                category=[ATTRIBUTE],
                name=str(physical_state),
            )
        )

    # A variant is itself a medium, so it takes the generic medium category — the
    # variant entry carries no medium_type of its own to refine it with.
    for variant in record.get("variants", []) or []:
        variant_name = variant.get("name")
        if variant_name:
            yield asdict(
                Node(
                    id=f"{PREFIX}:variant_{_sanitize_id(str(variant_name))}",
                    category=_DEFAULT_MEDIUM_CATEGORY,
                    name=str(variant_name),
                )
            )

    seen_proteins: set[str] = set()
    for example, _cofactor_id, _substrate_id in _iter_protein_examples_for_export(record):
        uniprot_id = _get_term_id(example, ["uniprot_term", "id"])
        uniprot_label = _get_term_id(example, ["uniprot_term", "label"])
        if uniprot_id and uniprot_id not in seen_proteins:
            seen_proteins.add(uniprot_id)
            yield asdict(
                Node(
                    id=uniprot_id,
                    category=[PROTEIN],
                    name=str(uniprot_label or uniprot_id),
                )
            )

    for causal_edge, _organism_id in _iter_causal_edges_for_export(record):
        for pt in causal_edge.get("protein_terms") or []:
            if not isinstance(pt, dict):
                continue
            uniprot_id = pt.get("id")
            uniprot_label = pt.get("label")
            if uniprot_id and uniprot_id not in seen_proteins:
                seen_proteins.add(uniprot_id)
                yield asdict(
                    Node(
                        id=uniprot_id,
                        category=[PROTEIN],
                        name=str(uniprot_label or uniprot_id),
                    )
                )


# ================================================================
# EDGE EXTRACTION FUNCTIONS (following cmm-ai-automation semantic model)
# ================================================================


def organism_grows_in_medium_edge(organism: dict, medium_id: str) -> dict | None:
    """
    Organism (NCBITaxon) → grows_in_medium (METPO:2000517) → Medium

    Following cmm-ai-automation pattern:
    - subject: organism (NCBITaxon ID from organism.term.id)
    - predicate: METPO:2000517 (grows in)
    - object: medium (culturemech ID)

    Data preserved: Organism ID, strain info (as qualifier), evidence
    """
    if organism.get("scoped_to_variant"):
        warnings.warn(
            f"Omitting variant-scoped growth for {medium_id}: "
            f"{organism['scoped_to_variant']!r}; a parent-medium edge would broaden the evidence",
            RuntimeWarning,
            stacklevel=2,
        )
        return None
    org_id = _get_term_id(organism, ["term", "id"])
    if not org_id:
        return None

    qualifiers = []

    # Add strain as qualifier if present
    strain = organism.get("strain")
    if strain:
        qualifiers.append({"qualifier_type_id": "biolink:strain", "qualifier_value": strain})

    # Add growth phase as qualifier if present
    growth_phase = organism.get("growth_phase")
    if growth_phase:
        qualifiers.append(
            {"qualifier_type_id": "biolink:growth_phase", "qualifier_value": growth_phase}
        )

    pubs, _ = _format_evidence(organism.get("evidence"))

    return _make_association(
        subject=org_id,  # Organism is subject
        predicate=GROWS_IN_MEDIUM,  # METPO:2000517
        obj=medium_id,  # Medium is object
        qualifiers=qualifiers if qualifiers else None,
        publications=pubs if pubs else None,
    )


def medium_to_solution_edge(
    medium_id: str, solution: dict, solution_id: str | None = None
) -> dict | None:
    """
    Medium → has_solution_component (biolink:has_part) → Solution

    Following cmm-ai-automation pattern:
    - subject: medium
    - predicate: biolink:has_part
    - object: solution

    Qualifiers:
    - concentration: volume added per liter

    Data preserved: Solution reference, concentration
    """
    if solution_id is None:
        solution_id, _minted = nested_solution_target(solution)
    if not solution_id:
        return None

    qualifiers, value, unit = _quantity(solution.get("concentration"))

    return _make_association(
        subject=medium_id,
        predicate=HAS_SOLUTION_COMPONENT,  # biolink:has_part
        obj=solution_id,
        qualifiers=qualifiers if qualifiers else None,
        value=value,
        unit=unit,
    )


def solution_to_ingredient_edge(
    solution_id: str,
    ingredient: dict,
    ingredient_resolver: IngredientResolver = resolve_ingredient,
) -> dict | None:
    """
    Solution → has_part (biolink:has_part) → Ingredient (MIM-resolved identity)

    Following cmm-ai-automation pattern:
    - subject: solution
    - predicate: biolink:has_part
    - object: ingredient (ontology, registry, or curated identity)

    Qualifiers:
    - concentration: amount in solution
    - role: functional role

    Data preserved: Chemical ID, concentration, role
    """
    chem_id = _resolved_ingredient_id(ingredient, ingredient_resolver)
    if not chem_id:
        return None

    qualifiers, value, unit = _quantity(ingredient.get("concentration"))

    # Combine role tokens across the three facet slots (facet vocabulary
    # replaced the retired flat `role: IngredientRoleEnum` slot). Preserves
    # the biolink:role qualifier surface while sourcing from the new schema.
    roles = []
    for slot in ("nutritional_roles", "physicochemical_roles", "cellular_metabolic_roles"):
        slot_values = ingredient.get(slot) or []
        if isinstance(slot_values, list):
            roles.extend(slot_values)
        else:
            roles.append(slot_values)
    if roles:
        qualifiers.append(
            {"qualifier_type_id": "biolink:role", "qualifier_value": ", ".join(roles)}
        )

    pubs, _ = _format_evidence(ingredient.get("evidence"))

    return _make_association(
        subject=solution_id,
        predicate=HAS_PART,  # biolink:has_part
        obj=chem_id,
        qualifiers=qualifiers if qualifiers else None,
        value=value,
        unit=unit,
        publications=pubs if pubs else None,
    )


def medium_to_ingredient_edge(
    medium_id: str,
    ingredient: dict,
    ingredient_resolver: IngredientResolver = resolve_ingredient,
) -> dict | None:
    """
    Medium → has_part (biolink:has_part) → Ingredient (MIM-resolved identity)

    Following cmm-ai-automation pattern (renamed from ingredient_to_edge):
    - subject: medium
    - predicate: biolink:has_part
    - object: ingredient (ontology, registry, or curated identity)

    Qualifiers:
    - concentration: amount
    - role: functional role

    Data preserved: Chemical ID, concentration, role
    Data lost: Supplier info, preparation notes, chemical formula
    """
    chem_id = _resolved_ingredient_id(ingredient, ingredient_resolver)
    if not chem_id:
        return None

    qualifiers, value, unit = _quantity(
        ingredient.get("concentration"), medium_id, ingredient.get("term")
    )

    # Combine role tokens across the three facet slots (facet vocabulary
    # replaced the retired flat `role: IngredientRoleEnum` slot). Preserves
    # the biolink:role qualifier surface while sourcing from the new schema.
    roles = []
    for slot in ("nutritional_roles", "physicochemical_roles", "cellular_metabolic_roles"):
        slot_values = ingredient.get(slot) or []
        if isinstance(slot_values, list):
            roles.extend(slot_values)
        else:
            roles.append(slot_values)
    if roles:
        qualifiers.append(
            {"qualifier_type_id": "biolink:role", "qualifier_value": ", ".join(roles)}
        )

    pubs, _ = _format_evidence(ingredient.get("evidence"))

    return _make_association(
        subject=medium_id,
        predicate=HAS_PART,  # biolink:has_part
        obj=chem_id,
        qualifiers=qualifiers if qualifiers else None,
        value=value,
        unit=unit,
        publications=pubs if pubs else None,
    )


def medium_to_type_edge(medium_id: str, medium_type: str) -> dict | None:
    """
    Medium → has_attribute → Medium Type

    Creates a type attribute node:
    - subject: medium
    - predicate: biolink:has_attribute
    - object: type node (e.g., CultureMech:medium_type_COMPLEX)

    Data preserved: Medium type classification (COMPLEX, DEFINED, etc.)
    """
    type_id = f"{PREFIX}:medium_type_{medium_type}"

    return _make_association(
        subject=medium_id,
        predicate="biolink:has_attribute",
        obj=type_id,
        qualifiers=[
            {"qualifier_type_id": "biolink:attribute_type", "qualifier_value": "medium_type"}
        ],
    )


def ingredient_to_edge(
    medium_id: str,
    ingredient: dict,
    ingredient_resolver: IngredientResolver = resolve_ingredient,
) -> dict | None:
    """
    Medium (CultureMech:000001) → has_part → Glucose (CHEBI:17234)

    Qualifiers:
    - concentration: 10 g/L

    Data preserved: Chemical ID, concentration
    Data lost: Supplier info, preparation notes, chemical formula
    """
    chem_id = _resolved_ingredient_id(ingredient, ingredient_resolver)
    if not chem_id:
        return None

    qualifiers, value, unit = _quantity(ingredient.get("concentration"))

    pubs, _ = _format_evidence(ingredient.get("evidence"))

    return _make_association(
        subject=medium_id,
        predicate="biolink:has_part",
        obj=chem_id,
        qualifiers=qualifiers if qualifiers else None,
        value=value,
        unit=unit,
        publications=pubs if pubs else None,
    )


def organism_to_edge(medium_id: str, organism: dict) -> dict | None:
    """
    LEGACY: Medium → supports_growth_of → Organism (NCBITaxon)

    NOTE: This function is deprecated. Use organism_grows_in_medium_edge() instead,
    which follows the cmm-ai-automation pattern with correct subject/object order:
    Organism → grows_in_medium (METPO:2000517) → Medium

    Data preserved: Organism ID, evidence
    Data lost: Strain, growth phase details
    """
    org_id = _get_term_id(organism, ["term", "id"])
    if not org_id:
        return None

    pubs, _ = _format_evidence(organism.get("evidence"))

    return _make_association(
        subject=medium_id,
        predicate="biolink:affects",  # Legacy predicate
        obj=org_id,
        publications=pubs if pubs else None,
    )


def application_to_edge(medium_id: str, application: str) -> dict | None:
    """
    Medium → has_application → Use case

    Data preserved: Application description
    """
    # Create a synthetic ID for the application
    app_id = f"{PREFIX}:application_{_sanitize_id(application)}"

    return _make_association(
        subject=medium_id,
        predicate="biolink:has_attribute",
        obj=app_id,
        qualifiers=[
            {"qualifier_type_id": "biolink:attribute_type", "qualifier_value": "application"}
        ],
    )


def physical_state_to_edge(medium_id: str, physical_state: str) -> dict | None:
    """
    Medium → has_physical_state → State

    Data preserved: Physical state
    """
    state_id = f"{PREFIX}:state_{physical_state.lower()}"

    return _make_association(
        subject=medium_id,
        predicate="biolink:has_attribute",
        obj=state_id,
        qualifiers=[
            {"qualifier_type_id": "biolink:attribute_type", "qualifier_value": "physical_state"}
        ],
    )


def dataset_to_edge(medium_id: str, dataset: dict) -> dict | None:
    """
    Dataset → uses_medium → Medium

    Data preserved: Dataset ID
    """
    dataset_id = dataset.get("dataset_id")
    if not dataset_id:
        return None

    return _make_association(
        subject=dataset_id,
        predicate="biolink:related_to",
        obj=medium_id,
        qualifiers=[
            {"qualifier_type_id": "biolink:relationship_type", "qualifier_value": "uses_medium"}
        ],
    )


def database_reference_to_edge(medium_id: str, term: dict) -> dict | None:
    """
    Medium → has_database_reference → Database ID

    Data preserved: DSMZ, TOGO, ATCC, NCIT identifiers
    """
    db_id = term.get("id")
    if not db_id:
        return None

    return _make_association(
        subject=medium_id,
        predicate="biolink:same_as",
        obj=db_id,
    )


def variant_to_edge(medium_id: str, variant: dict) -> dict | None:
    """
    Variant → variant_of → Base Medium

    Data preserved: Variant relationship
    """
    variant_name = variant.get("name")
    if not variant_name:
        return None

    variant_id = f"{PREFIX}:variant_{_sanitize_id(variant_name)}"

    return _make_association(
        subject=variant_id,
        predicate="biolink:subclass_of",
        obj=medium_id,
        qualifiers=[
            {"qualifier_type_id": "biolink:relationship_type", "qualifier_value": "variant_of"}
        ],
    )


def _iter_protein_examples_for_export(
    record: dict[str, Any],
) -> Iterator[tuple[dict[str, Any], str | None, str | None]]:
    """Yield (protein_example_dict, inherited_cofactor_id, inherited_substrate_id) across a record."""
    for example in record.get("protein_examples") or []:
        if isinstance(example, dict):
            yield example, None, None

    for organism in record.get("target_organisms") or []:
        if not isinstance(organism, dict):
            continue
        for example in organism.get("protein_examples") or []:
            if isinstance(example, dict):
                yield example, None, None
        for req in organism.get("cofactor_requirements") or []:
            if not isinstance(req, dict):
                continue
            cof = req.get("cofactor") if isinstance(req.get("cofactor"), dict) else {}
            cofactor_id = _get_term_id(cof, ["term", "id"]) or _get_term_id(
                req, ["cofactor_term", "id"]
            )
            for example in req.get("protein_examples") or []:
                if isinstance(example, dict):
                    yield example, cofactor_id, None
            for example in cof.get("protein_examples") or []:
                if isinstance(example, dict):
                    yield example, cofactor_id, None
        for transporter in organism.get("transporters") or []:
            if not isinstance(transporter, dict):
                continue
            sub_terms = transporter.get("substrate_terms") or []
            first_sub = sub_terms[0] if sub_terms and isinstance(sub_terms[0], dict) else {}
            substrate_id = first_sub.get("id") or _get_term_id(
                transporter, ["substrate_term", "id"]
            )
            for example in transporter.get("protein_examples") or []:
                if isinstance(example, dict):
                    yield example, None, substrate_id

    for cofactor in record.get("cofactors") or []:
        if not isinstance(cofactor, dict):
            continue
        cofactor_id = _get_term_id(cofactor, ["term", "id"]) or _get_term_id(
            cofactor, ["cofactor_term", "id"]
        )
        for example in cofactor.get("protein_examples") or []:
            if isinstance(example, dict):
                yield example, cofactor_id, None

    for transporter in record.get("transporters") or []:
        if not isinstance(transporter, dict):
            continue
        sub_terms = transporter.get("substrate_terms") or []
        first_sub = sub_terms[0] if sub_terms and isinstance(sub_terms[0], dict) else {}
        substrate_id = first_sub.get("id") or _get_term_id(transporter, ["substrate_term", "id"])
        for example in transporter.get("protein_examples") or []:
            if isinstance(example, dict):
                yield example, None, substrate_id

    for ing in recipe_ingredients.ingredient_rows(record):
        if not isinstance(ing, dict):
            continue
        for cof in ing.get("cofactors_provided") or []:
            if not isinstance(cof, dict):
                continue
            cofactor_id = _get_term_id(cof, ["term", "id"]) or _get_term_id(
                cof, ["cofactor_term", "id"]
            )
            for example in cof.get("protein_examples") or []:
                if isinstance(example, dict):
                    yield example, cofactor_id, None

    for sol in record.get("solutions") or []:
        if not isinstance(sol, dict):
            continue
        for comp in sol.get("composition") or []:
            if not isinstance(comp, dict):
                continue
            for cof in comp.get("cofactors_provided") or []:
                if not isinstance(cof, dict):
                    continue
                cofactor_id = _get_term_id(cof, ["term", "id"]) or _get_term_id(
                    cof, ["cofactor_term", "id"]
                )
                for example in cof.get("protein_examples") or []:
                    if isinstance(example, dict):
                        yield example, cofactor_id, None


def protein_example_to_edges(
    medium_id: str,
    example: dict[str, Any],
    *,
    inherited_cofactor_id: str | None = None,
    inherited_substrate_id: str | None = None,
) -> Iterator[dict[str, Any]]:
    """Emit KGX edges for a curated ProteinExample (#659).

    Emits:
    - Medium (CultureMech) -> biolink:related_to -> Protein (UniProtKB)
    - Protein (UniProtKB) -> biolink:in_taxon -> Organism (NCBITaxon)
    - Protein (UniProtKB) -> biolink:interacts_with -> Cofactor (CHEBI), if present
    - Protein (UniProtKB) -> biolink:interacts_with -> Substrate (CHEBI), if present
    """
    uniprot_id = _get_term_id(example, ["uniprot_term", "id"])
    if not uniprot_id:
        return

    organism_id = _get_term_id(example, ["organism_term", "id"])
    cofactor_id = _get_term_id(example, ["cofactor_term", "id"]) or inherited_cofactor_id
    substrate_id = _get_term_id(example, ["substrate_term", "id"]) or inherited_substrate_id

    pubs, _ = _format_evidence(example.get("evidence"))
    publications = pubs if pubs else None

    role_qualifiers: list[dict[str, str]] = []
    functional_role = example.get("functional_role")
    if isinstance(functional_role, str) and functional_role.strip():
        role_qualifiers.append(
            {"qualifier_type_id": "biolink:role", "qualifier_value": functional_role.strip()}
        )

    yield _make_association(
        subject=medium_id,
        predicate="biolink:related_to",
        obj=uniprot_id,
        qualifiers=[
            {
                "qualifier_type_id": "biolink:relationship_type",
                "qualifier_value": "protein_example",
            },
            *role_qualifiers,
        ],
        publications=publications,
    )

    if organism_id:
        yield _make_association(
            subject=uniprot_id,
            predicate="biolink:in_taxon",
            obj=organism_id,
            qualifiers=role_qualifiers if role_qualifiers else None,
            publications=publications,
        )

    if cofactor_id:
        yield _make_association(
            subject=uniprot_id,
            predicate="biolink:interacts_with",
            obj=cofactor_id,
            qualifiers=[
                {"qualifier_type_id": "biolink:relationship_type", "qualifier_value": "cofactor"},
                *role_qualifiers,
            ],
            publications=publications,
        )

    if substrate_id and substrate_id != cofactor_id:
        yield _make_association(
            subject=uniprot_id,
            predicate="biolink:interacts_with",
            obj=substrate_id,
            qualifiers=[
                {"qualifier_type_id": "biolink:relationship_type", "qualifier_value": "substrate"},
                *role_qualifiers,
            ],
            publications=publications,
        )


_CAUSAL_PREDICATE_MAP = {
    "CAUSES": "biolink:causes",
    "POSITIVELY_REGULATES": "biolink:positively_regulates",
    "NEGATIVELY_REGULATES": "biolink:negatively_regulates",
    "ENABLES_GROWTH": "biolink:positively_regulates",
    "INHIBITS_GROWTH": "biolink:negatively_regulates",
    "PROVIDES_COFACTOR_FOR": "biolink:positively_regulates",
    "TRANSPORTS_SUBSTRATE": "biolink:positively_regulates",
    "AFFECTS": "biolink:affects",
}


def _iter_causal_edges_for_export(
    record: dict[str, Any],
) -> Iterator[tuple[dict[str, Any], str | None]]:
    """Yield (causal_edge_dict, inherited_organism_id) across a record."""
    for edge in record.get("causal_graphs") or []:
        if isinstance(edge, dict):
            yield edge, None

    for organism in record.get("target_organisms") or []:
        if not isinstance(organism, dict):
            continue
        org_id = _get_term_id(organism, ["term", "id"])
        for edge in organism.get("causal_graphs") or []:
            if isinstance(edge, dict):
                yield edge, org_id


def causal_edge_to_edges(
    medium_id: str,
    causal_edge: dict[str, Any],
    *,
    inherited_organism_id: str | None = None,
) -> Iterator[dict[str, Any]]:
    """Emit KGX edges for a curated CausalEdge (#658).

    Emits:
    - Subject (subject_term.id) -> biolink causal predicate -> Object (object_term.id)
    - Medium (CultureMech) -> biolink:related_to -> Subject (subject_term.id)
    - Subject (subject_term.id) -> biolink:affects -> Organism (NCBITaxon), when organism context is distinct
    - Subject (subject_term.id) -> biolink:interacts_with -> Protein (UniProtKB), for any protein_terms
    - Protein (UniProtKB) -> biolink:in_taxon -> Organism (NCBITaxon), when organism context is present
    """
    subject_id = _get_term_id(causal_edge, ["subject_term", "id"])
    object_id = _get_term_id(causal_edge, ["object_term", "id"])
    predicate_token = causal_edge.get("predicate")
    if not (subject_id and object_id and predicate_token):
        return

    biolink_pred = _CAUSAL_PREDICATE_MAP.get(str(predicate_token), "biolink:affects")
    organism_id = _get_term_id(causal_edge, ["organism_term", "id"]) or inherited_organism_id

    pubs, _ = _format_evidence(causal_edge.get("evidence"))
    publications = pubs if pubs else None

    context_qualifiers: list[dict[str, str]] = []
    condition_context = causal_edge.get("condition_context")
    if isinstance(condition_context, str) and condition_context.strip():
        context_qualifiers.append(
            {"qualifier_type_id": "biolink:role", "qualifier_value": condition_context.strip()}
        )

    yield _make_association(
        subject=subject_id,
        predicate=biolink_pred,
        obj=object_id,
        qualifiers=[
            {
                "qualifier_type_id": "biolink:relationship_type",
                "qualifier_value": f"causal_edge:{predicate_token}",
            },
            *context_qualifiers,
        ],
        publications=publications,
    )

    yield _make_association(
        subject=medium_id,
        predicate="biolink:related_to",
        obj=subject_id,
        qualifiers=[
            {
                "qualifier_type_id": "biolink:relationship_type",
                "qualifier_value": "causal_mechanism_component",
            },
            *context_qualifiers,
        ],
        publications=publications,
    )

    if organism_id and organism_id not in (subject_id, object_id):
        yield _make_association(
            subject=subject_id,
            predicate="biolink:affects",
            obj=organism_id,
            qualifiers=[
                {
                    "qualifier_type_id": "biolink:relationship_type",
                    "qualifier_value": "causal_edge_organism_context",
                },
                *context_qualifiers,
            ],
            publications=publications,
        )

    for pt in causal_edge.get("protein_terms") or []:
        if not isinstance(pt, dict):
            continue
        uniprot_id = pt.get("id")
        if not uniprot_id:
            continue
        yield _make_association(
            subject=subject_id,
            predicate="biolink:interacts_with",
            obj=uniprot_id,
            qualifiers=[
                {
                    "qualifier_type_id": "biolink:relationship_type",
                    "qualifier_value": "causal_edge_protein_mediator",
                },
                *context_qualifiers,
            ],
            publications=publications,
        )
        if organism_id:
            yield _make_association(
                subject=uniprot_id,
                predicate="biolink:in_taxon",
                obj=organism_id,
                qualifiers=context_qualifiers if context_qualifiers else None,
                publications=publications,
            )


# ================================================================
# HELPER FUNCTIONS
# ================================================================


def _make_edge_id(subject: str, predicate: str, obj: str) -> str:
    """Generate deterministic UUID5-based edge ID."""
    edge_string = f"{subject}|{predicate}|{obj}"
    return f"urn:uuid:{uuid.uuid5(NAMESPACE_UUID, edge_string)}"


def _get_term_id(data: dict, path: list[str]) -> str | None:
    """Safely extract nested term ID."""
    current = data
    for key in path:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
        if current is None:
            return None
    return current


def _resolved_ingredient_id(
    ingredient: Mapping[str, Any], ingredient_resolver: IngredientResolver
) -> str | None:
    """Resolve an ingredient through MIM, retaining local identity only as fallback."""

    return ingredient_resolver(ingredient).identifier


def _format_evidence(evidence_items: list[dict] | None) -> tuple:
    """Format evidence into publications list and supporting text."""
    pubs = []
    for e in evidence_items or []:
        ref = e.get("reference")
        if ref:
            pubs.append(ref)
    return pubs, []  # Supporting text deferred


# Characters dropped outright rather than turned into separators. The backslash
# and quote are load-bearing: koza's `trim()` strips the two-character sequence
# `\"` from every edge column, but `TSVWriter.write_row` restores a node's `id`
# from the raw record and so bypasses that. An id containing `\"` therefore came
# out spelled one way in the nodes file and another in the edges file, which is
# how the full-corpus run produced 2 dangling references and 2 orphan nodes:
#
#   node: CultureMech:solution_Mineral_salt_solution*_\"Hutner_Cohen-Bazire\"
#   edge: CultureMech:solution_Mineral_salt_solution*_Hutner_Cohen-Bazire
#
# Stripping them here makes both sides agree regardless of koza's asymmetry, and
# a CURIE has no business carrying a quote or an asterisk in the first place.
_ID_DROP_CHARS = '()\\"*'
_ID_SEPARATOR_CHARS = " /"

# The colon is separate because it is the one character that is not merely ugly:
# it is the CURIE delimiter. Names like `Solution A:` produced
# `CultureMech:solution_Solution_A:`, a two-colon id that any consumer splitting
# on `:` reads wrongly — and this export exists to be consumed. 19 ids in the
# corpus were affected. Mapped to an underscore rather than dropped so
# `Autotrophic growth on ferrous sulfate:Add 13.9 g/l` does not weld two words
# together.
_ID_COLON_REPLACEMENT = "_"


def _sanitize_id(text: str) -> str:
    """Convert text to a valid CURIE local id.

    Separators (space, slash, colon) become underscores; quotes, backslashes,
    asterisks and parentheses are dropped. Runs of underscores collapse so that
    dropping a character does not leave `__` behind.
    """
    text = text.replace(":", _ID_COLON_REPLACEMENT)
    for char in _ID_SEPARATOR_CHARS:
        text = text.replace(char, "_")
    for char in _ID_DROP_CHARS:
        text = text.replace(char, "")
    while "__" in text:
        text = text.replace("__", "_")
    return text.strip("_")


# Where a run's records live, for the solution-record index below. Set by
# scripts/export_kgx.py before koza starts; koza loads this module as a fresh
# copy, so a module global set from the runner would not reach it, and the
# environment is the one channel both copies share. Unset in unit tests, where
# the index is empty and every nested solution is minted.
RECORDS_DIR_ENV = "CULTUREMECH_RECORDS_DIR"
_RECORD_ID_LINE = re.compile(r"^id: (CultureMech:\d{6})\n", re.M)
_SOLUTION_TERM_LINES = re.compile(r"^term:\n  id: (\S+)", re.M)


def _solution_record_index() -> dict[str, str]:
    """Upstream solution id -> the standalone solution record that carries it,
    for the records directory named in the environment; empty when unset."""
    root = os.environ.get(RECORDS_DIR_ENV)
    return _index_records_under(root) if root else {}


def _index_records_under(root: str) -> dict[str, str]:
    """Return upstream solution IDs mapped to local record IDs for one scan."""
    return _record_index(root)[0]


@lru_cache(maxsize=4)
def _record_index(root: str) -> tuple[dict[str, str], dict[str, Path]]:
    """Index paths too, so only referenced records with inline copies need parsing."""
    terms = {}
    paths = {}
    for path in Path(root).glob("*/*.yaml"):
        with path.open(encoding="utf-8", errors="replace") as stream:
            head = stream.read(600)
        record = _RECORD_ID_LINE.match(head)
        if not record:
            continue
        paths[record[1]] = path
        term = _SOLUTION_TERM_LINES.search(head)
        if term and term[1].startswith(_SOLUTION_TERM_PREFIXES):
            terms[term[1]] = record[1]
    return terms, paths


def _solution_fingerprint(solution: dict, ancestors: frozenset[int] = frozenset()) -> str:
    """Eight hex digits over the name and the composition as written.

    Two nested solutions with one name and different reagents are different
    stocks (`Vitamin solution` carries 15 compositions corpus-wide, #441); two
    with the same name and reagents are one stock shared by many media. Keyed on
    the record's own ids and values, not the resolver's, so the id is stable
    across MIM pins; it does move when a grounding in the record is repaired,
    which is acceptable for a node that has no permanent identifier.
    """
    if id(solution) in ancestors:
        raise ValueError("Cyclic inline solution composition")
    ancestors = ancestors | {id(solution)}
    rows = []
    for row in solution.get("composition") or []:
        if not isinstance(row, dict):
            continue
        quantity = row.get("concentration") or {}
        if unsupported_volume_fraction(quantity):
            quantity = {}
        identity = (
            str(
                (row.get("term") or {}).get("id")
                or (row.get("chebi_term") or {}).get("id")
                or row.get("preferred_term")
            ),
            str(quantity.get("value")),
            str(quantity.get("unit")),
        )
        basis = quantity.get("per_volume")
        if basis and str(basis).strip():
            identity += (str(basis),)
        rows.append(identity)
    rows.sort()
    children = []
    for child in solution.get("solutions") or []:
        target, _minted = nested_solution_target(child, ancestors=ancestors)
        if target:
            dose = child.get("concentration") or {}
            if unsupported_volume_fraction(dose):
                dose = {}
            children.append(
                (
                    target,
                    str(dose.get("value")),
                    str(dose.get("unit")),
                    str(dose.get("per_volume") or ""),
                )
            )
    # Preserve legacy IDs for flat, unqualified compositions.
    content = (str(solution.get("preferred_term") or ""), rows)
    if children:
        content += (sorted(children),)
    payload = repr(content).encode()
    return hashlib.sha1(payload).hexdigest()[:8]


def _stock_label(solution: dict) -> str:
    name = str(solution.get("preferred_term") or "")
    return name if name.strip() else "Unnamed stock"


def nested_solution_target(
    solution: dict, *, ancestors: frozenset[int] = frozenset()
) -> tuple[str | None, bool]:
    """The node a medium's nested solution points at, and whether we mint it.

    In order:
    1. A local record named by `culturemech_term.id`.
    2. A standalone solution record matched by `term.id`. The walk also projects
       any additions specific to the inline copy, without changing this target.
    3. Otherwise a minted `CultureMech:solution_{name}_{fingerprint}` node.

    Until #441 every nested solution was `CultureMech:solution_{name}`, and
    emission dedupes on id, so 51 names holding several different compositions
    collapsed into union nodes and the sanitizer merged MediaDive's footnote-marked
    names (`Vitamin solution*`, `**`) on top.
    """
    local = solution.get("culturemech_term")
    if isinstance(local, dict) and str(local.get("id", "")).startswith(f"{PREFIX}:"):
        return str(local["id"]), False
    term = solution.get("term")
    tid = term.get("id") if isinstance(term, dict) else None
    if isinstance(tid, str) and tid in _solution_record_index():
        return _solution_record_index()[tid], False
    if not (
        solution.get("preferred_term") or solution.get("composition") or solution.get("solutions")
    ):
        return None, False
    name = _stock_label(solution)
    return f"{_create_solution_id(name)}_{_solution_fingerprint(solution, ancestors)}", True


@lru_cache(maxsize=1024)
def _record_parts(root: str, target: str):
    """Keys and child references already reachable through a standalone record."""
    path = _record_index(root)[1].get(target)
    if not path:
        return None
    doc = yaml.safe_load(path.read_bytes())
    members = recipe_ingredients.StockMembers(recipe_ingredients.ingredient_rows(doc))

    def reference(child):
        link, minted = nested_solution_target(child)
        return None if minted else link

    members.index_children(doc, reference)
    return members


def _project_stocks(owner, covered=None, ancestors=frozenset()):
    """Keep existing reference edges. Give only the copy's additions a local node.

    Project children before fingerprinting their parents so copies that add different
    contents cannot merge into the same inline stock. Never modify the shared record.
    """
    if id(owner) in ancestors:
        raise ValueError("Cyclic inline solution composition")
    ancestors = ancestors | {id(owner)}
    for stock in owner.get("solutions") or []:
        target, minted = nested_solution_target(stock)
        if not target:
            continue
        parts = covered
        if not minted:
            if not covered or target not in covered.links:
                yield stock
            root = os.environ.get(RECORDS_DIR_ENV)
            if not root or not (stock.get("composition") or stock.get("solutions")):
                continue
            parts = _record_parts(root, target)
            if parts is None:
                continue

        children = list(_project_stocks(stock, parts, ancestors))
        rows = stock.get("composition") or []
        if not minted and parts.omits_direct_member(rows):
            # This copy substitutes components. Keep the reference and its children;
            # its differing source rows are flagged in the occurrence table.
            rows = []
        elif parts is not None:
            rows = [
                row
                for row in rows
                if not recipe_ingredients.is_composition_marker(row) and not parts.covers(row)
            ]
        if parts is not None and not rows and not children:
            continue
        # A reference already carries its dose. Do not attach that dose twice.
        local = stock
        if not minted:
            # Keep the source names visible even when no ingredient ID can be exported.
            label = f"Inline additions to {target}"
            names = sorted(row["preferred_term"] for row in rows if row.get("preferred_term"))
            if names:
                label += ": " + ", ".join(names)
            local = {"preferred_term": label}
        # The export hold is bound to a source occurrence, even when a stock is projected.
        yield {**local, "composition": rows, "solutions": children, "_source_stock": stock}


def _walk_solutions(record: dict, parent_id: str) -> Iterator[tuple[str, dict, str, bool]]:
    """Traverse the same projected stock tree for nodes and edges."""

    def walk(stocks, parent):
        for stock in stocks:
            target, minted = nested_solution_target(stock)
            if target:
                yield parent, stock, target, minted
                if minted:
                    yield from walk(stock["solutions"], target)

    yield from walk(_project_stocks(record), parent_id)


def _create_solution_id(solution_name: str) -> str:
    """Create a CURIE for a solution."""
    sanitized = _sanitize_id(solution_name)
    return f"{PREFIX}:solution_{sanitized}"


def _quantity(
    concentration: Any, stock_id=None, term=None
) -> tuple[list[dict], str | None, str | None]:
    """The concentration of one row as (qualifiers, value, unit).

    `value` and `unit` are the typed columns kg-microbe reads from the MediaDive
    transform; the joined `biolink:concentration` qualifier is kept alongside
    (#445). Both come straight from the record: the value string as written
    (`'10'`, `'5e-05'`) and the unit as its enum token.
    """
    if not isinstance(concentration, dict):
        return [], None, None
    val = concentration.get("value")
    unit = concentration.get("unit")
    if not (val and unit):
        return [], None, None
    qualifier = {"qualifier_type_id": "biolink:concentration", "qualifier_value": f"{val} {unit}"}
    basis = concentration.get("per_volume")
    if basis and str(basis).strip():
        qualifier["qualifier_value"] += f" ({basis})"
        # The arithmetic pair cannot carry a carrier/preparation-stage basis.
        # Preserve the qualified dose as text, never as a bare final concentration.
        return [qualifier], None, None
    if unsupported_volume_fraction(concentration, stock_id, term):
        return [qualifier], None, None
    # The typed pair is for arithmetic, so it carries only a value that parses as
    # a number: 3,598 corpus rows say `variable`, `-`, or prose such as
    # `0.01 g per vessel`, and MediaDive's column is numeric. Those rows keep the
    # qualifier string and leave the pair empty rather than hand a consumer a
    # `value` that float() rejects (#301 owns the `-` placeholders).
    try:
        float(str(val))
    except ValueError:
        return [qualifier], None, None
    return [qualifier], str(val), str(unit)


def _make_association(
    subject: str,
    predicate: str,
    obj: str,
    qualifiers: list[dict] | None = None,
    publications: list[str] | None = None,
    value: str | None = None,
    unit: str | None = None,
) -> dict:
    """Create an Association dictionary."""
    return {
        "id": _make_edge_id(subject, predicate, obj),
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "qualifiers": qualifiers,
        "publications": publications,
        "value": value,
        "unit": unit,
        "primary_knowledge_source": KNOWLEDGE_SOURCE,
        "knowledge_level": "knowledge_assertion",
        "agent_type": "manual_validation_of_automated_agent",
    }


# ================================================================
# KOZA WRAPPER (handles I/O)
# ================================================================

# Node ids already written in this run. A medium-type or solution node is shared
# by thousands of records, so without this the nodes file would carry ~8,850 rows
# for `CultureMech:medium_type_COMPLEX` alone. Run-scoped rather than per-record,
# which is why it cannot live in `nodes()`.
_EMITTED_NODE_IDS: set = set()


# Edge ids already written in this run. `_make_edge_id` is a deterministic UUID5
# over subject|predicate|object, so an identical triple emitted twice gets the
# same id — and `transform()` walks each record's `solutions[]`, re-emitting a
# shared stock solution's whole composition once per referencing medium.
# `Seven vitamins solution` is referenced by 178 media, so each of its
# `has_part` edges appeared 178 times: 45,464 surplus rows, 23% of the file
# (#312). Every collision was an exact duplicate triple, so nothing is lost by
# keeping the first.
_EMITTED_EDGE_IDS: set = set()


def reset_edge_dedup() -> None:
    """Clear the run-scoped edge-id set. See `reset_node_dedup`."""
    _EMITTED_EDGE_IDS.clear()


def reset_node_dedup() -> None:
    """Clear the run-scoped node-id set.

    Not needed by ``scripts/export_kgx.py`` today: koza loads this file with
    ``importlib.util.spec_from_file_location`` "without touching sys.modules",
    so each run gets a fresh module object and a fresh, empty set. Calling this
    from the driver would clear a *different* copy of the module — the one
    imported as ``culturemech.export.kgx_export`` — and protect nothing.

    Kept for callers that import this module directly and drive ``nodes()`` in a
    loop, and as the ready-made fix if koza ever starts caching transform
    modules. ``test_a_second_run_in_the_same_process_repeats_the_output`` is what
    would catch that change.
    """
    _EMITTED_NODE_IDS.clear()


if KOZA_AVAILABLE:

    @koza.transform_record()
    def koza_transform(koza_ctx: KozaTransform, record: dict[str, Any]) -> None:
        """Koza wrapper - handles I/O."""
        for node_dict in nodes(record):
            node_id = node_dict["id"]
            if node_id in _EMITTED_NODE_IDS:
                continue
            _EMITTED_NODE_IDS.add(node_id)
            koza_ctx.write(Node(**node_dict))

        for edge_dict in transform(record):
            # Deliberately NOT wrapped in biolink's Association: its `qualifiers`
            # slot is `list[str]`, so every qualified edge raised here and was
            # swallowed by the old except-and-print. Failures now stop the run.
            edge_id = edge_dict["id"]
            if edge_id in _EMITTED_EDGE_IDS:
                continue
            _EMITTED_EDGE_IDS.add(edge_id)
            koza_ctx.write(to_edge(edge_dict))


# ================================================================
# STANDALONE USAGE (for testing)
# ================================================================

if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("Usage: python kgx_export.py <recipe.yaml>")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        recipe = yaml.safe_load(f)

    print("Edges extracted from recipe:")
    for i, edge in enumerate(transform(recipe), 1):
        print(f"\n--- Edge {i} ---")
        print(json.dumps(edge, indent=2))
