# Slice C growth evidence

The collection review added **36 supported strain–medium pairs across 6 normalized records** on `research/growth-examples-c-20261228`, based on `3d84470ad9`. The pairs cover **29 distinct DSM strains**. NCBI Datasets confirmed 25 distinct assemblies for 31 pairs. All 36 have scientific names and collection numbers. Ten observations apply only to one of 8 named variants. The other 26 support the parent medium.

The PubMed batch stopped on repeated zero-hit searches. UTEX returned HTTP 429. The 8 collection leads in REVIEW below are excluded from the count. This is a partial search of slice C.

## Coverage

I used the proposal script’s sorted paths and zero-based offsets, then classified the normalized YAML with `scripts.record_kinds.is_solution_record`. The counts below measure the inventory. Literature coverage is reported separately.

| Category | Inclusive offsets | Files | Media | Stock or solution records |
| --- | --- | ---: | ---: | ---: |
| bacterial | 9600–14332 | 4,733 | 4,020 | 713 |
| archaea | 0–746 | 747 | 745 | 2 |
| specialized | 0–454 | 455 | 455 | 0 |
| algae | 0–253 | 254 | 253 | 1 |
| fungal | 0–125 | 126 | 126 | 0 |
| **Total** | | **6,315** | **5,599** | **716** |

The bacterial directory contained 14,333 paths. Offset 14333 is the exclusive end. Offsets 9600–10075 are all standalone solutions. A solution identifier cannot establish use of a complete medium.

## PubMed stop and validation

- Ran `just propose-growth --category bacterial --offset 9600 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` once with a local response monitor. Stopped on repeated empty result lists after 30 parsed ESearch replies with zero hits. These were valid zero-count results. PubMed returned no HTTP 429 during this run. Seven empty proposals were written for offsets 9600–9606. Offset 9607 was interrupted (exit 130). The batch is incomplete and the shared endpoint remains stopped.
- `just apply-growth --proposal-dir workspace/reports/growth_evidence_proposals/bacterial` previewed 7 proposals and 0 changes. There were no PMIDs to fetch or approved proposals to apply.
- `just validate-growth` exited 0 before and after the interrupted batch. Both runs checked 1,192 items with 311 MISSING_CACHE, 820 MISSING_REFERENCE and 61 NO_EVIDENCE. The two TSVs compared byte-for-byte equal with `cmp`.
- No growth claim follows from the empty searches. In particular, CultureMech:014856 is a stock entry for MediaDive solution 6155. No strain was identified growing on a complete medium by that search.

## Accepted pairs

| Normalized record | Medium | DSM strain numbers | Pairs |
| --- | --- | --- | ---: |
| [CultureMech:002162](data/normalized_yaml/archaea/halobacterium_medium.yaml) | [DSMZ 97](https://mediadive.dsmz.de/strains/medium/97) | 3752, 3756, 1308, 3757, 1137, 13077, 3751 | 7 |
| [CultureMech:001474](data/normalized_yaml/archaea/halobacteria_medium.yaml) | [DSMZ 372](https://mediadive.dsmz.de/strains/medium/372) | 12282, 4426, 6131, 3752, 11927, 3756, 15987, 3754, 1308, 1411, 3757, 1137, 13077, 3751 | 14 |
| [CultureMech:015367](data/normalized_yaml/specialized/marine_thermococcus_medium.yaml) | [DSMZ 760](https://mediadive.dsmz.de/strains/medium/760) | 11906, 10322, 27149, 10152, 16538, 15229, 10395 | 7 |
| [CultureMech:015342](data/normalized_yaml/specialized/spiribacter_medium_830_12_marine_salts.yaml) | [DSMZ 1537](https://mediadive.dsmz.de/strains/medium/1537) | 28542 | 1 |
| [CultureMech:010463](data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml) | [DSMZ 186](https://mediadive.dsmz.de/medium/186) | 4394, 70799, 70449, 4266 | 4 |
| [CultureMech:000647](data/normalized_yaml/bacterial/mrs_medium.yaml) | [DSMZ 11](https://mediadive.dsmz.de/medium/11) | 20174, 20205, 2601 | 3 |

I verified the medium number in each strain’s own DSMZ catalogue entry. For 32 pairs I also checked that the BacDive table showed an explicit positive growth result in the exact medium row. The excerpt names the medium and number. The adjacent Growth cell encodes Yes in the icon’s title and alt text. The explanation gives the row’s source number. For the 4 yeast pairs, the evidence is DSMZ’s stated cultivation conditions. These resources share DSMZ provenance and do not represent independent experiments. No growth rates or negative results were inferred.

I checked the local formulations against the numbered MediaDive records. I corrected the prefixed medium reference titles for 11, 97 and 372 after the original files failed title validation. The changes preserve all original ingredients, evidence and history. I used the validated recipe writer with a round-trip comparison for the URL-backed entries. The PubMed apply script attaches evidence to metrics and cannot represent these qualitative observations.

### Strain and variant decisions

- [DSM 15987](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15987) is limited to a liquid, static variant of 372. [DSM 11927](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11927) is limited to a static variant. Each target links to its variant. Neither adds a positive assertion on the unrestricted parent.
- The entries preserve poor growth on agar for DSM 3752 and the supplier qualifications for DSM 3754, DSM 1411 and DSM 11927.
- DSM 1308 is pinned by its full name and collection number. The NCBI Datasets query for taxon 2250 returned 4 assembly records, all for DSM 1307. None was transferred. Species-level taxonomy terms remain species-level where strain terms were unavailable.
- The seven *Thermococcus* observations on 760 are restricted to five pH variants. DSMZ 514 is a component of 760. I counted no additional growth on 514. For [DSM 27149](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27149), the catalogues quote the organism name and the taxon label follows NCBI.
- [DSM 11906](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11906) has no assigned assembly because the taxon query for 71280 returned an empty object. For [DSM 10152](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10152), [GCA_900012635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900012635.1/) identifies isolate 1. I could not establish that this was GC 74. Both pairs qualify by strain.
- The [DSM 28542 catalogue](https://www.dsmz.de/collection/catalogue/details/culture/DSM-28542) ties *Spiribacter curvatus* to UAH-SP71. For *Lactiplantibacillus plantarum* subsp. *plantarum*, I checked each DSM number separately. The assembly for [DSM 20205](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20205) names ATCC 8014. The other two assemblies name their DSM strains directly.
- For medium 186, the verified assembly aliases are NRRL Y-8279 for [DSM 4394](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4394), NRRL Y-1140 for [DSM 70799](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70799) and CBS 1171 for [DSM 70449](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449). [DSM 4266](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) is limited to its documented pH variant. I did not transfer the parental S288C genome to this descendant.

## REVIEW and rejections

The 7 PubMed proposals contain 0 REVIEW candidates. Four DSMZ leads and four UTEX leads remain in REVIEW.

- DSMZ 97 with DSM 1411, DSM 11927 or DSM 3754 remains in REVIEW. MediaDive lists these strains, but their current DSMZ catalogue entries list only 372. BacDive also omits 97 for DSM 1411. An omitted listing does not establish failure to grow.
- DSM 1308 on DSMZ 146 remains in REVIEW. The catalogue supports the numbered medium. The local [record](data/normalized_yaml/archaea/halococcus_medium.yaml) carries component stock amounts as if they were final, whereas the [source](https://mediadive.dsmz.de/rest/medium/146) separates three stocks. I left this discrepancy for formulation review.
- UTEX returned HTTP 429 on the strain and medium pages. I stopped retrieval. The indexed leads for *Chlamydomonas reinhardtii* were [LB 2607](https://utex.org/products/utex-lb-2607) and [LB 2608](https://utex.org/products/utex-lb-2608) on [Modified Bold 3N](data/normalized_yaml/algae/Modified_Bolds_3N_Medium.yaml), plus [2247](https://utex.org/products/utex-2247) and [B 2246](https://utex.org/products/utex-b-2246) on [P49](data/normalized_yaml/algae/P49_Medium.yaml). No verified source cache was obtained for these claims. The P49 leads also describe agar slants, requiring a variant of the liquid parent if confirmed.

### Other rejected leads

- The [1399 listing](https://mediadive.dsmz.de/strains/medium/1399) gave DSM 22371, 22370 and 22372 only at genus level. No matching genome was established in this pass. The [1422 listing](https://mediadive.dsmz.de/strains/medium/1422) had zero strain rows. Its search suggestions are not observations.

## Validation and limitations

Each command below passed schema, term and reference validation.

| Command | Reference checks |
| --- | ---: |
| `just validate data/normalized_yaml/archaea/halobacterium_medium.yaml` | 18 |
| `just validate data/normalized_yaml/archaea/halobacteria_medium.yaml` | 29 |
| `just validate data/normalized_yaml/specialized/marine_thermococcus_medium.yaml` | 14 |
| `just validate data/normalized_yaml/specialized/spiribacter_medium_830_12_marine_salts.yaml` | 1 |
| `just validate data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml` | 5 |
| `just validate data/normalized_yaml/bacterial/mrs_medium.yaml` | 13 |

`just validate-growth` exited 0 at each checkpoint.

| Checkpoint | Evidence items | MISSING_CACHE | MISSING_REFERENCE | NO_EVIDENCE |
| --- | ---: | ---: | ---: | ---: |
| Baseline and stopped proposal batch | 1,192 | 311 | 820 | 61 |
| Archaeal records | 1,219 | 311 | 847 | 61 |
| Specialized and yeast records | 1,239 | 311 | 867 | 61 |
| Including the bacterial record | 1,242 | 311 | 870 | 61 |

**The 50 new MISSING_REFERENCE rows are all catalogue URLs.** The [growth validator](scripts/validate_evidence_references.py) recognizes PMID and DOI syntax only. Its exit status cannot certify these URL snippets. I left the validator and baseline intact.

- `.venv/bin/python .temp/audit_all.py` independently compared the edited records with the base revision and inventory. It verified the source medium numbers, DSM designations, NCBI labels, assembly aliases, evidence and variant links. All 50 excerpts matched literally in the content of 41 identifier-specific cache files. The longest combined quotation was 18 words per URL. The TSV comparison preserved all 1,192 baseline rows and matched the new rows one-for-one by path, excerpt and URL. The verification script and caches are private worktree artifacts.
- `uv run python -m pytest -o addopts='' tests/test_kgx_variant_growth_scope.py -q` passed all 6 tests. The independent audit also called the export function on every added target. It produced 26 parent edges and suppressed all 10 variant-scoped edges.
- `just validate-strict --workers 3 --quiet --out .temp/verify/strict-final.tsv` checked 15,915 files with zero schema errors. `just assign-ids-check` and `just check-id-catalog` passed. `just validate-products` initially reported a missing SSSOM product. After `just generate-sssom`, it passed with 91 non-blocking warnings. Generated products are excluded from this branch.
- `just verify-merges` failed on the unchanged derived layer with 1,246 name conflicts and 3,286 fingerprint issues. Both runs of `just audit-merge-freshness --list` detected 15,062 differences. Of these, 2,049 changed, 4,276 appeared only in tracked output and 8,737 appeared only in regenerated output. I left tracked merge files untouched.
- `git diff --check 3d84470ad9` passed. Shared-library lookups did not yield a verified copy. I retained public source captures in the worktree without publishing a separate library copy.

## Open decisions

The shared PubMed search remains stopped pending clarification about valid zero-hit replies. Offset 9607 was interrupted. The first complete bacterial medium is at offset 10076. The remaining offsets have not been searched through that endpoint. UTEX also remains stopped after rate limiting. No results are inferred for unsearched records.
