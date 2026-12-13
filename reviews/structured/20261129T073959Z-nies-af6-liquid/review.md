# NIES AF-6 liquid formulation and bounded reciprocal-link review

- Review: 20261129T073959Z-nies-af6-liquid
- Repository: CultureBotAI/CultureMech
- Started UTC: 2026-11-29T07:39:59Z
- Finished UTC: 2026-11-29T07:39:59Z
- Reviewer: codex (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The new NIES liquid recipe and qualified reciprocal AF-6 family link are supported within the declared scope. Quantities preserve stock-versus-medium basis and source chemical specificity; KUYO growth remains non-axenic.

## Scope And Provenance

One new recipe plus only its reciprocal link in the existing parent.

Selection: Exact two files changed in the intel-eco canary.
Coverage: partial; 2 reviewed / 2 in the declared population.
Source: working_tree at Git base 13c710defa9eddf17dab531f40b915e449f68663.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| CultureMech:015921 | data/normalized_yaml/specialized/nies_af6_liquid.yaml # Entire new recipe, including all direct/stock concentrations and KUYO evidence | maintained | NIES AF-6 liquid |
| CultureMech:008317 | data/normalized_yaml/bacterial/af6.yaml # New variant_children entry and append-only curation event only | maintained | AF6 parent reciprocal link |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| id-registry | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| id-catalog | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| readme-stats | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| variant-links | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| id-check | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| catalog-check | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| schema | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| references | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| terms | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| fast-tests | passed | True | CultureMech:015921, CultureMech:008317 | Full fast tier: 16319 passed, 23 skipped, one historical provenance failure. Missing historical Git objects fetched; the single failed test rerun successfully. No code or scientific data changed to obtain the pass. |
| concentration-plausibility | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |
| duplicate-artifacts | passed | True | CultureMech:015921, CultureMech:008317 | Actual native command completed successfully; durable run log retained outside Git. |

## Scientific And Domain Assessments

### Direct concentrations, stock concentrations and addition basis

quantity: supported. Targets: CultureMech:015921.

The nominal 100 mL NIES recipe scales by ten to per-liter units. MES is 400 mg/L; PIV is 5 mL/L. Stock solutes remain mg/L of stock rather than being flattened into medium. Calcium carbonate and zinc chloride are omitted as instructed.

Decision=add. Vitamin B6/B12 and Fe-citrate remain at source-level identity; no unspecified salt, oxidation state, or isomer is inferred. Water basis and stock preparation are stated explicitly. No unsupported sterilization conditions are added.

### KUYO strain, medium attribution and non-axenic scope

evidence: supported. Targets: CultureMech:015921.

Methods and results support KUYO cultivation in NIES AF-6 at the reported light/temperature/vessel conditions. NIES-2891 feeding dependence is not transferred to KUYO, and absence of added food is not equated with axenic growth.

### Qualified AF-6 parent-child relationship

identity: supported. Targets: CultureMech:015921, CultureMech:008317.

DERIVED_FROM denotes a formulation-family relationship. The independent NIES transcription avoids the parent imported-unit defects; the reciprocal link is structurally valid and does not claim source identity.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| nies | https://mcc.nbrp.jp/02medium-e.html; AF-6 table and footnotes; PIV table and zinc replacement footnote | supports | Independently checked all 14 direct quantities, six stock solutes, and PIV addition. Both tables use a 100 mL preparation basis; explicit nominal water/stock volumes support scaling by ten. NIES omits calcium carbonate and substitutes zinc sulfate heptahydrate for zinc chloride. |
| paper | doi:10.3389/fmicb.2026.1821058; Methods 2.1 and 2.3; Results 3.1 and 3.3 | supports | Primary full text identifies NIES AF-6 with PIV and MES, and KUYO growth without exogenous microorganism feeding. Algal and bacterial associates remain. NIES-2891 requires additional algal feeding and is excluded from the unfed target claim. |
| nbrc | https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=964; Medium 964 composition and P IV stock table | supports | NBRC includes calcium carbonate and optional agar. Supports a qualified AF-6 family link, not exact equivalence or validation of imported parent quantities. |
| taxon | https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=74790; NCBI Taxonomy exact-name esearch and efetch | supports | Species identity Paramecium bursaria is confirmed at taxon 74790; this is not strain authentication. |

## Limits And Additional Notes

- Self-review, not independent expert certification.
- The initial live reference run failed on raw HTML, abstract-only retrieval and descriptive titles. Titles and quote rendering were corrected; the final native reference run uses faithful, checksum-provenanced text extracted from retained NIES HTML and Europe PMC full text. Raw captures and cache provenance remain outside Git.
- The paper names the NIES formula but does not independently measure each concentration; current official recipe quantities are separately attributed.
- Legacy NBRC parent concentrations and historical citations are outside the reviewed scope and remain unresolved.
- No broad chemical ontology grounding is inferred; exact source-level ingredient names are retained.
- Mac Intel validation environment excludes optional numba/llvmlite embedding packages after their source build failed. Embedding functionality was not tested.
- Generated merged-corpus freshness is a separately scheduled baseline concern; this normalized-record curation does not regenerate the entire merged corpus.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261129T073959Z-nies-af6-liquid
kind: batch
repository: CultureBotAI/CultureMech
title: NIES AF-6 liquid formulation and bounded reciprocal-link review
started_at: '2026-11-29T07:39:59Z'
finished_at: '2026-11-29T07:39:59Z'
reviewer:
  identity: codex
  kind: agent
  model: gpt-6
  independence: self_review
  independence_basis: The same agent authored the curation and checked it against
    independently captured primary and official collection sources.
skill: culturemech-agentic-curation; create-recipe; review-ingredient-concentrations
completion: completed
verdict: pass_with_limitations
scientific_review: true
summary: The new NIES liquid recipe and qualified reciprocal AF-6 family link are
  supported within the declared scope. Quantities preserve stock-versus-medium basis
  and source chemical specificity; KUYO growth remains non-axenic.
source:
  git_revision: 13c710defa9eddf17dab531f40b915e449f68663
  state: working_tree
  inputs:
  - path: data/normalized_yaml/bacterial/af6.yaml
    sha256: acbe54e8b8dbb9cf97d153db4884e07d74a5f414f9c43b5841044e1da4173441
    role: target
  - path: data/normalized_yaml/specialized/nies_af6_liquid.yaml
    sha256: aec69f92616bfefde6dfaca3f9eac9caf184d940b1433c9bc9985d7fab66bc47
    role: target
  - path: src/culturemech/schema/culturemech.yaml
    sha256: 3c2c53803f390594326661394d88dafcf748db95ca1b4864204dcc7269ef9fc4
    role: context
scope:
  description: One new recipe plus only its reciprocal link in the existing parent.
  selection: Exact two files changed in the intel-eco canary.
  coverage: partial
  population_size: 2
  reviewed_target_ids:
  - CultureMech:015921
  - CultureMech:008317
  exclusions:
  - target: Unchanged AF6 parent ingredients, historical citations and other corpus
      records
    reason: Parent import quantity and stock-flattening defects remain unresolved;
      this review does not certify them.
targets:
- target_id: CultureMech:015921
  path: data/normalized_yaml/specialized/nies_af6_liquid.yaml
  label: NIES AF-6 liquid
  kind: maintained
  record_class: MediaRecipe
  selector: Entire new recipe, including all direct/stock concentrations and KUYO
    evidence
  owner_paths:
  - repository: CultureBotAI/CultureMech
    path: data/normalized_yaml/specialized/nies_af6_liquid.yaml
    role: authoritative normalized recipe
- target_id: CultureMech:008317
  path: data/normalized_yaml/bacterial/af6.yaml
  label: AF6 parent reciprocal link
  kind: maintained
  record_class: MediaRecipe
  selector: New variant_children entry and append-only curation event only
  owner_paths:
  - repository: CultureBotAI/CultureMech
    path: data/normalized_yaml/bacterial/af6.yaml
    role: authoritative normalized recipe
checks:
- check_id: id-registry
  name: id-registry
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just refresh-id-registry
  exit_code: 0
- check_id: id-catalog
  name: id-catalog
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just refresh-id-catalog
  exit_code: 0
- check_id: readme-stats
  name: readme-stats
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just update-readme-stats
  exit_code: 0
- check_id: variant-links
  name: variant-links
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just validate-media-variant-links
  exit_code: 0
- check_id: id-check
  name: id-check
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just assign-ids-check
  exit_code: 0
- check_id: catalog-check
  name: catalog-check
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just check-id-catalog
  exit_code: 0
- check_id: schema
  name: schema
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just validate-strict data/normalized_yaml/specialized/nies_af6_liquid.yaml
    data/normalized_yaml/bacterial/af6.yaml --workers 1 --quiet
  exit_code: 0
- check_id: references
  name: references
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: .venv/bin/python scripts/validate_recipe_references.py data/normalized_yaml/specialized/nies_af6_liquid.yaml
    --config /Users/marcin/agent-work/claw/fleet-ops/intel-eco/20261129T0700Z/culturemech/reference-validator.yaml
    --cache-dir /Users/marcin/agent-work/claw/fleet-ops/intel-eco/20261129T0700Z/culturemech/inspected-reference-cache
    --json
  exit_code: 0
- check_id: terms
  name: terms
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just validate-terms data/normalized_yaml/specialized/nies_af6_liquid.yaml
  exit_code: 0
- check_id: fast-tests
  name: fast-tests
  status: passed
  required: true
  summary: 'Full fast tier: 16319 passed, 23 skipped, one historical provenance failure.
    Missing historical Git objects fetched; the single failed test rerun successfully.
    No code or scientific data changed to obtain the pass.'
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: uv run --extra dev pytest tests/test_record_review_contract.py::test_every_saved_structured_bundle_is_valid
    --no-cov -q
  exit_code: 0
- check_id: concentration-plausibility
  name: concentration-plausibility
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just audit-concentration-plausibility
  exit_code: 0
- check_id: duplicate-artifacts
  name: duplicate-artifacts
  status: passed
  required: true
  summary: Actual native command completed successfully; durable run log retained
    outside Git.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  command: just audit-merged-duplicates
  exit_code: 0
evidence:
- evidence_id: nies
  kind: authority
  reference: https://mcc.nbrp.jp/02medium-e.html
  locator: AF-6 table and footnotes; PIV table and zinc replacement footnote
  accessed_at: '2026-11-29T07:39:59Z'
  support: supports
  snapshot_sha256: c2582aabd39ecee3086dd268a52be6d56ba001fee898ed122155f7e03ce1a8cc
  summary: Independently checked all 14 direct quantities, six stock solutes, and
    PIV addition. Both tables use a 100 mL preparation basis; explicit nominal water/stock
    volumes support scaling by ten. NIES omits calcium carbonate and substitutes zinc
    sulfate heptahydrate for zinc chloride.
- evidence_id: paper
  kind: primary_source
  reference: doi:10.3389/fmicb.2026.1821058
  locator: Methods 2.1 and 2.3; Results 3.1 and 3.3
  accessed_at: '2026-11-29T07:39:59Z'
  support: supports
  snapshot_sha256: ae2b61fb99d08af221014527b67cf2e0333ce500199a6a956e58395325e181f4
  summary: Primary full text identifies NIES AF-6 with PIV and MES, and KUYO growth
    without exogenous microorganism feeding. Algal and bacterial associates remain.
    NIES-2891 requires additional algal feeding and is excluded from the unfed target
    claim.
- evidence_id: nbrc
  kind: authority
  reference: https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=964
  locator: Medium 964 composition and P IV stock table
  accessed_at: '2026-11-29T07:39:59Z'
  support: supports
  snapshot_sha256: f0982953a5e6c9c071a690afa6acb16e5cf3c8e3f394a0bec5de7bbdd3e1d87b
  summary: NBRC includes calcium carbonate and optional agar. Supports a qualified
    AF-6 family link, not exact equivalence or validation of imported parent quantities.
- evidence_id: taxon
  kind: database
  reference: https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=74790
  locator: NCBI Taxonomy exact-name esearch and efetch
  accessed_at: '2026-11-29T07:39:59Z'
  support: supports
  snapshot_sha256: 64e2998d1c5b5dadbfff676e9573ba0cbaa96cf8bda62b3659bbcc125bb352cf
  summary: Species identity Paramecium bursaria is confirmed at taxon 74790; this
    is not strain authentication.
assessments:
- assessment_id: formulation
  area: quantity
  topic: Direct concentrations, stock concentrations and addition basis
  outcome: supported
  summary: The nominal 100 mL NIES recipe scales by ten to per-liter units. MES is
    400 mg/L; PIV is 5 mL/L. Stock solutes remain mg/L of stock rather than being
    flattened into medium. Calcium carbonate and zinc chloride are omitted as instructed.
  target_ids:
  - CultureMech:015921
  evidence_ids:
  - nies
  metrics:
  - name: Inspected structured concentration fields
    value: 21
    unit: fields
    definition: 14 direct ingredient concentration fields, six PIV stock solute concentration
      fields, and one stock-addition concentration field. Each checked against the
      source table or footnote.
    denominator: 21
    minimum: 0
    maximum: 21
  details: Decision=add. Vitamin B6/B12 and Fe-citrate remain at source-level identity;
    no unspecified salt, oxidation state, or isomer is inferred. Water basis and stock
    preparation are stated explicitly. No unsupported sterilization conditions are
    added.
- assessment_id: cultivation
  area: evidence
  topic: KUYO strain, medium attribution and non-axenic scope
  outcome: supported
  summary: Methods and results support KUYO cultivation in NIES AF-6 at the reported
    light/temperature/vessel conditions. NIES-2891 feeding dependence is not transferred
    to KUYO, and absence of added food is not equated with axenic growth.
  target_ids:
  - CultureMech:015921
  evidence_ids:
  - paper
  - taxon
- assessment_id: family-link
  area: identity
  topic: Qualified AF-6 parent-child relationship
  outcome: supported
  summary: DERIVED_FROM denotes a formulation-family relationship. The independent
    NIES transcription avoids the parent imported-unit defects; the reciprocal link
    is structurally valid and does not claim source identity.
  target_ids:
  - CultureMech:015921
  - CultureMech:008317
  evidence_ids:
  - nies
  - nbrc
findings: []
actions: []
limitations:
- Self-review, not independent expert certification.
- The initial live reference run failed on raw HTML, abstract-only retrieval and descriptive
  titles. Titles and quote rendering were corrected; the final native reference run
  uses faithful, checksum-provenanced text extracted from retained NIES HTML and Europe
  PMC full text. Raw captures and cache provenance remain outside Git.
- The paper names the NIES formula but does not independently measure each concentration;
  current official recipe quantities are separately attributed.
- Legacy NBRC parent concentrations and historical citations are outside the reviewed
  scope and remain unresolved.
- No broad chemical ontology grounding is inferred; exact source-level ingredient
  names are retained.
- Mac Intel validation environment excludes optional numba/llvmlite embedding packages
  after their source build failed. Embedding functionality was not tested.
- Generated merged-corpus freshness is a separately scheduled baseline concern; this
  normalized-record curation does not regenerate the entire merged corpus.
links:
- https://doi.org/10.3389/fmicb.2026.1821058
```
