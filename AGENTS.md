# CultureMech repository guidance

Use this file as the repository-level contract. Detailed workflows live in
`.claude/skills/*/SKILL.md`; follow the relevant skill rather than duplicating
its procedure here.

Use [review-yaml-category](.claude/skills/review-yaml-category/SKILL.md) when a
request audits a coherent recipe category or cohort rather than one named YAML
record.

## Python runtime

Python 3.13 is the maintained development and GitHub Actions runtime, selected
by `.python-version`. CI runs each test tier on this one minor version to
avoid duplicate environment installation and test runs. The broader
`requires-python` metadata remains the package installation compatibility
floor; it is not a promise of a CI matrix. Add another CI version only for a
documented dependency or consumer requirement.

## Fact-based answers only

Never state a comparison, count, status, or historical claim without having
verified it in the current conversation via a tool call (`gh`, `git`, `grep`,
`Read`, etc.). "I recall," "this is typically the case," or a prior summary
are not verification — recipe data and repository state change between turns
and across concurrent sessions.

- Prefer a live check over memory: `gh api`/`gh pr view`/`gh issue view` over
  a remembered issue list; `git log`/`git blame` over a recalled commit; a
  fresh `Read` over trusting an earlier read of the same file.
- Derived artifacts can lag the source they were generated from — see "Data
  authority" below for the exact source of each file; it is not always
  `data/normalized_yaml/` directly. Do not quote a count or a record's
  current state from a derived file without confirming it against its
  actual immediate source or regenerating.
- This repo's own local checkout can lag its `origin/main`; verify against
  `gh api` or a fresh `git fetch`, not the working tree on disk alone, before
  asserting what the repository currently contains.
- "Do not invent ontology IDs, labels, citations, or evidence" (see "Recipe
  and schema editing rules" below) is a special case of this same rule —
  verify before asserting, and say "unresolved" rather than force a plausible
  guess.
- If a claim cannot be verified this session, say so ("I did not check X" /
  "I do not know") instead of presenting a plausible guess as fact.
- Re-verify rather than repeat: restating an earlier claim in this same
  conversation without re-checking it is exactly the failure mode this rule
  exists to prevent.

## Data authority

- `data/raw/`: immutable upstream captures. Large payloads are ignored; source
  README files are tracked.
- `data/raw_yaml/`: mechanical, reproducible conversion output. Do not curate.
- `data/normalized_yaml/`: authoritative, version-controlled recipe corpus.
- `data/merge_yaml/merged/`: derived canonical merges. Regenerate; do not edit
  instead of fixing normalized inputs or merge rules.
- `src/culturemech/schema/culturemech.yaml`: authoritative schema. Generated
  dataclasses and schema documentation must change in the same commit.
- `src/culturemech/data/mediaingredientmech/label_index.csv`: immutable,
  packaged MIM ingredient-resolution snapshot. The adjacent metadata pins the
  full source commit, hash, row count, and contract. Verify offline with
  `just check-mim-label-index`; refreshes are preview-only unless `--apply` is
  explicit and must use a full 40-character MIM SHA.
- `app/data.js`, `pages/normalized/`: ignored CI outputs, generated directly
  from `data/normalized_yaml/`. Never hand-edit or commit them.
- `pages/media/`: ignored CI output, generated from `data/merge_yaml/merged/`
  (not `data/normalized_yaml/` directly) — see `docs/DATA_LAYERS.md`. Never
  hand-edit or commit it.
- Other generated page assets (`pages/index.html`, `pages/style.css`, and
  `pages/mermaid-init.js`): ignored CI outputs. Never hand-edit or commit
  them; see `docs/DATA_LAYERS.md` for the full list. `pages/bacterial/`,
  `pages/algae/`, `pages/archaea/`, `pages/fungal/`, and `pages/specialized/`
  are legacy per-category output the renderer no longer writes (see
  `.gitignore`) — blocked from re-add, not actively regenerated.

## Required validation

Choose checks by changed surface:

- Python: `just test-fast` when available, otherwise targeted `uv run pytest ...`;
  run the full `just test` for cross-cutting changes.
- One recipe: `just validate path/to/recipe.yaml` plus relevant semantic checks.
- Corpus or schema: `just validate-strict`, `just assign-ids-check`, and
  `just validate-products`. Regenerate schema-derived files after schema edits.
- MIM resolver or KGX ingredient identity: `just check-mim-label-index`, focused
  resolver/KGX tests, and the installed-wheel resource smoke.
- Merge inputs/rules: `just verify-merges` and `just audit-merge-freshness`.
- Renderer/browser: renderer tests plus `python -m culturemech.web_artifacts`
  after generating browser data and normalized pages.

`just validate-all` aggregates open-schema LinkML failures; `validate-strict`
is the closed-schema corpus gate and rejects unknown fields.

## Recipe and schema editing rules

- IDs are permanent. Never reuse, renumber, or hand-pick an apparently free ID.
  Run `just assign-ids-check`; use `just assign-ids --dry-run` before applying
  assignments, then refresh the registry with `just refresh-id-registry`.
- `curation_history` is append-only. Add a dated event describing the evidence
  and exact change; do not rewrite or delete earlier events.
- Preserve YAML presentation. Use the repository round-trip helpers/ruamel.yaml,
  modify only intended nodes, and review the diff for whole-file reflow.
- Bulk mutators default to preview. Support `--dry-run`; require an explicit
  apply action, summarize changed/skipped/failed records, and fail nonzero on
  partial output.
- Do not invent ontology IDs, labels, citations, or evidence. Verify ID/label
  correspondence and preserve primary-source provenance. Keep unresolved
  values explicit rather than forcing a plausible grounding.
- For publication-time ingredient identity, use
  `culturemech.ingredients.mim_label_index`; do not add a second fuzzy or
  sibling-checkout resolver. Hydrate counts, digits, and formula punctuation
  are identity-significant.

## External dependencies

`culturebotai-claw` supplies shared browser/QC helpers. Configure it through
`PYTHONPATH` when composition graphs or the QC dashboard are required. The page
renderer may run without it only in an explicit degraded mode: it warns and
publishes a visible notice. External data and embedding paths come from recipe
arguments or `CMM_AUTOMATION_DATA_DIR`, `MICROBE_MEDIA_PARAM_DIR`, and
`KG_MICROBE_EMBEDDINGS`; never commit workstation paths.

## Skill routing

- New records/IDs: [`create-recipe`](.claude/skills/create-recipe/SKILL.md), then [`manage-identifiers`](.claude/skills/manage-identifiers/SKILL.md).
- Recipe QA: [`review-recipes`](.claude/skills/review-recipes/SKILL.md); broad schema/pipeline audits:
  [`audit-schema-gaps`](.claude/skills/audit-schema-gaps/SKILL.md); quick diagnosis: [`schema-gap-analysis`](.claude/skills/schema-gap-analysis/SKILL.md).
- Single-record scientific curation: [`curate-yaml-record`](.claude/skills/curate-yaml-record/SKILL.md).
- Growth-media causal mechanism edges (`causal_graphs`) and UniProtKB protein
  examples (`protein_examples`): [`curate-causal-graphs`](.claude/skills/curate-causal-graphs/SKILL.md) and
  [`curate-protein-examples`](.claude/skills/curate-protein-examples/SKILL.md).
- Add a DOI/PMID paper to an existing record, with variant and organism
  taxonomy accounting: [`culturemech-add-paper-citation`](.claude/skills/culturemech-add-paper-citation/SKILL.md).
- Ingredient concentrations, units, and DOI/PURL-backed amount evidence:
  [`review-ingredient-concentrations`](.claude/skills/review-ingredient-concentrations/SKILL.md).
- Sources: [`fetch-source`](.claude/skills/fetch-source/SKILL.md) or [`scrape-jcm-media`](.claude/skills/scrape-jcm-media/SKILL.md).
- Grounding: [`id-label-correspondence`](.claude/skills/id-label-correspondence/SKILL.md) and [`match-kg-microbe`](.claude/skills/match-kg-microbe/SKILL.md).
- Research: [`deep-research-medium`](.claude/skills/deep-research-medium/SKILL.md) and [`research-ingredient-roles`](.claude/skills/research-ingredient-roles/SKILL.md).
- Visualization: [`generate-ingredient-umap`](.claude/skills/generate-ingredient-umap/SKILL.md) and [`render-media-role-graph`](.claude/skills/render-media-role-graph/SKILL.md).
- Reporting/backlog: [`stats-report`](.claude/skills/stats-report/SKILL.md), [`list-ingredients`](.claude/skills/list-ingredients/SKILL.md) (corpus-wide
  ingredient list), and [`next-tasks`](.claude/skills/next-tasks/SKILL.md); full open-issue queue
  triage: [`review-open-issues`](.claude/skills/review-open-issues/SKILL.md).

Run `uv run python scripts/validate_claude_skills.py` after changing a skill.

## Claude permissions and hooks

Keep `.claude/settings.local.json` untracked and narrowly task-scoped. Start
from `.claude/settings.example.json`; do not grant wildcard `uv run`, package
uninstallation, `sudo`, repository creation, or broad shell access.

Coordination hooks are intentionally disabled when
`KG_MICROBE_ORCHESTRATION_ROOT` is unset. When set, the checker and status
directory are required; lock-check errors fail closed. See `.claude/hooks/README.md`.

## Agent entry points

- This file is read by Codex and Antigravity directly and by Claude Code through
  the `CLAUDE.md` symlink; keep it the only instruction file.
- Native curation and review skills live in `.claude/skills/` and are exposed
  under `.agents/skills/`; the record and category review skills use CLAW's
  structured output contract in `docs/record-reviews.md`.
