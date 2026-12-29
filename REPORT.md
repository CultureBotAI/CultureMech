# Slice C growth evidence

Work is in progress on `research/growth-examples-c-20261228`, based on `3d84470ad9`. The collection review added **21 strain–medium pairs across 2 archaeal records**. These cover 14 distinct DSM strains. NCBI Datasets confirmed 13 distinct assemblies for 19 pairs. Two pairs apply only to named variants. The initial PubMed pass yielded 0 candidates.

## Coverage

I used the proposal script’s sorted paths and zero-based offsets, then classified the actual normalized YAML with `scripts.record_kinds.is_solution_record`. These are inventory counts, not claims of literature coverage.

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

- Ran `just propose-growth --category bacterial --offset 9600 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` once with a local response monitor. Stopped on repeated empty result lists after 30 parsed ESearch replies with zero hits. These were valid zero-count results. No HTTP 429 was observed. Seven empty proposals were written for offsets 9600–9606. Offset 9607 was interrupted (exit 130). The batch is incomplete and the shared endpoint remains stopped.
- `just apply-growth --proposal-dir workspace/reports/growth_evidence_proposals/bacterial` previewed 7 proposals and 0 changes. There were no PMIDs to fetch or approved proposals to apply.
- `just validate-growth` exited 0 before and after the interrupted batch. Both runs checked 1,192 items with 311 MISSING_CACHE, 820 MISSING_REFERENCE and 61 NO_EVIDENCE. The two TSVs compared byte-for-byte equal with `cmp`.
- No growth claim follows from the empty searches. In particular, CultureMech:014856 is a stock entry for MediaDive solution 6155. No strain was identified growing on a complete medium by that search.

## Archaeal collection evidence

| Normalized record | Medium | DSM strain numbers | Pairs |
| --- | --- | --- | ---: |
| [CultureMech:002162](data/normalized_yaml/archaea/halobacterium_medium.yaml) | [DSMZ 97](https://mediadive.dsmz.de/strains/medium/97) | 3752, 3756, 1308, 3757, 1137, 13077, 3751 | 7 |
| [CultureMech:001474](data/normalized_yaml/archaea/halobacteria_medium.yaml) | [DSMZ 372](https://mediadive.dsmz.de/strains/medium/372) | 12282, 4426, 6131, 3752, 11927, 3756, 15987, 3754, 1308, 1411, 3757, 1137, 13077, 3751 | 14 |

Every accepted pair has a positive BacDive growth cell in the exact medium row, a matching MediaDive strain entry and a current DSMZ catalogue listing for that strain and medium. These resources share DSMZ provenance. They do not represent three independent experiments. The BacDive excerpt is the literal medium name and number. The adjacent Growth cell encodes Yes in the icon’s title and alt text. The explanation gives the row’s source number. No quantitative growth metric was inferred.

I checked the two local ingredient lists and concentrations against MediaDive’s main solution rows. I corrected the two prefixed medium reference titles to match the source names, retaining the references, evidence and prior history. Both original files failed title validation before those corrections. I used the validated recipe writer and a round-trip comparison for these URL-backed claims. The PubMed apply script only attaches evidence to metrics and cannot represent these qualitative catalogue entries.

- [DSM 15987](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15987) is limited to a liquid, static variant of 372. [DSM 11927](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11927) is limited to a static variant. Each target links to its variant. Neither adds a positive assertion on the unrestricted parent.
- The entries preserve poor growth on agar for DSM 3752 and the supplier qualifications for DSM 3754, DSM 1411 and DSM 11927.
- DSM 1308 is pinned by its full name and collection number. The NCBI Datasets query for taxon 2250 returned 4 assembly records, all for DSM 1307. None was transferred. All other assembly links were checked against the exact strain or an explicit alias on the same BacDive record. Species-level taxonomy terms remain species-level where strain terms were unavailable.

### REVIEW and rejections

The 7 PubMed proposals contain 0 REVIEW candidates. The following are separate collection leads, excluded from the counts.

- DSMZ 97 with DSM 1411, DSM 11927 or DSM 3754 remains in REVIEW. MediaDive lists these strains, but their current DSMZ catalogue entries list only 372. BacDive also omits 97 for DSM 1411. An omitted listing does not establish failure to grow.
- DSM 1308 on DSMZ 146 remains in REVIEW. The catalogue supports the numbered medium. The local [record](data/normalized_yaml/archaea/halococcus_medium.yaml) carries component stock amounts as if they were final, whereas the [source](https://mediadive.dsmz.de/rest/medium/146) separates three stocks. I left this discrepancy for formulation review.
- The [1399 listing](https://mediadive.dsmz.de/strains/medium/1399) gave DSM 22371, 22370 and 22372 only at genus level. No matching genome was established in this pass. The [1422 listing](https://mediadive.dsmz.de/strains/medium/1422) had zero strain rows. Its search suggestions are not observations.

### Validation and limitations

- `just validate data/normalized_yaml/archaea/halobacterium_medium.yaml` and `just validate data/normalized_yaml/archaea/halobacteria_medium.yaml` passed schema, term and reference validation with 18 and 29 reference checks respectively.
- `just validate-growth` exited 0 with 1,219 evidence items, 311 MISSING_CACHE, 847 MISSING_REFERENCE and 61 NO_EVIDENCE. The 27 new MISSING_REFERENCE rows are all catalogue URLs. This gate recognizes only PMID and DOI syntax. The validator and its baseline were left intact.
- `.venv/bin/python .temp/audit_pairs.py` independently checked both edited files against the initial revision, the growth table rows, NCBI labels, strain identities, assembly metadata and variant links. All 27 excerpts matched literally in the 19 worktree reference caches. The longest combined quotation per source was 15 words. The TSV comparison preserved every baseline row and matched all 27 additions to the new URL evidence. The private verification script and caches stay in the worktree.
- `git diff --check` passed. Wider corpus and merge checks are running.
- Shared-library lookups did not yield a verified copy. I used the original public catalogues and retained the evidence inside this worktree. No external library publication is claimed.

PubMed remains stopped pending clarification about valid zero-hit replies. The rest of the assigned offsets have not been searched through that endpoint. Inventory coverage does not imply completion of the slice.
