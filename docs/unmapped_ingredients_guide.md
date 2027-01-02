# Unmapped ingredient occurrence guide

## Purpose

CultureMech classifies ingredient occurrences through the pinned
MediaIngredientMech (MIM) label resolver. An occurrence is unmapped when the
resolver returns no `resolved_identifier`; it is not classified from the mere
presence or absence of a colon in a local field.

The canonical artifact is a complete direct-occurrence TSV. The mapped and
unmapped YAML files are deterministic summaries of that same row population,
not independent scans.

## Direct traversal

The extractor selects exactly one component field from each normalized root
record according to its schema shape:

- MediaRecipe-shaped roots contribute `ingredients`.
- SolutionRecipe-shaped roots contribute `composition`.

These fields are alternatives. They are never concatenated. Consequently,
`See source for composition` entries retained in a SolutionRecipe's legacy
`ingredients` field are not ingredients.

A stock written inline in a record's `solutions[]` also contributes its
`composition`, at any depth, because it belongs to that record alone (#604).
A reference to a scanned record uses its `culturemech_term`, falling back
to the standalone solution's `term.id`. The nearest referenced record
contributes each shared ingredient once. A local concentration for a unique
match by explicit ID or normalized label appears in `local_amounts_json` on
that shared row, with the referring recipe and source position (#896).
These notes never change ingredient totals. A child stock listed at its
recorded dose adds no ingredient row.

Extra components stay on the referring recipe at their own positions (#609).
If a direct copy omits a shared member, its extra rows carry a source conflict
and no resolved ID. The scanner does not expand complete variant formulations.

`variants[].ingredient_changes[]` contributes `ADD`, `SET_CONCENTRATION`, `SET_AMOUNT`, and
the introduced side of `REPLACE`. Removed ingredients and displaced replacement
targets appear only in `variant_ingredient_changes.tsv`. The original modification
text is not parsed for additional ingredients. Every structured change must bind
to its exact source text/index and carry a nonblank stage and supporting evidence;
invalid changes fail the scan rather than silently reverting to base-only output.

Each occurrence is identified by the stable tuple:

```text
(recipe_id, component_field, component_index)
```

`recipe_id` is the root `CultureMech:NNNNNN` identifier. `component_field` is
`ingredients`, `composition`, or an inline stock's path such as
`solutions/0/composition` or `solutions/0/solutions/1/composition`, or
`variants/0/ingredient_changes`, and
`component_index` is zero-based. Recipe labels are display metadata; duplicate
labels never merge distinct recipes.
`source_path` is a POSIX path relative to `--input-dir`, keeping custom corpus
scans portable and byte-identical across worktrees.

The TSV keeps the source descriptor in `ingredient_json`. For a withheld
volume percentage, `concentration_value` and `concentration_unit` stay blank.
The summaries mark the amount as withheld and give its source locator.
In both YAML summaries, each `concentration_info`
entry carries a `scope`. A root medium uses `medium`. A standalone stock uses
`stock`, even when a curated stock stores its components in `ingredients`.
Stocks nested at any depth use `inline_stock`. No dilution is inferred.
A `variant` entry belongs to a change event. See the occurrence's
`change_stage`, `change_action` and `change_json` for its experimental context.
Equal values, units and notes are combined only within the same scope (#616).

For display, the extractor uses a root `preferred_term` when present and falls
back to `name` only for MediaRecipe-shaped legacy records. It never falls back
to a filename stem. The canonical TSV records that choice in `label_source` as
`preferred_term` or `legacy_name`.

## Resolver partition

The occurrence pipeline imports the same `GroundingDecision` resolver used by
KGX:

- Resolved: `mim_exact`, `mim_normalized`, `local_fallback`, and
  `ambiguous_local_fallback` have a non-empty `resolved_identifier` and enter
  the mapped summary.
- Unresolved: `authoritative_unmapped`, `ambiguous`, and `not_found` have no
  selected identifier and enter the unmapped summary.

An explicit MIM `UNMAPPED` decision suppresses a conflicting local grounding.
An unsafe ambiguity may retain a local identity only through the visibly named
`ambiguous_local_fallback` result.

MediaDive compound IDs are provenance, not ontology mappings. They remain in
`source_compound_id` even when the same component has a CHEBI `chebi_term` or a
MIM-selected identity. The TSV also retains `local_identifier`, MIM match type,
mapping status, ambiguity, diagnostic ontology ID, and `grounding_reason`.

See [MediaIngredientMech ingredient identity resolution](mediaingredientmech_enrichment.md)
for the pinned artifact and matching rules.

## Generated artifacts

For a versioned MIM/KGM handoff, use the isolated bundle and verification workflow
in [Ingredient inventory and integrated release](ingredient_release.md). It
records source membership, code/schema/resolver provenance and product hashes;
the ordinary outputs below do not establish their own currentness.

Run:

```bash
just aggregate-all-ingredients
```

The command invokes `scripts/aggregate_ingredients.py` once and writes:

- `output/ingredient_occurrences.tsv` — complete mapped and unmapped direct
  occurrences, with no row cap.
- `output/mapped_ingredients.yaml` — identity-first mapped summary.
- `output/unmapped_ingredients.yaml` — unresolved label summary.
- `output/ingredient_aggregation_errors.tsv` — machine-readable input failures.
- `output/ingredients_list.tsv` — one row per distinct ingredient (same grouping
  as the two YAML views), with mapping status and occurrence/recipe counts.
- `output/variant_ingredient_changes.tsv` — every structured variant descriptor,
  including removals and both sides of replacements, with an inventory inclusion flag.

The standalone mapped and unmapped commands use the same shared scanner; they
do not maintain separate traversal or grounding rules. Each rewrites
`ingredient_occurrences.tsv`, `ingredients_list.tsv` and the variant ledger together. Without
`--list-output`, the list is written beside `--occurrences-output`, so a custom
occurrence path does not leave a list from a different scan at the default
location.
`--changes-output` overrides the ledger destination; otherwise it is written
beside the occurrence TSV. See the [version 4 contract](ingredient_release.md#version-4-exchange-contract)
before admitting these products into an older consumer.

A mapped identity's `preferred_term` (and the list's) is the most frequent MIM
preferred term among occurrences MIM resolved directly, preferring terms MIM
marks `MAPPED` over its `REJECTED` preferred terms; ties break by code point. Fallback occurrences do not contribute MIM terms because their
MIM match describes the label, not necessarily the resolved identifier. With no
directly resolved occurrence, the most frequent source label is used.

`--min-occurrences` filters only summary groups in the compatibility YAML
views. It never removes rows from `ingredient_occurrences.tsv` or
`ingredients_list.tsv`.

`output/` is a generated-data directory. Do not hand-edit or commit these
artifacts.

## Count definitions

For each summary row:

- `occurrence_count` is the number of complete TSV rows in the group.
- `distinct_recipe_count` is the number of unique `recipe_id` values in those
  rows.
- `recipe_occurrences` is complete and uncapped.

Collection `recipe_count` and category `recipes_with_mapped` /
`recipes_with_unmapped` values likewise use stable recipe IDs. Counts are never
derived from display labels or a retained sample. Repeated positions for the
same ingredient in one recipe increase `occurrence_count` but increase
`distinct_recipe_count` only once.

## Unmapped summary shape

The standalone schema is
`src/culturemech/schema/unmapped_ingredients_schema.yaml`. A summary entry keeps
the source query label and the full resolver provenance:

```yaml
total_unmapped_count: 1
total_instances: 2
recipe_count: 2
unmapped_ingredients:
- preferred_term: Calf brains
  occurrence_count: 2
  distinct_recipe_count: 2
  mapping_status: UNMAPPED
  recipe_occurrences:
  - recipe_id: CultureMech:000021
    recipe_label: Example medium A
    recipe_category: BACTERIAL
    source_path: bacterial/example_a.yaml
    component_field: ingredients
    component_index: 4
    preferred_term: Calf brains
    local_identifier: UBERON:0000955
    resolution_source: authoritative_unmapped
    mim_mapping_status: UNMAPPED
    grounding_reason: MIM explicitly leaves this label unmapped; local grounding suppressed
  - recipe_id: CultureMech:000022
    recipe_label: Example medium B
    recipe_category: BACTERIAL
    source_path: bacterial/example_b.yaml
    component_field: ingredients
    component_index: 2
    preferred_term: Calf brains
    local_identifier: UBERON:0000955
    resolution_source: authoritative_unmapped
    mim_mapping_status: UNMAPPED
    grounding_reason: MIM explicitly leaves this label unmapped; local grounding suppressed
```

There is deliberately no wall-clock `generation_date`. Input paths and stable
coordinates are sorted, TSV files use LF line endings, and reruns over identical
recipes plus the same pinned MIM index are byte-identical.

## Failure and publication semantics

YAML parse failures and extraction-blocking schema/shape failures are written
to `output/ingredient_aggregation_errors.tsv` whether or not `--verbose` is
enabled. `--verbose` controls progress messages only.

If a fatal error occurs, the command exits nonzero. The error report is updated,
but the occurrence and summary files are not partially replaced. Successful
outputs are staged as one publication set only after the complete scan and all
consistency checks pass. Each destination is atomically replaced; an in-process
failure on a later replacement rolls earlier members back to their prior files.

## Curation workflow

Use the unmapped summary to prioritize labels, but fix identity authority in the
appropriate layer:

1. If the recipe label itself is missing or demonstrably wrong, correct the
   source recipe through the normal CultureMech curation workflow.
2. If the label is source-faithful but lacks an identity, curate or mint the
   record in MIM and refresh CultureMech's pinned label index explicitly.
3. Do not insert a guessed CURIE into recipe YAML merely to make the mapped count
   increase.
4. Rerun `just aggregate-all-ingredients` and review the semantic diff.

The generated summaries never rewrite curated recipe data.
