# Slice C growth evidence

The collection review added **43 supported strain–medium pairs across 7 normalized records** on `research/growth-examples-c-20261228`, based on `3d84470ad9`. The pairs cover **36 distinct strains** from DSMZ (29) and CCAP (7). NCBI Datasets confirmed 25 distinct assemblies for 31 pairs. All 43 have scientific names and collection numbers. Ten observations apply only to one of 8 named variants. The other 33 support the parent medium.

The PubMed batch stopped on repeated zero-hit searches. UTEX returned HTTP 429. The 11 collection leads in REVIEW below are excluded from the count. This is a partial search of slice C.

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

| Normalized record | Medium | Category and offset | Pairs |
| --- | --- | --- | ---: |
| [CultureMech:002162](data/normalized_yaml/archaea/halobacterium_medium.yaml) | [DSMZ 97](https://mediadive.dsmz.de/strains/medium/97) | archaea 425 | 7 |
| [CultureMech:001474](data/normalized_yaml/archaea/halobacteria_medium.yaml) | [DSMZ 372](https://mediadive.dsmz.de/strains/medium/372) | archaea 419 | 14 |
| [CultureMech:015367](data/normalized_yaml/specialized/marine_thermococcus_medium.yaml) | [DSMZ 760](https://mediadive.dsmz.de/strains/medium/760) | specialized 152 | 7 |
| [CultureMech:015342](data/normalized_yaml/specialized/spiribacter_medium_830_12_marine_salts.yaml) | [DSMZ 1537](https://mediadive.dsmz.de/strains/medium/1537) | specialized 368 | 1 |
| [CultureMech:010463](data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml) | [DSMZ 186](https://mediadive.dsmz.de/medium/186) | fungal 95 | 4 |
| [CultureMech:000647](data/normalized_yaml/bacterial/mrs_medium.yaml) | [DSMZ 11](https://mediadive.dsmz.de/medium/11) | bacterial 12347 | 3 |
| [CultureMech:000117](data/normalized_yaml/algae/ppy.yaml) | [CCAP PPY](https://www.ccap.ac.uk/wp-content/uploads/MR_PPY.pdf) | algae 207 | 7 |

For the 36 DSM pairs I verified the medium number in each strain’s own DSMZ catalogue entry. For 32 pairs I also checked that the BacDive table showed an explicit positive growth result in the exact medium row. The excerpt names the medium and number. The adjacent Growth cell encodes Yes in the icon’s title and alt text. The explanation gives the row’s source number. For the 4 yeast pairs, the evidence is DSMZ’s stated cultivation conditions. These resources share DSMZ provenance and do not represent independent experiments. No growth rates or negative results were inferred.

The 7 CCAP entries identify axenic strains maintained by serial subculture. I checked each page’s collection number and scientific name, then verified the maintenance statement and PPY link in the same conditions entry. Both ingredient amounts match the linked CCAP recipe. PPY is filed in the algae directory at offset 207. The targets are freshwater ciliates.

I checked the six DSMZ formulations against the numbered MediaDive records. I corrected the prefixed medium reference titles for 11, 97 and 372 after the original files failed title validation. The changes preserve all original ingredients, evidence and history. I used the validated recipe writer with a round-trip comparison for the URL-backed entries. The PubMed apply script attaches evidence to metrics and cannot represent these qualitative observations.

<details>
<summary>View all 36 strains, their supporting catalogue entries and the 43 medium matches</summary>

Each collection number links to the source for that strain. Where the assembly is unresolved, the scientific name and collection number identify the strain.

| Scientific name | Collection entry | Supported medium or variant | Verified assembly |
| --- | --- | --- | --- |
| *Haloarcula argentinensis* | [DSM 12282](https://bacdive.dsmz.de/strain/5906) | DSMZ 372 | [GCA_000336895.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336895.1/) |
| *Haloarcula hispanica* | [DSM 4426](https://bacdive.dsmz.de/strain/5900) | DSMZ 372 | [GCA_000223905.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000223905.1/) |
| *Haloarcula japonica* | [DSM 6131](https://bacdive.dsmz.de/strain/5905) | DSMZ 372 | [GCA_000336635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336635.1/) |
| *Haloarcula marismortui* | [DSM 3752](https://bacdive.dsmz.de/strain/5904) | DSMZ 97, DSMZ 372 | [GCA_000011085.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000011085.1/) |
| *Haloarcula quadrata* | [DSM 11927](https://bacdive.dsmz.de/strain/5907) | DSMZ 372, static | [GCA_003634715.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_003634715.1/) |
| *Haloarcula vallismortis* | [DSM 3756](https://bacdive.dsmz.de/strain/5903) | DSMZ 97, DSMZ 372 | [GCA_000337775.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337775.1/) |
| *Halobacterium noricense* | [DSM 15987](https://bacdive.dsmz.de/strain/5915) | DSMZ 372, liquid and static | [GCA_021233435.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_021233435.1/) |
| *Halobacterium salinarum* | [DSM 3754](https://bacdive.dsmz.de/strain/5912) | DSMZ 372 | [GCA_008124605.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_008124605.1/) |
| *Halococcus morrhuae* | [DSM 1308](https://bacdive.dsmz.de/strain/5917) | DSMZ 97, DSMZ 372 | Unresolved |
| *Haloferax mediterranei* | [DSM 1411](https://bacdive.dsmz.de/strain/5932) | DSMZ 372 | [GCA_005406325.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_005406325.1/) |
| *Haloferax volcanii* | [DSM 3757](https://bacdive.dsmz.de/strain/5933) | DSMZ 97, DSMZ 372 | [GCA_000025685.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000025685.1/) |
| *Halorubrum saccharovorum* | [DSM 1137](https://bacdive.dsmz.de/strain/5938) | DSMZ 97, DSMZ 372 | [GCA_000337915.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337915.1/) |
| *Kluyveromyces lactis* | [DSM 4394](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4394) | DSMZ 186 | [GCA_030564225.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_030564225.1/) |
| *Kluyveromyces lactis var. lactis* | [DSM 70799](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70799) | DSMZ 186 | [GCA_000002515.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000002515.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | [DSM 20174](https://bacdive.dsmz.de/strain/6629) | DSMZ 11 | [GCA_014131735.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014131735.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | [DSM 20205](https://bacdive.dsmz.de/strain/6499) | DSMZ 11 | [GCA_002749655.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002749655.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | [DSM 2601](https://bacdive.dsmz.de/strain/6493) | DSMZ 11 | [GCA_001888655.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001888655.1/) |
| *Natrialba aegyptia* | [DSM 13077](https://bacdive.dsmz.de/strain/5963) | DSMZ 97, DSMZ 372 | [GCA_000337535.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337535.1/) |
| *Natrinema pallidum* | [DSM 3751](https://bacdive.dsmz.de/strain/5889) | DSMZ 97, DSMZ 372 | [GCA_000337615.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337615.1/) |
| *Saccharomyces cerevisiae* | [DSM 4266](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) | DSMZ 186 at pH 5 | Unresolved |
| *Saccharomyces cerevisiae* | [DSM 70449](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449) | DSMZ 186 | [GCA_900178425.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900178425.1/) |
| *Spiribacter curvatus* | [DSM 28542](https://bacdive.dsmz.de/strain/131405) | DSMZ 1537 | [GCA_000485905.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000485905.1/) |
| *Tetrahymena pyriformis* | [CCAP 1630/1W](https://www.ccap.ac.uk/catalogue/strain-1630-1w) | CCAP PPY | Unresolved |
| *Tetrahymena thermophila* | [CCAP 1630/1M](https://www.ccap.ac.uk/catalogue/strain-1630-1M) | CCAP PPY | Unresolved |
| *Tetrahymena thermophila* | [CCAP 1630/1P](https://www.ccap.ac.uk/catalogue/strain-1630-1p) | CCAP PPY | Unresolved |
| *Tetrahymena thermophila* | [CCAP 1630/1Q](https://www.ccap.ac.uk/catalogue/strain-1630-1Q) | CCAP PPY | Unresolved |
| *Tetrahymena thermophila* | [CCAP 1630/1U](https://www.ccap.ac.uk/catalogue/strain-1630-1u) | CCAP PPY | Unresolved |
| *Tetrahymena thermophila* | [CCAP 1630/4A](https://www.ccap.ac.uk/catalogue/strain-1630-4a) | CCAP PPY | Unresolved |
| *Tetrahymena vorax* | [CCAP 1630/3C](https://www.ccap.ac.uk/catalogue/strain-1630-3C) | CCAP PPY | Unresolved |
| *Thermococcus acidaminovorans* | [DSM 11906](https://bacdive.dsmz.de/strain/16870) | DSMZ 760 at pH 7.5 | Unresolved |
| *Thermococcus alcaliphilus* | [DSM 10322](https://bacdive.dsmz.de/strain/16867) | DSMZ 760 at pH 7.0–7.5 | [GCA_024054535.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_024054535.1/) |
| *Thermococcus bergensis* | [DSM 27149](https://bacdive.dsmz.de/strain/169463) | DSMZ 760 at pH 7.0 | [GCA_020386975.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_020386975.1/) |
| *Thermococcus chitonophagus* | [DSM 10152](https://bacdive.dsmz.de/strain/16866) | DSMZ 760 at pH 6.5–6.7 | Unresolved |
| *Thermococcus coalescens* | [DSM 16538](https://bacdive.dsmz.de/strain/16886) | DSMZ 760 at pH 6.5 | [GCA_055392585.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_055392585.1/) |
| *Thermococcus gammatolerans* | [DSM 15229](https://bacdive.dsmz.de/strain/16885) | DSMZ 760 at pH 6.5 | [GCA_000022365.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000022365.1/) |
| *Thermococcus gorgonarius* | [DSM 10395](https://bacdive.dsmz.de/strain/16872) | DSMZ 760 at pH 6.5 | [GCA_002214385.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002214385.1/) |

</details>

### Strain and variant decisions

- [DSM 15987](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15987) is limited to a liquid, static variant of 372. [DSM 11927](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11927) is limited to a static variant. Each target links to its variant. Neither adds a positive assertion on the unrestricted parent.
- The entries preserve poor growth on agar for DSM 3752 and the supplier qualifications for DSM 3754, DSM 1411 and DSM 11927.
- DSM 1308 is pinned by its full name and collection number. The NCBI Datasets query for taxon 2250 returned 4 assembly records, all for DSM 1307. None was transferred. Species-level taxonomy terms remain species-level where strain terms were unavailable.
- The seven *Thermococcus* observations on 760 are restricted to five pH variants. Following the [culture type rule](scripts/curate_organism_culture_type.py), I removed the parent culture type I had set in this pass. All seven targets remain scoped to their variants. DSMZ 514 is a component of 760. I counted no additional growth on 514. For [DSM 27149](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27149), the catalogues quote the organism name and the taxon label follows NCBI.
- [DSM 11906](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11906) has no assigned assembly because the taxon query for 71280 returned an empty object. For [DSM 10152](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10152), [GCA_900012635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900012635.1/) identifies isolate 1. I could not establish that this was GC 74. Both pairs qualify by strain.
- The [DSM 28542 catalogue](https://www.dsmz.de/collection/catalogue/details/culture/DSM-28542) ties *Spiribacter curvatus* to UAH-SP71. For *Lactiplantibacillus plantarum* subsp. *plantarum*, I checked each DSM number separately. The assembly for [DSM 20205](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20205) names ATCC 8014. The other two assemblies name their DSM strains directly.
- For medium 186, the verified assembly aliases are NRRL Y-8279 for [DSM 4394](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4394), NRRL Y-1140 for [DSM 70799](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70799) and CBS 1171 for [DSM 70449](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449). [DSM 4266](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) is limited to its documented pH variant. I did not transfer the parental S288C genome to this descendant.
- For the PPY strains, NCBI Datasets returned only SB210 or SB210-E for *Tetrahymena thermophila* and no assembly reports for *T. pyriformis* or *T. vorax*. I could not verify an exact genome match for any of these strains.

## REVIEW and rejections

The 7 PubMed proposals contain 0 REVIEW candidates. Four DSMZ leads, four UTEX leads and three CCAP leads remain in REVIEW.

- DSMZ 97 with DSM 1411, DSM 11927 or DSM 3754 remains in REVIEW. MediaDive lists these strains, but their current DSMZ catalogue entries list only 372. BacDive also omits 97 for DSM 1411. An omitted listing does not establish failure to grow.
- DSM 1308 on DSMZ 146 remains in REVIEW. The catalogue supports the numbered medium. The local [record](data/normalized_yaml/archaea/halococcus_medium.yaml) carries component stock amounts as if they were final, whereas the [source](https://mediadive.dsmz.de/rest/medium/146) separates three stocks. I left this discrepancy for formulation review.
- UTEX returned HTTP 429 on the strain and medium pages. I stopped retrieval. The indexed leads for *Chlamydomonas reinhardtii* were [LB 2607](https://utex.org/products/utex-lb-2607) and [LB 2608](https://utex.org/products/utex-lb-2608) on [Modified Bold 3N](data/normalized_yaml/algae/Modified_Bolds_3N_Medium.yaml), plus [2247](https://utex.org/products/utex-2247) and [B 2246](https://utex.org/products/utex-b-2246) on [P49](data/normalized_yaml/algae/P49_Medium.yaml). No verified source cache was obtained for these claims. The P49 leads also describe agar slants, requiring a variant of the liquid parent if confirmed.
- CCAP [1630/1C](https://www.ccap.ac.uk/catalogue/strain-1630-1c), [1630/1S](https://www.ccap.ac.uk/catalogue/strain-1630-1s) and [1630/2](https://www.ccap.ac.uk/catalogue/strain-1630-2) list PPY but point to the legacy `/media/documents/PPY.pdf` path. The HTTPS check returned 404. I left these out because I could not confirm the linked version.

### Other rejected leads

- [CCAP 211/79](https://www.ccap.ac.uk/catalogue/strain-211-79) and [211/141](https://www.ccap.ac.uk/catalogue/strain-211-141) name 3N-BBM+V. The [local record](data/normalized_yaml/algae/3n_bbm_v.yaml) lists only the trace-element stock at its stock concentrations. The [CCAP recipe](https://www.ccap.ac.uk/wp-content/uploads/MR_3N_BBM_V.pdf) uses that stock as one of several components. I excluded this parent from curation.
- [CCAP 1224/5Y](https://www.ccap.ac.uk/catalogue/strain-1224-5y) lists EG. The [local formulation](data/normalized_yaml/algae/eg.yaml) omits the calcium chloride stock included in the [CCAP recipe](https://www.ccap.ac.uk/wp-content/uploads/MR_EG.pdf). I also excluded EG:JM entries from the EG review because those refer to a different medium.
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
| `just validate data/normalized_yaml/algae/ppy.yaml` | 7 |

`just validate-growth` exited 0 at each checkpoint.

| Checkpoint | Evidence items | MISSING_CACHE | MISSING_REFERENCE | NO_EVIDENCE |
| --- | ---: | ---: | ---: | ---: |
| Baseline and stopped proposal batch | 1,192 | 311 | 820 | 61 |
| Archaeal records | 1,219 | 311 | 847 | 61 |
| Specialized and yeast records | 1,239 | 311 | 867 | 61 |
| Including the bacterial record | 1,242 | 311 | 870 | 61 |
| Including CCAP PPY and after the 760 scope correction | 1,249 | 311 | 877 | 61 |

**The 57 new MISSING_REFERENCE rows are all catalogue URLs.** The [growth validator](scripts/validate_evidence_references.py) recognizes PMID and DOI syntax only. Its exit status cannot certify these URL snippets. I left the validator and baseline intact.

- `.venv/bin/python .temp/audit_all.py` independently compared the edited records with the base revision and inventory. It verified the source medium numbers, collection designations, NCBI labels, assembly aliases, evidence and variant links. All 57 excerpts matched literally in the content of 48 identifier-specific cache files. The longest combined quotation was 18 words per URL. The TSV comparison preserved all 1,192 baseline rows and matched the new rows one-for-one by path, excerpt and URL. The verification script and caches are private worktree artifacts.
- `uv run python -m pytest -o addopts='' tests/test_organism_culture_type.py tests/test_kgx_variant_growth_scope.py -q` passed all 25 tests. The independent audit also called the export function on every added target. It produced 33 parent edges and suppressed all 10 variant-scoped edges.
- `just validate-strict --workers 3 --quiet --out .temp/verify/strict-scoped.tsv` checked 15,915 files with zero schema errors. `just assign-ids-check` and `just check-id-catalog` passed. `just validate-products` initially reported a missing SSSOM product. After `just generate-sssom`, it passed with 91 non-blocking warnings, including on the run with PPY. The subsequent 760 scope correction left all identifiers and labels unchanged. Generated products are excluded from this branch.
- `just verify-merges` failed on the unchanged derived layer with 1,246 name conflicts and 3,286 fingerprint issues. Before the PPY addition, both runs of `just audit-merge-freshness --list` detected 15,062 differences. Of these, 2,049 changed, 4,276 appeared only in tracked output and 8,737 appeared only in regenerated output. I left tracked merge files untouched.
- `git diff --check 3d84470ad9` passed. Shared-library lookups did not yield a verified copy. I retained public source captures in the worktree without publishing a separate library copy.

## Open decisions

The shared PubMed search remains stopped pending clarification about valid zero-hit replies. Offset 9607 was interrupted. The first complete bacterial medium is at offset 10076. The remaining offsets have not been searched through that endpoint. UTEX also remains stopped after rate limiting. No results are inferred for unsearched records.
