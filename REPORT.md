# Bacterial growth evidence, slice A

**48 distinct strain–medium pairs on 17 normalized records.** DSMZ supports 26 pairs and the NITE Biological Resource Center (NBRC) supports 22. The 45 deposits have verified NCBITaxon labels. Of these, 35 deposits covering 37 pairs have assembly links. There are 48 assembly assignments to 45 distinct accessions. These entries describe collection listings. I did not infer quantitative growth or yield.

**PubMed stopped at offset 45 by owner direction.** Collection sources only from here on. The 4,800-record slice remains incomplete.

| Offset | Record | Collection medium | Pairs | Pairs with assemblies | Reference checks passed |
| ---: | --- | --- | ---: | ---: | ---: |
| 3 | [CultureMech:008637](data/normalized_yaml/bacterial/10_marine_r2a_medium.yaml) | NBRC 1347 | 2 | 1 | 2 |
| 5 | [CultureMech:001720](data/normalized_yaml/bacterial/10_mh_medium.yaml) | DSMZ 593 | 9 | 8 | 19 |
| 6 | [CultureMech:001890](data/normalized_yaml/bacterial/10_mixotrophic_nitrobacter_medium.yaml) | DSMZ 756b | 1 | 1 | 1 |
| 10 | [CultureMech:001708](data/normalized_yaml/bacterial/15_mh_medium.yaml) | DSMZ 582 | 2 | 2 | 11 |
| 14 | [CultureMech:002131](data/normalized_yaml/bacterial/1_100_nutrient_agar_no_2.yaml) | DSMZ 953 | 1 | 1 | 6 |
| 17 | [CultureMech:008340](data/normalized_yaml/bacterial/1_10_marine_broth_agar.yaml) | NBRC 990 | 7 | 3 | 7 |
| 18 | [CultureMech:008604](data/normalized_yaml/bacterial/1_10_mb_agar.yaml) | NBRC 1306 | 1 | 1 | 1 |
| 19 | [CultureMech:002130](data/normalized_yaml/bacterial/1_10_nutrient_agar_no_2.yaml) | DSMZ 952 | 1 | 1 | 6 |
| 21 | [CultureMech:000859](data/normalized_yaml/bacterial/1_10_pygv_medium_modified.yaml) | DSMZ 1398 | 1 | 1 | 1 |
| 24 | [CultureMech:008724](data/normalized_yaml/bacterial/1_10_r2a_gellan_gum_medium2.yaml) | NBRC 1462 | 6 | 6 | 6 |
| 25 | [CultureMech:001052](data/normalized_yaml/bacterial/1_10_r2a_medium.yaml) | DSMZ 1578 | 3 | 3 | 11 |
| 39 | [CultureMech:008341](data/normalized_yaml/bacterial/1_2_r2a_75_asw.yaml) | NBRC 991 | 6 | 3 | 6 |
| 46 | [CultureMech:002156](data/normalized_yaml/bacterial/1_2_ytss_medium.yaml) | DSMZ 974 | 2 | 1 | 6 |
| 67 | [CultureMech:000847](data/normalized_yaml/bacterial/23_mgm_medium.yaml) | DSMZ 1387 | 1 | 1 | 13 |
| 70 | [CultureMech:000926](data/normalized_yaml/bacterial/28_mh_medium.yaml) | DSMZ 1460 | 1 | 1 | 10 |
| 77 | [CultureMech:001751](data/normalized_yaml/bacterial/2_mh_medium.yaml) | DSMZ 620 | 2 | 1 | 8 |
| 98 | [CultureMech:001757](data/normalized_yaml/bacterial/5_sorbitol_medium.yaml) | DSMZ 626 | 2 | 2 | 7 |

## Collection coverage

I screened the first 100 sorted records for collection identifiers. They comprise 46 MediaDive, 46 TOGO and eight KOMODO identifiers. Of the TOGO records, 31 have an NBRC recipe link. The table lists the records with accepted evidence. A record without an addition remains unverified. It does not establish failure to grow. The next group covers offsets 100–199.

Each organism entry cites the individual collection page. Assembly links use the deposit number or a documented strain alias. For example, [DSM 15157](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15157) is SM19 in [NCBI Datasets](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000397065.2/).
- [DSM 5928](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5928) retains the collection name *Halomonas salina*. NCBI uses *Halomonas halophila* for [the same deposit](https://www.ncbi.nlm.nih.gov/biosample/SAMN34164688/).
- [DSM 6767](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6767) has a sequence attribution warning. Its medium is explicit, but I found no reliable assembly match in the NCBI Datasets results. I excluded the disputed sequence and did not substitute the type strain's genome.
- [DSM 10229](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10229) lists 756b in the collection summary. The main cultivation field highlights 756a. The evidence records that distinction.
- [DSM 12412](https://www.dsmz.de/collection/catalogue/details/culture/DSM-12412) lists both 952 and 953 as alternatives. Those are two pairs for one deposit. DSM 6768 and [DSM 21034](https://www.dsmz.de/collection/catalogue/details/culture/DSM-21034) each have two assemblies. Each deposit counts once on its respective medium.
- For NBRC entries I checked the cultivation medium field (培養培地) against the English catalogue's Growth Condition table. The entries leave optional agar unspecified for [1347](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1347), [990](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=990), [991](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=991) and [1306](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1306). The same caveat applies to optional gellan gum for [1462](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1462).
- [NBRC 103931](https://www.nite.go.jp/nbrc/dbrp/dataview?dataId=STNB0000000103931) and [NBRC 103932](https://www.nite.go.jp/nbrc/dbrp/dataview?dataId=STNB0000000103932) both identify *Luteolibacter algae*. The [assembly for KCTC 22040](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_042683045.1/) belongs only to 103931. I left NBRC 103932, 103623, 103624 and 114995 without assemblies because I could not verify exact matches.
- NBRC 103623 and 103624 list 990 as both a cultivation option and a rehydration fluid. Only the cultivation listing supports the two examples.
- [NBRC 103928](https://www.nite.go.jp/nbrc/dbrp/dataview?dataId=STNB0000000103928) and [NBRC 103930](https://www.nite.go.jp/nbrc/dbrp/dataview?dataId=STNB0000000103930) each list 990 and 991 under cultivation. These two deposits account for four pairs. Only 103928 has the alias KCTC 12988. I withheld unverified assembly links for NBRC 103625, 103927 and 103930.
- [DSM 15172](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15172) is DSS-10. I excluded the DSS-3 genome. I also left [DSM 5897](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5897) without an assembly. Its VKM B-1609 identifier does not establish a match to the other deposit.
- [DSM 7146](https://www.dsmz.de/collection/catalogue/details/culture/DSM-7146) explicitly lists 626 as an alternative in the summary. Its main field highlights 105. The MediaDive row alone would have been insufficient.
- Offset 70 is in the assigned bacterial directory. The catalogue identifies [DSM 18322](https://www.dsmz.de/collection/catalogue/details/culture/DSM-18322) as *Halorubrum aquaticum*, an archaeon. I preserved the existing path and category.

## PubMed stopped by owner direction

The assigned range is offsets 0–4,799 in the sorted bacterial paths at `3d84470ad9`. The initial run stopped during offset 23. All 187 searches from the first request returned valid JSON with empty ID lists. I retained the 23 completed proposals (offsets 0–22, zero candidates) separately.

The one authorized retry started at offset 0. I interrupted it on the owner's instruction at **offset 45**, `1_2_tryptic_soy_broth_anaerobic.yaml`, after four searches on that record. The command exited 130. Its last completed proposal was offset 44, `1_2_tryptic_soy_broth_anaerobe.yaml`. The retry wrote 45 files covering offsets 0–44. Of 338 searches, 42 returned IDs. No HTTP 429 was logged. No further PubMed searches or abstract fetches will run.

The 19 REVIEW proposals on nine records represent 18 distinct papers. None was applied. The search terms for the nine previously curated records allowed a match on broad growth or culture terms. The abstracts did not establish the exact strain and medium together. For example, PMIDs 26303908 and 28875922 identify the respective deposits but omit the collection medium IDs or equivalent complete recipes. PMID 24599521 appeared at both offsets 14 and 19 but describes a different organism and medium. PMID 29331525 reports selected ingredients and yields without establishing the proposed formulation.

## Four catalogue leads left in REVIEW

The [J1273](https://mediadive.dsmz.de/strains/medium/J1273) and [J1088](https://mediadive.dsmz.de/strains/medium/J1088) MediaDive tables each have a blank growth field. The indexed JCM entries provide stronger leads, but attempts to cache the primary catalogue pages failed. The assembly matches establish identity only. Neither lead is included in the example count or the PubMed proposals.
- **Offset 0** — [*Uab amorphum* SRT547, JCM 39082](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=39082) is listed in co-culture with *Alteromonas macleodii* on JCM 1273. NCBI lists SRT547 as *Candidatus Uabimicrobium amorphum* ([GCF_009002475.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_009002475.1/), NCBITaxon:2596890). The partner lacks a strain identifier. The [normalized record](data/normalized_yaml/bacterial/0_01_lb_seawater_medium.yaml) specifies Miller LB while [MediaDive](https://mediadive.dsmz.de/medium/J1273) specifies Lennox. Resolve that difference and retain the co-culture restriction before admission.
- **Offset 1** — [*Methyloversatilis discipulorum* FAM1, JCM 30542](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=30542) lists JCM 1088. NCBI links FAM1 to [GCF_000527135.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000527135.1/) (NCBITaxon:1119528). JCM 663 appears only as rehydration fluid. A cached primary excerpt for 1088 is still needed.
- **Offset 25** — [DSM 29841](https://www.dsmz.de/collection/catalogue/details/culture/DSM-29841) lists 1578 in the cultivation field but 1492 in the summary. [DSM 100725](https://www.dsmz.de/collection/catalogue/details/culture/DSM-100725) also lists 1578 in the field, while its summary gives 428 or diluted 830. I withheld both pending clarification of the differing lists.

## Rejected near misses
- At offset 7, [the yogurt study](https://doi.org/10.12938/bmfh.33.31) identifies *L. delbrueckii* subsp. *bulgaricus* 2038 on the formate-supplemented milk in TOGO M2916. Figure 2B reports dissolved oxygen, peroxide and pH for that monoculture. The viable counts in Figure 1A concern the mixed starter in a different formulation. I did not transfer those counts or infer growth from chemical changes.
- [PMID 14711672](https://pubmed.ncbi.nlm.nih.gov/14711672/) reports colony formation for a subset of isolates in aggregate. Its abstract does not identify which collection strains grew or establish the exact JCM 804 formulation.
- [DSM 10236](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10236) appears in the [756b table](https://mediadive.dsmz.de/strains/medium/756b), but the individual catalogue page gives 756a and does not confirm 756b.
- [DSM 25613–25615](https://mediadive.dsmz.de/strains/medium/1388) and [DSM 6004–6007](https://mediadive.dsmz.de/strains/medium/593) have genus-only identifications on the individual catalogue pages. I could not verify matching genomes.
- The [medium 1339](https://mediadive.dsmz.de/strains/medium/1339) and [medium 1650](https://mediadive.dsmz.de/strains/medium/1650) tables have no strain rows. The designation J5B in the name of medium 1650 cannot establish a growth claim.
- [DSM 113701 and DSM 111490](https://mediadive.dsmz.de/strains/medium/1578) and [DSM 18321](https://mediadive.dsmz.de/strains/medium/1460) have genus-only identifications in the tables. I could not establish a matching genome. The row for DSM 111490 also flags a variant. The [1365 table](https://mediadive.dsmz.de/strains/medium/1365) has no strain rows.

## Commands and verification
- `just propose-growth --category bacterial --offset 0 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` stopped with exit 130 on the original run. The authorized retry of that command ended with exit 130 on the owner’s stop instruction. I did not run `just fetch-pubmed` for the interrupted batch.
- I ran `just apply-growth --proposal-dir .temp/vetted`, `just apply-growth --proposal-dir .temp/round2/vetted`, `just apply-growth --proposal-dir .temp/round3/vetted` and `just apply-growth --proposal-dir .temp/retry-0/vetted` against private copies, each as a preview, then with `--apply`, then as another preview. The repeat previews proposed zero additions. I used a separate draft for each NBRC deposit because the writer groups entries by taxon and would combine different strains of the same species. The writer omitted strain and evidence fields for these qualitative entries. I used ruamel.yaml to insert the validated additions, strain numbers, literal excerpts, source links and appended history. No formulation or variant changed.
- Each command below passed schema, term and reference validation, with 121 reference checks in total. I populated the NCBITaxon label cache through OLS to conserve disk space. The untouched records for 593, 582, 952, 953, 1578, 974, 1387, 1460, 620 and 626 reproduced citation-title mismatches. I matched those ten titles to the names in the hash-verified MediaDive responses, retaining the identifiers and source notes.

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
just validate data/normalized_yaml/bacterial/1_10_r2a_gellan_gum_medium2.yaml
just validate data/normalized_yaml/bacterial/1_10_r2a_medium.yaml
just validate data/normalized_yaml/bacterial/1_2_r2a_75_asw.yaml
just validate data/normalized_yaml/bacterial/1_2_ytss_medium.yaml
just validate data/normalized_yaml/bacterial/23_mgm_medium.yaml
just validate data/normalized_yaml/bacterial/28_mh_medium.yaml
just validate data/normalized_yaml/bacterial/2_mh_medium.yaml
just validate data/normalized_yaml/bacterial/5_sorbitol_medium.yaml
```

`just validate-growth` exited 0 before and after curation. Its parser recognizes only PMIDs and DOIs. Comparing the full verdict tables showed that all 48 additional MISSING_REFERENCE rows correspond to the 26 DSMZ and 22 NBRC catalogue citations. No baseline row disappeared. I verified each excerpt verbatim in both the original catalogue HTML and the reference validator cache for the cited URL. The longest excerpt is six words (39 characters).

| Growth gate | Untouched | After curation |
| --- | ---: | ---: |
| Checked | 1,192 | 1,240 |
| MISSING_CACHE | 311 | 311 |
| MISSING_REFERENCE | 820 | 868 |
| NO_EVIDENCE | 61 | 61 |
| SNIPPET_NOT_IN_ABSTRACT | 0 | 0 |

`just validate-strict` and `just assign-ids-check` passed across 15,915 records. `git diff --check` passed.

## Product and merge checks
- `just validate-products` initially reported the missing SSSOM file. After `just generate-sssom`, `just validate-products` passed with 91 non-blocking warnings. The generated product remains ignored.
- `just verify-merges` exited 1 with 1,246 name conflicts and 3,286 fingerprint issues in the tracked merge layer. The paths and contents of the merged YAML files are unchanged from `3d84470ad9`. All 17 edited inputs retain their ingredient fingerprints.
- `just audit-merge-freshness` exited 1. A fresh derivation produced 10,786 records against 6,325 tracked. The 15,062 differences comprise 2,049 changed records, 4,276 only in the tracked set and 8,737 only in the fresh set. This is a corpus-wide comparison. No merged files were edited.

## Source retention

Shared library lookups did not return verified copies. Some lookups timed out. Before the owner stopped the literature search I verified the new assembly matches through both taxon and accession queries to NCBI Datasets. I retained public source captures, checksums, proposal files, the monitor log and draft inputs in the private worktree. The worktree-only instruction precluded writing to the external library. No captures or generated reports are part of the branch.
