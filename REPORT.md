# Bacterial growth evidence, slice A

**23 distinct strain–medium pairs on nine normalized records.** The DSMZ catalogue supports 15 pairs and the NITE Biological Resource Center (NBRC) supports eight. All 22 distinct strains have a verified NCBITaxon label. Seventeen strains, representing 18 pairs, have assembly links. The 23 assembly assignments refer to 22 distinct accessions. These are collection conditions. I did not infer quantitative growth or yield.

**PubMed remains stopped at the first batch.** The catalogue work is confined to offsets with completed proposal files. The full 4,800-record slice remains incomplete.

| Offset | Record | Collection medium | Pairs | Pairs with assemblies | Reference checks passed |
| ---: | --- | --- | ---: | ---: | ---: |
| 3 | [CultureMech:008637](data/normalized_yaml/bacterial/10_marine_r2a_medium.yaml) | NBRC 1347 | 2 | 1 | 2 |
| 5 | [CultureMech:001720](data/normalized_yaml/bacterial/10_mh_medium.yaml) | DSMZ 593 | 9 | 8 | 19 |
| 6 | [CultureMech:001890](data/normalized_yaml/bacterial/10_mixotrophic_nitrobacter_medium.yaml) | DSMZ 756b | 1 | 1 | 1 |
| 10 | [CultureMech:001708](data/normalized_yaml/bacterial/15_mh_medium.yaml) | DSMZ 582 | 2 | 2 | 11 |
| 14 | [CultureMech:002131](data/normalized_yaml/bacterial/1_100_nutrient_agar_no_2.yaml) | DSMZ 953 | 1 | 1 | 6 |
| 17 | [CultureMech:008340](data/normalized_yaml/bacterial/1_10_marine_broth_agar.yaml) | NBRC 990 | 5 | 2 | 5 |
| 18 | [CultureMech:008604](data/normalized_yaml/bacterial/1_10_mb_agar.yaml) | NBRC 1306 | 1 | 1 | 1 |
| 19 | [CultureMech:002130](data/normalized_yaml/bacterial/1_10_nutrient_agar_no_2.yaml) | DSMZ 952 | 1 | 1 | 6 |
| 21 | [CultureMech:000859](data/normalized_yaml/bacterial/1_10_pygv_medium_modified.yaml) | DSMZ 1398 | 1 | 1 | 1 |

Each organism entry cites the individual collection page. Assembly links use the deposit number or a documented strain alias. For example, [DSM 15157](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15157) is SM19 in [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000397065.2/).

- [DSM 5928](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5928) retains the collection name *Halomonas salina*. NCBI uses *Halomonas halophila* for [the same deposit](https://www.ncbi.nlm.nih.gov/biosample/SAMN34164688/).
- [DSM 6767](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6767) has a sequence attribution warning. Its medium is explicit, but I found no reliable assembly match in the NCBI Datasets results. I excluded the disputed sequence and did not substitute the type strain's genome.
- [DSM 10229](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10229) lists 756b in the collection summary. The main cultivation field highlights 756a. The evidence records that distinction.
- [DSM 12412](https://www.dsmz.de/collection/catalogue/details/culture/DSM-12412) lists both 952 and 953 as alternatives. Those are two pairs for one deposit. DSM 6768 and [DSM 21034](https://www.dsmz.de/collection/catalogue/details/culture/DSM-21034) each have two assemblies. Each deposit counts once on its respective medium.
- For NBRC entries I checked the cultivation medium field (培養培地) against the English catalogue's Growth Condition table. The strain records identify the medium but leave the use of optional agar unspecified. The three source recipes are [1347](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1347), [990](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=990) and [1306](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1306).
- [NBRC 103931](https://www.nite.go.jp/nbrc/dbrp/dataview?dataId=STNB0000000103931) and [NBRC 103932](https://www.nite.go.jp/nbrc/dbrp/dataview?dataId=STNB0000000103932) both identify *Luteolibacter algae*. The [assembly for KCTC 22040](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_042683045.1/) belongs only to 103931. I left NBRC 103932, 103623, 103624 and 114995 without assemblies because I could not verify exact matches.
- NBRC 103623 and 103624 list 990 as both a cultivation option and a rehydration fluid. Only the cultivation listing supports the two examples.

## PubMed stop and coverage

The assigned range is 0–4,799 in the proposal script's sorted bacterial paths at `3d84470ad9`. **No 100-record batch is complete.** I stopped the offset 0 run during offset 23 after 187 consecutive searches returned valid, nonempty JSON bodies with empty ID lists. No HTTP 429 was logged. The first 23 proposal files cover offsets 0–22. They contain zero candidates, including zero marked REVIEW. The remaining 4,777 paths have no completed proposal from this run.

The zero results need rechecking. In particular, the offset 22 query for “1/10 R2A AGAR” and growth returned no IDs even though [PMID 14711672](https://pubmed.ncbi.nlm.nih.gov/14711672/) includes both terms. This is a warning about search coverage. It does not identify the cause. Restart at offset 0 once the shared endpoint is cleared. No second batch was launched.

## Two catalogue leads left in REVIEW

The [J1273](https://mediadive.dsmz.de/strains/medium/J1273) and [J1088](https://mediadive.dsmz.de/strains/medium/J1088) MediaDive tables each have a blank growth field. The indexed JCM entries provide stronger leads, but attempts to cache the primary catalogue pages failed. The assembly matches establish identity only. Neither lead is included in the example count or the PubMed proposals.

- **Offset 0** — [*Uab amorphum* SRT547, JCM 39082](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=39082) is listed in co-culture with *Alteromonas macleodii* on JCM 1273. NCBI lists SRT547 as *Candidatus Uabimicrobium amorphum* ([GCF_009002475.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_009002475.1/), NCBITaxon:2596890). The partner lacks a strain identifier. The [normalized record](data/normalized_yaml/bacterial/0_01_lb_seawater_medium.yaml) specifies Miller LB while [MediaDive](https://mediadive.dsmz.de/medium/J1273) specifies Lennox. Resolve that difference and retain the co-culture restriction before admission.
- **Offset 1** — [*Methyloversatilis discipulorum* FAM1, JCM 30542](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=30542) lists JCM 1088. NCBI links FAM1 to [GCF_000527135.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000527135.1/) (NCBITaxon:1119528). JCM 663 appears only as rehydration fluid. A cached primary excerpt for 1088 is still needed.

## Rejected near misses

- At offset 7, [the yogurt study](https://doi.org/10.12938/bmfh.33.31) identifies *L. delbrueckii* subsp. *bulgaricus* 2038 on the formate-supplemented milk in TOGO M2916. Figure 2B reports dissolved oxygen, peroxide and pH for that monoculture. The viable counts in Figure 1A concern the mixed starter in a different formulation. I did not transfer those counts or infer growth from chemical changes.
- [PMID 14711672](https://pubmed.ncbi.nlm.nih.gov/14711672/) reports colony formation for a subset of isolates in aggregate. Its abstract does not identify which collection strains grew or establish the exact JCM 804 formulation.
- [DSM 10236](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10236) appears in the [756b table](https://mediadive.dsmz.de/strains/medium/756b), but the individual catalogue page gives 756a and does not confirm 756b.
- [DSM 25613–25615](https://mediadive.dsmz.de/strains/medium/1388) and [DSM 6004–6007](https://mediadive.dsmz.de/strains/medium/593) have genus-only identifications on the individual catalogue pages. I could not verify matching genomes.
- The [medium 1339](https://mediadive.dsmz.de/strains/medium/1339) and [medium 1650](https://mediadive.dsmz.de/strains/medium/1650) tables have no strain rows. The designation J5B in the name of medium 1650 cannot establish a growth claim.

## Commands and verification

- `just propose-growth --category bacterial --offset 0 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` stopped with exit 130 as described above. There were no candidate PMIDs for `just fetch-pubmed`. PubMed remained stopped during the catalogue checks.
- I ran `just apply-growth --proposal-dir .temp/vetted`, `just apply-growth --proposal-dir .temp/round2/vetted` and `just apply-growth --proposal-dir .temp/round3/vetted` against private copies, each as a preview, then with `--apply`, then as another preview. The repeat previews proposed zero additions. I used a separate draft for each NBRC deposit because the writer groups entries by taxon and would combine different strains of the same species. The writer omitted strain and evidence fields for these qualitative entries. I used ruamel.yaml to insert the validated additions, strain numbers, literal excerpts, source links and appended history. No formulation or variant changed.
- Each command below passed schema, term and reference validation, with 52 reference checks in total. I populated the NCBITaxon label cache through OLS to conserve disk space. The untouched records for 593, 582, 952 and 953 reproduced citation-title mismatches. I matched those four titles to the names in the hash-verified MediaDive responses, retaining the identifiers and source notes.

```sh
just validate data/normalized_yaml/bacterial/10_marine_r2a_medium.yaml
just validate data/normalized_yaml/bacterial/10_mh_medium.yaml
just validate data/normalized_yaml/bacterial/10_mixotrophic_nitrobacter_medium.yaml
just validate data/normalized_yaml/bacterial/15_mh_medium.yaml
just validate data/normalized_yaml/bacterial/1_100_nutrient_agar_no_2.yaml
just validate data/normalized_yaml/bacterial/1_10_marine_broth_agar.yaml
just validate data/normalized_yaml/bacterial/1_10_mb_agar.yaml
just validate data/normalized_yaml/bacterial/1_10_nutrient_agar_no_2.yaml
just validate data/normalized_yaml/bacterial/1_10_pygv_medium_modified.yaml
```

`just validate-growth` exited 0 before and after curation. Its parser recognizes only PMIDs and DOIs. Comparing the full verdict tables showed that all 23 additional MISSING_REFERENCE rows correspond to the 15 DSMZ and eight NBRC catalogue citations. No baseline row disappeared. I verified each excerpt verbatim in both the original catalogue HTML and the reference validator cache for the cited URL. The longest excerpt is six words (38 characters).

| Growth gate | Untouched | After curation |
| --- | ---: | ---: |
| Checked | 1,192 | 1,215 |
| MISSING_CACHE | 311 | 311 |
| MISSING_REFERENCE | 820 | 843 |
| NO_EVIDENCE | 61 | 61 |
| SNIPPET_NOT_IN_ABSTRACT | 0 | 0 |

`just validate-strict` and `just assign-ids-check` passed across 15,915 records. `git diff --check` passed.

## Product and merge checks

- `just validate-products` initially reported the missing SSSOM file. After `just generate-sssom`, `just validate-products` passed with 91 non-blocking warnings. The generated product remains ignored.
- `just verify-merges` exited 1 with 1,246 name conflicts and 3,286 fingerprint issues in the tracked merge layer. The paths and contents of the merged YAML files are unchanged from `3d84470ad9`. All nine edited inputs retain their ingredient fingerprints. Each source name occurs in the tracked merge membership lists.
- `just audit-merge-freshness` exited 1. A fresh derivation produced 10,786 records against 6,325 tracked. The 15,062 differences comprise 2,049 changed records, 4,276 only in the tracked set and 8,737 only in the fresh set. This is a corpus-wide comparison. No merged files were edited.

## Source retention

Shared library lookups did not return verified copies. Some lookups timed out. I verified the NBRC assembly matches through both taxon and accession queries to NCBI Datasets. I retained public source captures, checksums, proposal files, the monitor log and draft inputs in the private worktree. The worktree-only instruction precluded writing to the external library. No captures or generated reports are part of the branch.
