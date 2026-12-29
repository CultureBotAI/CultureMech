# Slice B growth evidence

The assigned interval is bacterial offsets 4800–9599, inclusive, at
`3d84470ad97751a3003a76ec968cbaa0ed969646`. The proposal script's
`iter_recipes(None, None, {'bacterial'}, 4800, 4800)` returned 4,800 files
in 48 batches of 100. The first file is `ird_marine_desulfovibrio_medium_3.yaml`
and the last is `mediadive_6154_Mail_sol_C30.yaml`.

## Progress

Batch 4800–4899 is in progress. Through offset 4829, 30 proposal files
contain 12 PubMed candidates across six files. One was marked `SUPPORT`
and 11 remain `REVIEW`. The other 24 files have zero candidates.
Three distinct observations have been added to two normalized records.
Two observations share one verified genome and one is variant-specific.

## Accepted observations

| Offset and record | Strain | Basis and limits |
| --- | --- | --- |
| 4809 · `CultureMech:006956` | *Streptomyces zagrosensis* HM 1154, DSM 42018 | [BacDive 16018](https://bacdive.dsmz.de/strain/16018), reference 21422, records growth and colony morphology on ISP 2 formulation 5265. The agar concentration differs from the parent. The claim is scoped to the new variant. The record at 4812 already links to 4809 as a source duplicate. |
| 4819 · `CultureMech:001681` | *S. zagrosensis* HM 1154, DSM 42018 | The same [BacDive record](https://bacdive.dsmz.de/strain/16018) marks growth on ISP 4, explicitly identified as DSM 547. Its strain aliases include CECT 8305, the strain named by [GCA_014203645.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014203645.1/). |
| 4819 · `CultureMech:001681` | *Streptomyces polymachus* T258, KACC 18247, NBRC 110905 | [PMID 25899502](https://pubmed.ncbi.nlm.nih.gov/25899502/) reports growth on numbered ISP 4 and separately describes aerial spores there. [DSMZ](https://www.dsmz.de/microorganisms/medium/pdf/DSMZ_Medium547.pdf) identifies ISP 4 as medium 547. The abstract does not verify the normalized concentrations. [Taxon 1550619](https://ddbj.nig.ac.jp/tx_search/1550619?view=info) confirms the type deposits. The NCBI genome lookup returned an empty object, so the assembly remains unresolved. |

Only the ISP 4 observation for T258 is counted from that paper. Other
ISP numbers in the abstract have unresolved formulation matches or fall
outside this batch. No assay endpoint or metabolite yield was imported
as a growth measurement.

## Rejected near misses

All three hits below matched the words “isolation medium” for
`CultureMech:007150` (MediaDB 252), a defined liquid formulation.

| PMID | Reason for exclusion |
| --- | --- |
| [35066396](https://pubmed.ncbi.nlm.nih.gov/35066396/) | The named strains have explicit outcomes on a new chromogenic solid medium. The abstract does not establish a match to MediaDB 252 or a variant of it. |
| [16346171](https://pubmed.ncbi.nlm.nih.gov/16346171/) | The abstract leaves the isolate unnamed and attributes the doubling time to supplemented media. Neither side can be pinned to this record. |
| [35103809](https://pubmed.ncbi.nlm.nih.gov/35103809/) | The study pools sponge isolates across seven agars. The abstract does not link a specified strain to this medium. |

The remaining eight `REVIEW` candidates through offset 4829 are accounted for below.

| Offset | PMID | Decision |
| --- | --- | --- |
| 4808 and 4822 | 7153333, 20005265, 35261128 | Excluded pathogen-related leads from further cultivation work. No claims were applied. |
| 4809 | 25030519 | The paper verifies the type-strain aliases and reports ISP2 morphology. Its abstract does not distinguish the parent from formulation 5265. Retained for identity only. |
| 4809 | 41125992 | CLV91 is described as sequenced. The abstract does not supply an assembly or collection number or pin the local agar formulation. |
| 4812 | 31692847 | The collection numbers belong to the assay panel. The ISP-2 purification statement concerns the unnamed isolates. |
| 4812 | 40098520 | Genus-level isolate numbers and a fermentation medium do not establish a named deposited strain on the local agar. |
| 4812 | 35715695 | PSAA01 has an MTCC deposit, but the species is unresolved and the production experiment cannot be assigned to the local solid formulation. |

## Commands and validation

- Before edits, `just validate-growth` exited 0. The resulting TSV contained
  1,192 checks with 311 `MISSING_CACHE`, 820 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE` and zero snippet mismatches. These counts match the
  owner's baseline. A private copy is retained for row-level comparison.
- `just propose-growth --category bacterial --offset 4800 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  runs serially with a local response check for HTTP 429 and repeated
  unusable responses. The check distinguishes a valid zero count from
  a missing response body.
- `just fetch-pubmed --pmids 25030519 --rate 0.5 --dry-run` inspected the
  selection without a second live PubMed job. The proposer already cached
  abstracts. The archival fetch awaits the end of the serial batch.
- Ran `just apply-growth --proposal-dir .temp/growth-b/vetted` and
  `just apply-growth --proposal-dir .temp/growth-b/paper`, each as a
  preview and again with `--apply` on private copies. The writer omits
  qualitative evidence and strain fields. Curated those separately and used
  round-trip YAML to preserve the original layout and history. Three DSMZ
  observations in the preview await their offsets and are excluded from totals.
- `just validate data/normalized_yaml/bacterial/isp_medium_4.yaml` passed.
  `just validate data/normalized_yaml/bacterial/isp2_medium.yaml` first
  flagged a pre-existing citation title mismatch. The cached official
  payload for medium 987 gave the title `ISP 2 MEDIUM`. Correcting the
  title while retaining the citation and evidence resolved the error.
  The repeated validation and `git diff --check` passed.
- At the ISP checkpoint, `just validate-growth` exited 0 with 1,196 items.
  All baseline rows were retained. The four additions were one `OK` and
  three `MISSING_REFERENCE` for BacDive URLs. The gate recognizes only
  PMID and DOI citations. All four snippets were independently found as
  literal substrings in the corresponding files under `references_cache/`.
  Counts were 311 `MISSING_CACHE`, 823 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`
  and zero snippet mismatches.

## Source access

Shared-library lookups for the selected sources returned generic failures
through Drive. Public provider copies were inspected and cached in the
worktree. No shared copy is claimed. The DSM 9630 and DSM 21796 detail
URLs returned a generic search page, so those pages supply no evidence.
Source files, logs and proposals stay outside Git.
