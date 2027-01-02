# CultureMech Data Layers

## Overview

CultureMech uses a **four-tier data architecture** for reproducibility, provenance, and clear data flow:

```
raw/                # Layer 1: Original source data (immutable)
raw_yaml/           # Layer 2: Unnormalized YAML (mechanical conversion)
normalized_yaml/    # Layer 3: LinkML-validated, curated recipes
merge_yaml/         # Layer 4: Deduplicated recipes (canonical records)
```

This structure provides:
- **Clear separation** between raw, intermediate, and validated data
- **Reproducibility** - each layer can be regenerated from the previous
- **Provenance** - track data from source to knowledge base
- **Quality gates** - validation enforced at layer boundaries

## Source and generated web artifacts

`data/normalized_yaml/` is the source for the browser and normalized record
pages. `data/merge_yaml/merged/` is the source for the canonical merged pages.
The following outputs are reproducible and must not be edited or committed:

- `app/data.js`
- `pages/normalized/`
- `pages/media/`
- `pages/index.html`, `pages/style.css`, and `pages/mermaid-init.js`

`just build-browser`, `just gen-pages`, and `just gen-media-pages` regenerate
them locally. The Pages workflow rebuilds all published derived assets from a
clean checkout with `uv.lock`, then runs `python -m culturemech.web_artifacts`
to require exact source, browser-record, and page coverage. The tracked
`app/*.html`, JavaScript application code, root `index.html`, and
`pages/media_growth_review.html` remain publication inputs.

### Publishing and corpus counts

GitHub Pages must use **GitHub Actions** as its publishing source (Settings →
Pages → Build and deployment). Branch publishing omits the ignored generated
files and can replace a complete site with an empty recipe browser.

[The Pages workflow](../.github/workflows/generate-pages.yaml) builds and deploys
the site after publication inputs change on `main`. Its weekly schedule also
picks up shared browser and QC changes from `culturebotai-claw`. After changing
the Pages source, run this workflow manually once and verify `app/data.js`,
`pages/index.html`, `pages/normalized/index.html`, and `dashboard/` on the live
site. A successful branch build alone does not verify these assets.

`just update-readme-stats` updates the generated counts in both `README.md` and
`app/index.html` from the normalized and merged corpus directories. Commit
these small text updates with corpus changes. `just check-readme-stats` checks
both documents without writing; CI and the Pages build reject stale counts.

## Pinned external reference data

`data/normalized_yaml/` remains authoritative for recipe content: labels,
amounts, containment, preparation, and provenance. Published ingredient
identity is resolved separately through the packaged MIM snapshot at
`src/culturemech/data/mediaingredientmech/label_index.csv`, with its immutable
source commit and SHA-256 recorded in adjacent metadata. This split lets MIM
curation reach exports without rewriting 15,877 recipe records while keeping
normal builds offline and reproducible.

Use `just check-mim-label-index` for the offline integrity gate. A dependency
bump is preview-only by default and requires a full MIM commit plus an explicit
`--apply`; see
[`mediaingredientmech_enrichment.md`](mediaingredientmech_enrichment.md).

## Generated direct ingredient occurrences

`just aggregate-all-ingredients` projects Layer 3 recipe content and the pinned
MIM identity snapshot into five generated files under `output/`:

- `ingredient_occurrences.tsv` is the canonical, complete direct-containment
  table.
- `mapped_ingredients.yaml` and `unmapped_ingredients.yaml` are summaries of
  that same table.
- `ingredient_aggregation_errors.tsv` reports YAML and extraction-blocking
  schema/shape failures.
- `ingredients_list.tsv` lists each distinct ingredient once, using the same
  grouping as the two YAML summaries.

The traversal follows root schema shape: MediaRecipe-shaped records contribute
`ingredients`, while SolutionRecipe-shaped records contribute `composition`.
The two fields are not concatenated, and solution placeholder `ingredients` are
not counted. The `composition` of a stock written inline in a record's
`solutions[]`, at any depth, is counted for that record, because it exists
nowhere else (#604). A nested solution that references another record in the
same scan, through a `culturemech_term` or a `term.id` that a standalone
solution record carries, is not expanded; that record contributes its own
components once. This is direct containment, distinct from any transitive
recipe-to-solution expansion (#312). Extra components in a copy stay on the referring
recipe, with conflicts flagged if the direct copy omits a shared member
(#609). The [occurrence table](ingredient_release.md#version-4-exchange-contract)
keeps the referring recipe's concentration and source position in
`local_amounts_json` on the matching shared ingredient, without adding a row
or changing the shared amount (#896).

Every occurrence carries `(recipe_id, component_field, component_index)` as its
stable coordinate. An inline stock's `component_field` is its path, such as
`solutions/0/composition`. `recipe_id` is the root `CultureMech:NNNNNN` identifier;
recipe labels are display metadata only. `source_path` is a POSIX path relative
to the selected input root, so custom scans do not embed worktree locations.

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

`occurrence_count` is the number of complete rows and `distinct_recipe_count`
is the number of unique stable recipe IDs, so neither count can be clipped by
an examples limit.

The #260 resolver partitions rows by whether `GroundingDecision.identifier` is
present. `mim_exact`, `mim_normalized`, `local_fallback`, and
`ambiguous_local_fallback` are mapped; `authoritative_unmapped`, `ambiguous`,
and `not_found` are unmapped. The selected identity is
`resolved_identifier`. MIM's `ontology_id` remains
`mim_ontology_id_diagnostic`, and an upstream `mediadive.compound:*` remains
`source_compound_id`; neither is silently promoted to semantic identity.

The outputs are sorted, LF-terminated, uncapped, and contain no wall-clock
`generation_date`, making identical reruns byte-identical. A fatal input error
is always written to the error TSV and returns nonzero regardless of
`--verbose`. Occurrence and summary outputs are staged as one publication set
only after a successful complete scan. Each destination is replaced atomically,
and an in-process replacement failure rolls the set back to the last successful
artifacts.

These files are reproducible projections, not a fifth curation layer. They are
ignored by Git, must not be hand-edited, and never rewrite
`data/normalized_yaml/`. See the
[unmapped ingredient occurrence guide](unmapped_ingredients_guide.md) for the
row and count contracts.

---

## Layer 1: Raw Data (`raw/`)

**Purpose**: Store original source data exactly as obtained, without modifications.

**Characteristics**:
- Immutable - never edited after initial download/copy
- Preserves original format (JSON, TSV, HTML, SQL, etc.)
- Includes metadata about source, date, version
- Large files excluded from git (see `.gitignore`)

### Structure

```
raw/
  mediadive/
    mediadive_media.json           # DSMZ MediaDive metadata (3,327 recipes)
    mediadive_ingredients.json     # MediaDive ingredient mappings
    README.md                      # Source provenance
  mediadive_api/
    mediadive_api_media.json       # API-fetched compositions
    README.md
  togo/
    togo_media.json                # TOGO Medium database (~2,917 media)
    README.md
  atcc/
    atcc_media.json                # ATCC media database
    README.md
  bacdive/
    bacdive_media.json             # BacDive culture media
    README.md
  nbrc/
    nbrc_media.json                # NBRC media database
    README.md
  komodo/
    komodo_media.json              # KOMODO media database
    README.md
  komodo_web/
    komodo_web_media.json          # KOMODO web scrape
    README.md
  mediadb/
    mediadb.json                   # MediaDB SQL exports
    README.md
  microbe-media-param/
    compound_mappings_strict.tsv   # CHEBI mappings
    README.md
```

### Fetching Raw Data

Use `just` commands to fetch raw data:

```bash
# Fetch all core sources
just fetch-raw-data

# Fetch individual sources
just fetch-mediadive-raw
just fetch-togo-raw 50         # Limit to 50 for testing
just fetch-mediadive-api
just fetch-komodo-web
just fetch-mediadb
```

### Provenance Documentation

Each `raw/*/README.md` documents:
- **Source**: URL, database, API endpoint
- **Date obtained**: When data was downloaded
- **Version**: Database version, API version, or git commit
- **License**: Data license (e.g., CC0, CC-BY)
- **Contact**: Who obtained the data
- **Command**: Exact command used to fetch data

**Example**: `raw/togo/README.md`
```markdown
# TOGO Medium Raw Data

**Source**: TOGO Medium REST API
**URL**: https://togodb.org/db/togo_medium/api
**Date Obtained**: 2026-01-23
**Records**: ~2,917 media
**License**: Public domain
**Command**: `just fetch-togo-raw`
```

---

## Layer 2: Raw YAML (`raw_yaml/`)

**Purpose**: Mechanical conversion of raw data to YAML format **without any normalization**.

**Characteristics**:
- **Direct 1:1 conversion** from JSON/TSV/etc to YAML
- **Preserves original field names** exactly (e.g., "medium_name", not "name")
- **Preserves original values** (e.g., "55.5 mM NaCl" as string, not parsed)
- **No LinkML validation** - structure may not match schema
- **No ontology resolution** - no CHEBI/NCBITaxon lookups
- **Regenerable** from Layer 1 via converters

This layer serves as:
- **Human-readable version** of raw data for inspection
- **Intermediate format** for debugging import issues
- **Unnormalized baseline** to compare against normalized output

### Structure

```
raw_yaml/
  mediadive/
    673e1234abcd5678.yaml         # One file per MediaDive record
    673e5678efab9012.yaml
    ...
  togo/
    TM001.yaml                     # One file per TOGO medium
    TM002.yaml
    ...
  atcc/
    ATCC_Medium_001.yaml
    ...
  (similar structure for other sources)
```

### Generating Raw YAML

Convert raw data to raw YAML using converters:

```bash
# Convert all sources
just convert-to-raw-yaml all

# Convert specific sources
just convert-to-raw-yaml mediadive
just convert-to-raw-yaml togo
just convert-to-raw-yaml atcc

# Or use individual commands
just convert-mediadive-raw-yaml
just convert-togo-raw-yaml
```

### Example Raw YAML File

`raw_yaml/togo/TM001.yaml`:
```yaml
# Unnormalized - preserves original field names
media_id: TM001
medium_name: LB Medium (Lennox)
organism: Escherichia coli
description: General purpose medium for E. coli
composition:
  - compound: Tryptone
    amount: 10 g/L
  - compound: Yeast Extract
    amount: 5 g/L
  - compound: NaCl
    amount: 5 g/L
_source:
  file: /path/to/raw/togo/togo_media.json
  timestamp: '2026-01-27T10:30:00'
  layer: raw_yaml
```

Note: Field names differ from normalized schema (`media_id` vs `id`, `medium_name` vs `name`, etc.)

---

## Layer 3: Normalized YAML (`normalized_yaml/`)

**Purpose**: LinkML-validated, ontology-grounded, curated media recipes.

**Characteristics**:
- **LinkML schema compliance** - matches `culturemech.yaml` structure
- **Ontology grounded** - CHEBI for chemicals, NCBITaxon for organisms
- **Normalized values** - parsed quantities, standardized units
- **Curated** - reviewed, enhanced, corrected
- **Version controlled** - committed to git for tracking changes
- **Validated** - passes schema, term, and reference validation

This is the **knowledge base** - the authoritative source of truth for CultureMech data.

### Structure

```
normalized_yaml/
  bacterial/
    LB_Broth.yaml
    M9_Minimal_Medium.yaml
    Brain_Heart_Infusion.yaml
    ...
  fungal/
    Potato_Dextrose_Agar.yaml
    Sabouraud_Dextrose_Agar.yaml
    ...
  archaea/
    JCM_Medium_168.yaml
    ...
  algae/
    F_2_Medium.yaml
    ...
  specialized/
    Anaerobic_Medium.yaml
    Marine_Broth.yaml
    ...
```

Stock solutions live in the category directories alongside media.
`scripts/record_kinds.py` identifies them by `record_kind: SOLUTION` or an
upstream `mediadive.solution:` or `MediaIngredientMech:` term ID.
Use `scripts/mediadive_solution_files.py` to find MediaDive stocks in the
current corpus. The former `solutions/` directory and its two obsolete
indexes have been retired (#425). A fresh import can still write a lookup
index beside its explicit output directory.

The schema's `CategoryEnum` lists the five directories above plus a
transitional `imported` value. `tests/test_record_directories.py` checks
that every directory holding records is a category (#422).

### Importing from Raw to Normalized

Use importers to transform raw data into normalized, validated YAML:

```bash
# Import from different sources
just import-mediadive 50       # Import 50 MediaDive recipes
just import-togo 100           # Import 100 TOGO recipes
just import-atcc
just import-komodo-web
just import-mediadb

# Import all sources (caution: may take a while)
just import-all
```

Importers perform:
1. **Schema mapping** - Map source fields to LinkML schema
2. **Ontology resolution** - Lookup CHEBI IDs, NCBITaxon IDs
3. **Value normalization** - Parse "10 g/L" → `value: 10, unit: g/L`
4. **Categorization** - Assign to bacterial/fungal/archaea/etc.
5. **Validation** - Ensure LinkML compliance
6. **File naming** - Human-readable filenames

### Example Normalized YAML File

`normalized_yaml/bacterial/LB_Broth.yaml`:
```yaml
id: CULTUREMECH:000001
name: LB Broth (Lysogeny Broth)
description: General-purpose rich medium for bacterial culture
category: bacterial
organisms:
  - NCBITaxon:562  # Escherichia coli
components:
  - agent: CHEBI:16199  # tryptone
    concentration:
      value: 10.0
      unit: g/L
  - agent: CHEBI:83937  # yeast extract
    concentration:
      value: 5.0
      unit: g/L
  - agent: CHEBI:26710  # sodium chloride
    concentration:
      value: 5.0
      unit: g/L
ph:
  value: 7.0
  range: 6.8-7.2
preparation_steps:
  - Dissolve components in distilled water
  - Adjust pH to 7.0
  - Autoclave at 121°C for 15 minutes
xrefs:
  - TOGO:TM001
  - MediaDive:673e1234abcd5678
curation:
  - curator: mediadive-import
    date: '2026-01-23'
  - curator: manual-review
    date: '2026-01-27'
    note: Verified concentrations against ATCC
```

Note: Standardized field names, ontology CURIEs, parsed values.

### Validation

All normalized YAML must pass three validation layers:

```bash
# Full 3-layer validation (schema + terms + refs)
just validate normalized_yaml/bacterial/LB_Broth.yaml

# Validate all recipes
just validate-all

# Individual validation layers
just validate-schema normalized_yaml/bacterial/LB_Broth.yaml
just validate-terms normalized_yaml/bacterial/LB_Broth.yaml
just validate-refs normalized_yaml/bacterial/LB_Broth.yaml
```

**Validation layers**:
1. **Schema validation** - LinkML structure compliance
2. **Term validation** - Ontology term existence (CHEBI, NCBITaxon)
3. **Reference validation** - External database cross-references

---

## Layer 4: Merged YAML (`merge_yaml/`)

**Purpose**: Lossless consolidation of compatible encoded formulations into canonical records.

**Characteristics**:
- **Formulation matching** - Quantities, stock references, preparation, conditions and notes must agree
- **Separate candidate matching** - Ingredient-set hashes identify potential duplicates or variants, not permission to merge
- **Synonym tracking** - All alternate names preserved with provenance
- **Cross-category merging** - Recipes merged across categories
- **Provenance preservation** - Source filename stems are tracked via `merged_from`; scoped evidence, references and curation events are retained
- **No inferred equivalence** - No automatic unit conversion, stock expansion or hydrate equivalence

**Important**: Matching identical encoded assertions does not scientifically verify
them. Different amounts, stocks or preparation stages remain separate recipes.
Conservative comparison also keeps records separate when free-text notes or
scalar provenance disagree. Such candidates require source-backed identity or
variant review, not automatic averaging or selection of one source's quantities.

### Structure

```
merge_yaml/
  merged/
    LB_Medium.yaml                 # Canonical LB recipe
    M9_Minimal_Medium.yaml
    Potato_Dextrose_Agar.yaml
    ...
  merge_stats.json                 # Merge statistics
```

Note: Unlike normalized_yaml, merge_yaml uses a single flat directory since recipes span multiple categories.

### Merging Algorithm

1. Route standalone solutions outside medium merging and report unprocessable inputs.
2. Group media with `RecipeMatcher.group_formulations`: scientific fields must
   match as encoded, including direct and nested stock quantities, reference-only
   stock identities, notes, conditions and preparation. List order is preserved
   because evidence may cite indices and preparation steps are ordered.
3. Select the canonical name with the existing frequency/source-priority rules.
4. Union evidence at each corresponding node without changing its snippets or
   mixing ingredient and stock stages. Retain root references, sources and events.
5. Preserve synonyms/categories and track contributing source files.

`RecipeMatcher.group_recipes` and `find_duplicates` retain the broader,
concentration-independent candidate search. Their results must not be passed
directly to the merger without formulation review; incompatible direct merges
raise an error, even if a candidate fingerprint is supplied.

The stored `merge_fingerprint` keeps its existing schema meaning: an
order-independent, concentration-independent ingredient-set hash. Distinct
formulations can share it. The stricter formulation hash is used for grouping
and filename disambiguation and is recorded in the generated merge event.

For example, otherwise similar recipes with 5 versus 10 g/L NaCl or different pH
values are **not** automatically merged. A common name is not identity evidence.

### Merging Recipes

```bash
# Perform merge (full dataset)
just merge-recipes

# Dry run (see what would be merged)
just merge-recipes true

# Generate statistics only
just merge-stats

# Verify merged recipes
just verify-merges

# Check recipe count reduction
just count-unique-recipes
```

### Example Merged Recipe

Illustrative structure only, not a verified recipe or current corpus output:
```yaml
name: LB medium                    # Canonical (most common)
original_name: LB medium
categories:                        # NEW: Multivalued
  - bacterial
  - specialized

medium_type: COMPLEX
physical_state: LIQUID

ingredients:
  - preferred_term: Tryptone
    concentration: {value: '10', unit: G_PER_L}
    term: {id: CHEBI:36316, label: tryptone}

  - preferred_term: NaCl
    concentration: {value: '10', unit: G_PER_L}
    term: {id: CHEBI:26710, label: sodium chloride}

# NEW: Synonym tracking
synonyms:
  - name: Luria-Bertani medium
    source: TOGO
    source_id: TOGO:M3236
    original_category: bacterial

  - name: LB Broth
    source: MediaDive
    source_id: mediadive.medium:673e1234
    original_category: bacterial

  - name: Lysogeny broth
    source: KOMODO
    source_id: KOMODO:LB_001
    original_category: specialized

# NEW: Provenance tracking
merged_from:
  - TOGO_M3236_Luria-Bertani_LB_medium
  - MediaDive_673e1234_LB_Broth
  - KOMODO_LB_001_Lysogeny_broth

merge_fingerprint: 8f3d2a1b9c4e5f6a7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0

curation_history:
  - timestamp: '2026-02-03T14:23:45.123456Z'
    curator: recipe-merger
    action: Merged 3 duplicate recipes into canonical record
    notes: 'Sources: TOGO:M3236, MediaDive:673e1234, KOMODO:LB_001'
```

### Merge Statistics

Historical illustrative `merge_yaml/merge_stats.json` (not current counts):
```json
{
  "timestamp": "2026-02-03T08:00:00Z",
  "input_recipes": 10595,
  "output_recipes": 344,
  "reduction": 10251,
  "reduction_percentage": 96.8,
  "cross_category_merges": 12,
  "largest_group_size": 17,
  "top_duplicates": [
    {
      "name": "LB medium",
      "count": 8,
      "sources": ["TOGO", "MediaDive", "KOMODO"],
      "categories": ["bacterial", "specialized"]
    }
  ]
}
```

### Validation

Merged recipes undergo verification:

```bash
just verify-merges
```

The legacy verifier checks YAML readability, duplicate names, input accounting,
ingredient-set fingerprints and synonym structure. Its YAML check is **not**
closed-schema validation, and shared names can be legitimate distinct
formulations. Use closed-schema validation and source-to-output claim retention
checks as well. `just audit-merge-freshness` regenerates into a temporary directory
and detects drift without overwriting tracked derived YAML. Old stored merges
must not be treated as repaired merely because the merger code changed.
6. **Category tracking** - All original categories preserved

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        LAYER 1: raw/                             │
│  Original source files (JSON, TSV, SQL, HTML)                   │
│  Immutable, includes README.md provenance                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ just convert-to-raw-yaml
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     LAYER 2: raw_yaml/                           │
│  Mechanical YAML conversion (unnormalized)                       │
│  Preserves original field names and values                       │
│  Regenerable from Layer 1                                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ just import-*
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  LAYER 3: normalized_yaml/                       │
│  LinkML-validated, ontology-grounded recipes                     │
│  Curated, normalized, version controlled                         │
│  ~10,595 recipes                                                 │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ just merge-recipes
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   LAYER 4: merge_yaml/                           │
│  Deduplicated recipes (identical ingredients merged)             │
│  Canonical records with synonym tracking                         │
│  ~344 unique recipes (96.8% reduction)                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Exports & Applications
                              ▼
                    ┌─────────────────────┐
                    │  Browser (app/)     │
                    │  HTML Pages         │
                    │  KGX Export         │
                    │  API Endpoints      │
                    └─────────────────────┘
```

---

## Commands Summary

### Fetch Raw Data (Layer 1)
```bash
just fetch-raw-data              # Fetch all core sources
just fetch-mediadive-raw         # Fetch MediaDive
just fetch-togo-raw [limit]      # Fetch TOGO Medium
just fetch-mediadive-api [limit] # Fetch MediaDive compositions
just fetch-komodo-web            # Fetch KOMODO web data
just fetch-mediadb <path>        # Fetch MediaDB SQL dump
```

### Convert to Raw YAML (Layer 1 → Layer 2)
```bash
just convert-to-raw-yaml all     # Convert all sources
just convert-to-raw-yaml mediadive  # Convert specific source
just convert-mediadive-raw-yaml  # Individual converter
```

### Import to Normalized (Layer 1 → Layer 3)
```bash
just import-mediadive [limit]    # Import MediaDive recipes
just import-togo [limit]         # Import TOGO recipes
just import-atcc                 # Import ATCC recipes
just import-komodo-web           # Import KOMODO recipes
just import-all                  # Import from all sources
```

### Validate Normalized (Layer 3)
```bash
just validate <file>             # 3-layer validation
just validate-all                # Validate all recipes
just validate-schema <file>      # Schema only
just validate-terms <file>       # Terms only
just validate-refs <file>        # References only
```

### Merge Recipes (Layer 3 → Layer 4)
```bash
just merge-recipes               # Perform merge
just merge-recipes true          # Dry run (preview merges)
just merge-stats                 # Generate statistics only
just verify-merges               # Validate merged recipes
just count-unique-recipes        # Show reduction
```

### Statistics
```bash
just show-raw-data-stats         # Raw data counts
just count-recipes               # Normalized recipe counts
just list-recipes                # List all recipes
```

---

## Version Control Strategy

### Included in Git

✅ **Layer 3: `normalized_yaml/`** - Full version control
- All `.yaml` files committed
- Track changes over time
- Enable collaborative curation
- Support diffs and reviews

✅ **Layer 4: `merge_yaml/`** - Deduplicated recipes
- All merged `.yaml` files committed
- `merge_stats.json` tracked
- Regenerable from Layer 3 but version controlled for stability

✅ **Provenance** - README files in all layers
- `raw/*/README.md` - Source documentation
- `raw_yaml/*/README.md` - Conversion notes

### Excluded from Git

❌ **Layer 1: `raw/`** - Too large, regenerable
- `.json`, `.tsv`, `.html`, `.sql` files ignored
- Fetch on demand with `just fetch-*` commands
- Keep README.md for provenance

❌ **Layer 2: `raw_yaml/`** - Regenerable from Layer 1
- All `.yaml` files ignored
- Regenerate with `just convert-to-raw-yaml`

See `.gitignore` for complete patterns.

---

## Best Practices

### Adding New Data Sources

1. **Create raw/ directory**: `mkdir -p raw/newsource/`
2. **Document provenance**: Create `raw/newsource/README.md`
3. **Fetch raw data**: Add `just fetch-newsource` command
4. **Create converter**: Add `src/culturemech/convert/newsource_raw_yaml.py`
5. **Create importer**: Add `src/culturemech/import/newsource_importer.py`
6. **Add commands**: Update `project.justfile` with fetch/convert/import commands
7. **Test pipeline**: Fetch → Convert → Import → Validate

### Updating Existing Data

1. **Re-fetch raw**: `just fetch-<source>-raw` (updates Layer 1)
2. **Reconvert**: `just convert-<source>-raw-yaml` (regenerates Layer 2)
3. **Reimport**: `just import-<source>` (updates Layer 3)
4. **Validate**: `just validate-all` (verify changes)
5. **Review diffs**: `git diff normalized_yaml/` (check what changed)
6. **Commit**: Commit updated normalized recipes

### Data Quality

- **Always validate** before committing normalized recipes
- **Document changes** in curation history
- **Review diffs** carefully when reimporting
- **Keep provenance** up to date in README files
- **Test imports** on small samples first (`--limit 10`)

---

## See Also

- **QUICK_START.md** - Getting started guide
- **IMPLEMENTATION_STATUS.md** - Current data coverage
- **ENRICHMENT_GUIDE.md** - Enhancing recipes with ontology terms
- **CONTRIBUTING.md** - Contributing new recipes or sources

## Recipe families are not ingredient chemical forms

Two different "hierarchies" touch this repo and they are easy to conflate — the
conflation is what produced the dormant importer retired in #339.

**CultureMech owns recipe relationships.** A recipe family groups media that are
variants of one formulation (`R2A agar` and `R2A agar, modified`); a recipe
variant is a documented alteration of another recipe. These live in
`data/normalized_yaml/` and `data/merge_yaml/`, keyed by the stable
`CultureMech:` id every recipe carries. Merging and fingerprinting operate here.

**MediaIngredientMech owns ingredient chemical-form relationships.** Hydrates,
salts and anhydrous parents (`MgSO4·7H2O` under `MgSO4`) are chemical identity
questions, governed by `MAPPING_SEMANTICS.md` Section 3 in that repo, where a
distinct hydration state is a distinct substance with its own formula weight.
CultureMech does not model them and should not: a recipe listing
`MgSO4 x 7 H2O` records what a protocol says to weigh out, and what that string
denotes chemically is MIM's question.

The retired interface assumed MIM published a recipe-shaped ingredient hierarchy
CultureMech could merge on. It never did, and the two are not the same kind of
relationship, so the right integration point is the ingredient-occurrence table
(`output/ingredient_occurrences.tsv`, #337) — an ingredient-to-recipe membership
edge keyed on stable ids in both repos — not a hierarchy import.
