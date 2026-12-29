# Bacterial growth evidence, slice A

**11 distinct strain–medium pairs added to two normalized records.** The DSMZ catalogue explicitly lists each medium for the named deposit. These are collection conditions. The records make no claim about measured growth rates or yields. Each of the 11 strains has an NCBITaxon term. Ten have verified assembly links. Two assemblies for DSM 6768 count as one example.

| Offset | Record | DSMZ medium | Strains | Strains with assemblies |
| ---: | --- | ---: | ---: | ---: |
| 5 | [CultureMech:001720](data/normalized_yaml/bacterial/10_mh_medium.yaml) | 593 | 9 | 8 |
| 10 | [CultureMech:001708](data/normalized_yaml/bacterial/15_mh_medium.yaml) | 582 | 2 | 2 |

Each organism entry cites the individual collection page. Assembly links use the deposit number or a documented strain alias. For example, [DSM 15157](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15157) is SM19 in [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000397065.2/). The records preserve these distinctions.

- [DSM 5928](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5928) retains the collection name *Halomonas salina*. NCBI uses *Halomonas halophila* for [the same deposit](https://www.ncbi.nlm.nih.gov/biosample/SAMN34164688/).
- [DSM 6767](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6767) has a sequence attribution warning. Its medium is explicit, but I found no reliable assembly match in the NCBI Datasets results. I excluded the disputed sequence and did not substitute the type strain's genome.

## PubMed stop and coverage

The assigned range is 0–4,799 in the proposal script's sorted bacterial paths at `3d84470ad9`. **No 100-record batch is complete.** I stopped the offset 0 run during offset 23 after 187 consecutive searches returned valid, nonempty JSON bodies with empty ID lists. No HTTP 429 was logged. The first 23 proposal files cover offsets 0–22. They contain zero candidates, including zero marked REVIEW. The remaining 4,777 paths have no completed proposal from this run.

The zero results need rechecking. In particular, the offset 22 query for “1/10 R2A AGAR” and growth returned no IDs even though [PMID 14711672](https://pubmed.ncbi.nlm.nih.gov/14711672/) includes both terms. This is a warning about search coverage. It does not identify the cause. Restart at offset 0 once the shared endpoint is cleared. No second batch was launched.

## Rejected and unresolved leads

- [PMID 14711672](https://pubmed.ncbi.nlm.nih.gov/14711672/) reports colony formation for a subset of isolates in aggregate. Its abstract does not identify which collection strains grew or establish the exact JCM 804 formulation.
- The MediaDive tables for [J1273](https://mediadive.dsmz.de/strains/medium/J1273) and [J1088](https://mediadive.dsmz.de/strains/medium/J1088) list collection numbers with empty growth fields. I did not treat those rows alone as confirmation.
- [DSM 25613–25615](https://mediadive.dsmz.de/strains/medium/1388) and [DSM 6004–6007](https://mediadive.dsmz.de/strains/medium/593) had genus-only names in the screened tables. I did not establish genome identities for those rows.

## Commands and verification

- `just propose-growth --category bacterial --offset 0 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` stopped with exit 130 as described above. No proposed PMIDs were available for `just fetch-pubmed`.
- `just apply-growth --proposal-dir .temp/vetted` and `just apply-growth --proposal-dir .temp/vetted --apply` ran against private copies of the two records. The repeat preview proposed zero further additions. The writer omits strain and evidence fields for qualitative catalogue entries. I used ruamel.yaml to carry the validated additions into the originals with the strain numbers, literal excerpts, source links and appended history. No formulation or variant changed.
- `just validate data/normalized_yaml/bacterial/10_mh_medium.yaml` and `just validate data/normalized_yaml/bacterial/15_mh_medium.yaml` passed schema and term validation and all 19 and 11 reference checks, respectively. The label cache was populated using the OLS adapter for NCBITaxon to conserve disk space. Both original records reproduced a title mismatch. I corrected only the existing citation titles to match the names in the hash-verified MediaDive captures and retained the identifiers and source notes.
- `just validate-growth` exited 0 before and after curation. The validator recognizes PMIDs and DOIs only. All 11 additional MISSING_REFERENCE rows are the new DSMZ URLs. I compared the full verdict tables and found no lost rows. I verified every new snippet verbatim in both the original DSMZ HTML and the corresponding reference validator cache. The longest excerpt is three words.
- `just validate-strict` and `just assign-ids-check` passed across 15,915 records. `git diff --check` passed.

| Growth gate | Untouched | After curation |
| --- | ---: | ---: |
| Checked | 1,192 | 1,203 |
| MISSING_CACHE | 311 | 311 |
| MISSING_REFERENCE | 820 | 831 |
| NO_EVIDENCE | 61 | 61 |
| SNIPPET_NOT_IN_ABSTRACT | 0 | 0 |

## Product and merge checks

- `just validate-products` initially reported the missing SSSOM file. After `just generate-sssom`, `just validate-products` passed with 91 non-blocking warnings. The generated product remains ignored.
- `just verify-merges` exited 1 with 1,246 name conflicts and 3,286 fingerprint issues in the tracked merge layer. The paths and contents of the merged YAML files are unchanged from `3d84470ad9`. Both edited inputs still have their original formulation fingerprints, and both source names occur in the tracked merge membership lists.
- `just audit-merge-freshness` exited 1. A fresh derivation produced 10,786 records against 6,325 tracked. It found 2,049 changed, 4,276 only in the tracked set and 8,737 only in the fresh set. This is a corpus-wide comparison. No merged files were edited.

## Source retention

The shared library lookup did not return verified copies. I retained public source captures, checksums, proposal files, the monitor log and draft inputs in the private worktree. The worktree-only instruction precluded writing to the external library. No captures or generated reports are part of the branch.
