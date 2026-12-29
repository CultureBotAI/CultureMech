# Slice C growth evidence

**119 verified strain–medium pairs across 10 normalized records.** These cover 73 strain designations (35 JCM, 30 DSM and 8 CCAP) after consolidating documented aliases. All 119 have scientific names and collection numbers. I verified 26 distinct assemblies for 34 pairs. Ten observations are restricted to eight named variants. The other 109 support the parent medium.

This is a partial search of slice C on `research/growth-examples-c-20261228`, based on `3d84470ad9`. The shared PubMed batch stopped on repeated zero-hit searches. UTEX returned HTTP 429. The 18 leads in REVIEW are excluded from the counts.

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

### Local citation screen

I re-read the 6,315 files in 66 windows of up to 100 paths, checking each offset, ID and record kind against the initial inventory. At commit `11c6029fea`, 217 media had a structured PMID or DOI outside curation history. Of those, 175 lacked a target organism. These comprised 155 bacterial, 8 specialized, 7 algal and 5 fungal records. They cited 48 distinct PMID strings and 35 distinct DOI strings. An article can have both identifiers. I assessed the 1992 and 1996 yeast papers, the 2017 algal study and the 2024 Marvania genome paper below. The remaining citations still need individual assessment.

## PubMed stop and validation

- Ran `just propose-growth --category bacterial --offset 9600 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` once with a local response monitor. Stopped on repeated empty result lists after 30 parsed ESearch replies with zero hits. These were valid zero-count results. PubMed returned no HTTP 429 during this run. Seven empty proposals were written for offsets 9600–9606. Offset 9607 was interrupted (exit 130). The batch is incomplete and the shared endpoint remains stopped.
- `just apply-growth --proposal-dir workspace/reports/growth_evidence_proposals/bacterial` previewed 7 proposals and 0 changes. There were no PMIDs to fetch or approved proposals to apply.
- `just validate-growth` exited 0 before and after the interrupted batch. Both runs checked 1,192 items with 311 MISSING_CACHE, 820 MISSING_REFERENCE and 61 NO_EVIDENCE. The two TSVs compared byte-for-byte equal with `cmp`.
- No growth claim follows from the empty searches. In particular, CultureMech:014856 is a stock entry for MediaDive solution 6155. No strain was identified growing on a complete medium by that search.

## Accepted pairs

| Normalized record | Medium | Category and offset | Pairs |
| --- | --- | --- | ---: |
| [CultureMech:000647](data/normalized_yaml/bacterial/mrs_medium.yaml) | [DSMZ 11](https://mediadive.dsmz.de/medium/11) | bacterial 12347 | 3 |
| [CultureMech:002667](data/normalized_yaml/bacterial/potato_dextrose_agar.yaml) | [JCM 30](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=30) | bacterial 12756 | 37 |
| [CultureMech:002617](data/normalized_yaml/bacterial/ym_agar.yaml) | [JCM 25](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=25) | bacterial 14265 | 37 |
| [CultureMech:001474](data/normalized_yaml/archaea/halobacteria_medium.yaml) | [DSMZ 372](https://mediadive.dsmz.de/medium/372) | archaea 419 | 14 |
| [CultureMech:002162](data/normalized_yaml/archaea/halobacterium_medium.yaml) | [DSMZ 97](https://mediadive.dsmz.de/medium/97) | archaea 425 | 7 |
| [CultureMech:015367](data/normalized_yaml/specialized/marine_thermococcus_medium.yaml) | [DSMZ 760](https://mediadive.dsmz.de/medium/760) | specialized 152 | 7 |
| [CultureMech:015342](data/normalized_yaml/specialized/spiribacter_medium_830_12_marine_salts.yaml) | [DSMZ 1537](https://mediadive.dsmz.de/medium/1537) | specialized 368 | 1 |
| [CultureMech:000071](data/normalized_yaml/algae/eg_jm.yaml) | [CCAP EG:JM](https://www.ccap.ac.uk/wp-content/uploads/MR_EG_JM.pdf) | algae 144 | 1 |
| [CultureMech:000117](data/normalized_yaml/algae/ppy.yaml) | [CCAP PPY](https://www.ccap.ac.uk/wp-content/uploads/MR_PPY.pdf) | algae 207 | 7 |
| [CultureMech:010463](data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml) | [DSMZ 186](https://mediadive.dsmz.de/medium/186) | fungal 95 | 5 |

### How the evidence was checked

- **JCM 25 and 30, 74 pairs.** I checked the [J25 strain table](https://mediadive.dsmz.de/strains/medium/J25?search=Saccharomyces%20cerevisiae&limit=100) and [J30 strain table](https://mediadive.dsmz.de/strains/medium/J30?search=Saccharomyces%20cerevisiae&limit=100), then each accepted strain’s own MediaDive page. Each numbered medium links back to that exact accession and has a positive “Growth observed” check in the same entry. I checked for modifications on both views. The quoted excerpt is the exact medium label. The collection number identifies the strain and NCBITaxon:4932 identifies the species. I left culture purity unset. JCM 666 was listed as rehydration fluid and was excluded.
- **DSMZ 11, 97, 372, 760 and 1537, 32 pairs.** Each strain’s own DSMZ catalogue entry lists the medium. BacDive shows a positive growth result on the exact medium row. The excerpt names the medium and number. The adjacent Growth cell encodes Yes in the icon’s title and alt text. The explanation gives the row’s source number.
- **DSMZ 186, 5 pairs.** The evidence is DSMZ’s stated cultivation conditions for the exact yeast accessions.
- **CCAP EG:JM, 1 pair.** The [CCAP 251/1B maintenance entry](https://www.ccap.ac.uk/catalogue/strain-251-1b) links to the exact CCAP EG_JM recipe and reports other organisms present. I left culture type unset. The [genome study](https://doi.org/10.12688/wellcomeopenres.22468.1) also identifies the strain and names EG:JM. Its historical formulation remains unresolved. The current collection entry establishes the medium identity.
- **CCAP PPY, 7 pairs.** I checked each collection number, scientific name, axenic status and serial maintenance statement. Each maintenance entry links to the recipe matching both local ingredient amounts. PPY is filed in the algae directory. The targets are freshwater ciliates.

The tables and strain pages share catalogue provenance. They do not represent independent experiments. No growth rates or negative results were inferred. The bacterial directory includes the two JCM agar records used for yeast. The category and the medium names supplied no growth evidence.

I compared the numbered recipes with MediaDive and the JCM recipes with the accessible RIKEN recipe pages. Direct RIKEN requests timed out and its alternate host returned HTTP 503. The 74 JCM observations cite retrievable MediaDive strain pages cached by the repository validator. I corrected the prefixed reference titles for 11, 97, 372 and J25 after the original files failed title validation. On EG:JM I matched the existing article title to Crossref’s encoded ampersand and final punctuation after the original title failed validation. I checked the decoded wording against the article. All original ingredients, evidence and history are preserved. I used the validated recipe writer and a round-trip comparison. The PubMed apply script attaches evidence to metrics and cannot represent these qualitative catalogue observations.

<details>
<summary>View the 73 strain designations, primary catalogue links and 119 medium matches</summary>

Each medium links to the specific catalogue entry for its strain. Where the assembly is unresolved, the scientific name and collection number identify the strain.

| Scientific name | Strain | Supported medium or variant | Verified assembly |
| --- | --- | --- | --- |
| *Haloarcula argentinensis* | DSM 12282 | [DSMZ 372](https://bacdive.dsmz.de/strain/5906) | [GCA_000336895.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336895.1/) |
| *Haloarcula hispanica* | DSM 4426 | [DSMZ 372](https://bacdive.dsmz.de/strain/5900) | [GCA_000223905.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000223905.1/) |
| *Haloarcula japonica* | DSM 6131 | [DSMZ 372](https://bacdive.dsmz.de/strain/5905) | [GCA_000336635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336635.1/) |
| *Haloarcula marismortui* | DSM 3752 | [DSMZ 97](https://bacdive.dsmz.de/strain/5904), [DSMZ 372](https://bacdive.dsmz.de/strain/5904) | [GCA_000011085.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000011085.1/) |
| *Haloarcula quadrata* | DSM 11927 | [DSMZ 372, static](https://bacdive.dsmz.de/strain/5907) | [GCA_003634715.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_003634715.1/) |
| *Haloarcula vallismortis* | DSM 3756 | [DSMZ 97](https://bacdive.dsmz.de/strain/5903), [DSMZ 372](https://bacdive.dsmz.de/strain/5903) | [GCA_000337775.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337775.1/) |
| *Halobacterium noricense* | DSM 15987 | [DSMZ 372, liquid and static](https://bacdive.dsmz.de/strain/5915) | [GCA_021233435.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_021233435.1/) |
| *Halobacterium salinarum* | DSM 3754 | [DSMZ 372](https://bacdive.dsmz.de/strain/5912) | [GCA_008124605.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_008124605.1/) |
| *Halococcus morrhuae* | DSM 1308 | [DSMZ 97](https://bacdive.dsmz.de/strain/5917), [DSMZ 372](https://bacdive.dsmz.de/strain/5917) | Unresolved |
| *Haloferax mediterranei* | DSM 1411 | [DSMZ 372](https://bacdive.dsmz.de/strain/5932) | [GCA_005406325.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_005406325.1/) |
| *Haloferax volcanii* | DSM 3757 | [DSMZ 97](https://bacdive.dsmz.de/strain/5933), [DSMZ 372](https://bacdive.dsmz.de/strain/5933) | [GCA_000025685.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000025685.1/) |
| *Halorubrum saccharovorum* | DSM 1137 | [DSMZ 97](https://bacdive.dsmz.de/strain/5938), [DSMZ 372](https://bacdive.dsmz.de/strain/5938) | [GCA_000337915.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337915.1/) |
| *Kluyveromyces lactis* | DSM 4394 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4394) | [GCA_030564225.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_030564225.1/) |
| *Kluyveromyces lactis var. lactis* | DSM 70799 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70799) | [GCA_000002515.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000002515.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | DSM 2601 | [DSMZ 11](https://bacdive.dsmz.de/strain/6493) | [GCA_001888655.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001888655.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | DSM 20174 | [DSMZ 11](https://bacdive.dsmz.de/strain/6629) | [GCA_014131735.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014131735.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | DSM 20205 | [DSMZ 11](https://bacdive.dsmz.de/strain/6499) | [GCA_002749655.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002749655.1/) |
| *Marvania coccoides* | CCAP 251/1B | [CCAP EG:JM](https://www.ccap.ac.uk/catalogue/strain-251-1b) | [GCA_963854735.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_963854735.1/) |
| *Natrialba aegyptia* | DSM 13077 | [DSMZ 97](https://bacdive.dsmz.de/strain/5963), [DSMZ 372](https://bacdive.dsmz.de/strain/5963) | [GCA_000337535.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337535.1/) |
| *Natrinema pallidum* | DSM 3751 | [DSMZ 97](https://bacdive.dsmz.de/strain/5889), [DSMZ 372](https://bacdive.dsmz.de/strain/5889) | [GCA_000337615.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337615.1/) |
| *Saccharomyces cerevisiae* | DSM 4266 | [DSMZ 186 at pH 5](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70449 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449), [JCM 25](https://mediadive.dsmz.de/strains/view/DSM%2070449), [JCM 30](https://mediadive.dsmz.de/strains/view/DSM%2070449) | [GCA_900178425.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900178425.1/) |
| *Saccharomyces cerevisiae* | DSM 70478 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70478), [JCM 25](https://mediadive.dsmz.de/strains/view/DSM%2070478), [JCM 30](https://mediadive.dsmz.de/strains/view/DSM%2070478) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 1499 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%201499), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%201499) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 1817 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%201817), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%201817) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 1818 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%201818), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%201818) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 1819 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%201819), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%201819) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2214 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202214), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202214) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2215 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202215), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202215) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2216 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202216), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202216) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2217 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202217), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202217) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2219 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202219), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202219) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2222 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202222), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202222) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2327 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202327), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202327) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2328 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202328), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202328) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2329 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202329), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202329) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2330 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202330), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202330) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2331 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202331), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202331) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 2985 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%202985), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%202985) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3529 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203529), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203529) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3530 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203530), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203530) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3532 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203532), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203532) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3533 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203533), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203533) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3548 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203548), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203548) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3559 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203559), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203559) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3563 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203563), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203563) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 3582 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%203582), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%203582) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 5710 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%205710), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%205710) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 5917 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%205917), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%205917) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 5918 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%205918), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%205918) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 17248 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2017248), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2017248) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 17249 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2017249), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2017249) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 21857 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2021857), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2021857) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 21972 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2021972), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2021972) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 21974 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2021974), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2021974) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 21984 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2021984), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2021984) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 21985 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2021985), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2021985) | Unresolved |
| *Saccharomyces cerevisiae* | JCM 21998 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2021998), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2021998) | Unresolved |
| *Spiribacter curvatus* | DSM 28542 | [DSMZ 1537](https://bacdive.dsmz.de/strain/131405) | [GCA_000485905.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000485905.1/) |
| *Tetrahymena pyriformis* | CCAP 1630/1W | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-1w) | Unresolved |
| *Tetrahymena thermophila* | CCAP 1630/1M | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-1M) | Unresolved |
| *Tetrahymena thermophila* | CCAP 1630/1P | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-1p) | Unresolved |
| *Tetrahymena thermophila* | CCAP 1630/1Q | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-1Q) | Unresolved |
| *Tetrahymena thermophila* | CCAP 1630/1U | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-1u) | Unresolved |
| *Tetrahymena thermophila* | CCAP 1630/4A | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-4a) | Unresolved |
| *Tetrahymena vorax* | CCAP 1630/3C | [CCAP PPY](https://www.ccap.ac.uk/catalogue/strain-1630-3C) | Unresolved |
| *Thermococcus acidaminovorans* | DSM 11906 | [DSMZ 760 at pH 7.5](https://bacdive.dsmz.de/strain/16870) | Unresolved |
| *Thermococcus alcaliphilus* | DSM 10322 | [DSMZ 760 at pH 7.0–7.5](https://bacdive.dsmz.de/strain/16867) | [GCA_024054535.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_024054535.1/) |
| *Thermococcus bergensis* | DSM 27149 | [DSMZ 760 at pH 7.0](https://bacdive.dsmz.de/strain/169463) | [GCA_020386975.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_020386975.1/) |
| *Thermococcus chitonophagus* | DSM 10152 | [DSMZ 760 at pH 6.5–6.7](https://bacdive.dsmz.de/strain/16866) | Unresolved |
| *Thermococcus coalescens* | DSM 16538 | [DSMZ 760 at pH 6.5](https://bacdive.dsmz.de/strain/16886) | [GCA_055392585.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_055392585.1/) |
| *Thermococcus gammatolerans* | DSM 15229 | [DSMZ 760 at pH 6.5](https://bacdive.dsmz.de/strain/16885) | [GCA_000022365.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000022365.1/) |
| *Thermococcus gorgonarius* | DSM 10395 | [DSMZ 760 at pH 6.5](https://bacdive.dsmz.de/strain/16872) | [GCA_002214385.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002214385.1/) |

</details>

### Strain and variant decisions

- The two JCM tables each list 38 *Saccharomyces cerevisiae* accessions. I accepted 35 JCM numbers and two DSM records with documented JCM aliases. [DSM 70449](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449) is JCM 7255 and CBS 1171. [DSM 70478](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70478) is JCM 2220 and CBS 400. I retained each DSM number across all three media. The aliases are not counted again. The CBS 1171 assembly names that strain directly. My NCBI Datasets queries did not establish another exact assembly for these observations. The 72 identifiers count documented strain designations, without assuming that all deposits are genetically distinct.

- [DSM 15987](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15987) is limited to a liquid, static variant of 372. [DSM 11927](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11927) is limited to a static variant. Each target links to its variant. Neither adds a positive assertion on the unrestricted parent.
- The entries preserve poor growth on agar for DSM 3752 and the supplier qualifications for DSM 3754, DSM 1411 and DSM 11927.
- DSM 1308 is pinned by its full name and collection number. The NCBI Datasets query for taxon 2250 returned 4 assembly records, all for DSM 1307. None was transferred. Species-level taxonomy terms remain species-level where strain terms were unavailable.
- The seven *Thermococcus* observations on 760 are restricted to five pH variants. Following the [culture type rule](scripts/curate_organism_culture_type.py), I removed the parent culture type I had set in this pass. All seven targets remain scoped to their variants. DSMZ 514 is a component of 760. I counted no additional growth on 514. For [DSM 27149](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27149), the catalogues quote the organism name and the taxon label follows NCBI.
- [DSM 11906](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11906) has no assigned assembly because the taxon query for 71280 returned an empty object. For [DSM 10152](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10152), [GCA_900012635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900012635.1/) identifies isolate 1. I could not establish that this was GC 74. Both pairs qualify by strain.
- The [DSM 28542 catalogue](https://www.dsmz.de/collection/catalogue/details/culture/DSM-28542) ties *Spiribacter curvatus* to UAH-SP71. For *Lactiplantibacillus plantarum* subsp. *plantarum*, I checked each DSM number separately. The assembly for [DSM 20205](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20205) names ATCC 8014. The other two assemblies name their DSM strains directly.
- For medium 186, the verified assembly aliases are NRRL Y-8279 for [DSM 4394](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4394), NRRL Y-1140 for [DSM 70799](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70799) and CBS 1171 for [DSM 70449](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449). [DSM 4266](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) is limited to its documented pH variant. I did not transfer the parental S288C genome to this descendant.
- For CCAP 251/1B, [Table 1 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11833223/) identify the primary assembly GCA_963854735.1 and sequencing sample SAMEA12753646. [BioSamples](https://www.ebi.ac.uk/biosamples/samples/SAMEA12753646) identifies that sample as derived from [SAMEA12753552](https://www.ebi.ac.uk/biosamples/samples/SAMEA12753552), the voucher in the [assembly report](https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/GCA_963854735.1/dataset_report). Both list CCAP251/1B and specimen Ox800021. I counted the strain once and omitted the alternate haplotype.
- For the PPY strains, NCBI Datasets returned only SB210 or SB210-E for *Tetrahymena thermophila* and no assembly reports for *T. pyriformis* or *T. vorax*. I could not verify an exact genome match for any of these strains.

## REVIEW and rejections

The 7 PubMed proposals contain 0 REVIEW candidates. I held 18 other strain–medium leads for review. These include 7 DSMZ, 4 UTEX, 3 CCAP, 2 JCM and 2 paper-based matches.

- DSMZ 97 with DSM 1411, DSM 11927 or DSM 3754 remains in REVIEW. MediaDive lists these strains, but their current DSMZ catalogue entries list only 372. BacDive also omits 97 for DSM 1411. An omitted listing does not establish failure to grow.
- DSM 1308 on DSMZ 146 remains in REVIEW. The catalogue supports the numbered medium. The local [record](data/normalized_yaml/archaea/halococcus_medium.yaml) carries component stock amounts as if they were final, whereas the [source](https://mediadive.dsmz.de/rest/medium/146) separates three stocks. I left this discrepancy for formulation review.
- UTEX returned HTTP 429 on the strain and medium pages. I stopped retrieval. The indexed leads for *Chlamydomonas reinhardtii* were [LB 2607](https://utex.org/products/utex-lb-2607) and [LB 2608](https://utex.org/products/utex-lb-2608) on [Modified Bold 3N](data/normalized_yaml/algae/Modified_Bolds_3N_Medium.yaml), plus [2247](https://utex.org/products/utex-2247) and [B 2246](https://utex.org/products/utex-b-2246) on [P49](data/normalized_yaml/algae/P49_Medium.yaml). No verified source cache was obtained for these claims. The P49 leads also describe agar slants, requiring a variant of the liquid parent if confirmed.
- CCAP [1630/1C](https://www.ccap.ac.uk/catalogue/strain-1630-1c), [1630/1S](https://www.ccap.ac.uk/catalogue/strain-1630-1s) and [1630/2](https://www.ccap.ac.uk/catalogue/strain-1630-2) list PPY but point to the legacy `/media/documents/PPY.pdf` path. The HTTPS check returned 404. I left these out because I could not confirm the linked version.
- [DSM 11906](https://bacdive.dsmz.de/strain/16870) and [DSM 10322](https://bacdive.dsmz.de/strain/16867) on [DSMZ 926](data/normalized_yaml/archaea/alkaliphilic_thermococcus_medium.yaml) are BacDive positives. Their current DSMZ entries specify 760, with 514 listed only as a component. I did not resolve this difference.
- [DSM 10152](https://bacdive.dsmz.de/strain/16866) has support for 766. In the [local record](data/normalized_yaml/archaea/thermococcus_chitinophagus_medium.yaml), 19 ingredients unique to two constituent stocks match their stock amounts instead of their contributions to the final medium. The [source](https://mediadive.dsmz.de/rest/medium/766) separates those stocks from the main recipe. The formulation needs review. I did not count the constituent media as growth observations.
- DSM 70424 appears on the two JCM medium tables. I could not corroborate a JCM accession in its [DSMZ alias list](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70424). I held both leads to avoid a possible duplicate.
- *Saccharomyces cerevisiae* CBS 8066 has explicit glucose and ethanol control observations in [Verduyn et al. (1992)](https://doi.org/10.1002/yea.320080703). I inspected the [TU Delft copy](https://repository.tudelft.nl/file/File_025a63db-3c03-4a9d-b18c-d37a795e6cad), printed p. 502 and Table 3 on p. 510. The printed molybdate formula and the database dose remain unreconciled in [MediaDB 397](data/normalized_yaml/fungal/yeast_mineral_medium_10_g_l_glucose.yaml) and [398](data/normalized_yaml/fungal/yeast_mineral_medium_7_5_g_l_ethanol.yaml). I left both matches in review and did not transfer the benzoate treatments to the basal recipes.

### Other rejected leads

- [Algal Cultures, p. 941](https://www.arrogantgenome.com/wp-content/uploads/2013/12/Polytoma_ptDNA.pdf#page=10) places *Chlamydomonas leiostraca* SAG 11-49 in Volvox medium. The cited method does not distinguish the [SAG](data/normalized_yaml/algae/volvox.yaml) and [UTEX](data/normalized_yaml/algae/Volvox_Medium.yaml) records. The [SAG strain catalogue](https://sagdb.uni-goettingen.de/detailedList.php?str_number=11-49) lists ESP Ag, a separate maintenance condition. I excluded both Volvox assignments.
- The same methods section puts *Polytoma uvella* UTEX 964 in Polytomella medium. It gives percentages without specifying their basis or the hydration state of sodium acetate. I could not confirm equivalence with the [UTEX formulation](data/normalized_yaml/algae/Polytomella_Medium.yaml). The strain accession alone cannot resolve the formulation.
- [MediaDB 399](data/normalized_yaml/fungal/yeast_mineral_medium_25_g_l_glucose.yaml) and [400](data/normalized_yaml/fungal/yeast_mineral_medium_7_9_g_l_ethanol.yaml) cite the same [1996 yeast study](https://repository.tudelft.nl/file/File_980a303e-e5c4-40e9-ae2c-d1efee438339?preview=1). Table 1 identifies T2-3D as a derivative of CBS 8066 and the GG strains as derivatives of T2-3D. I could not establish a collection accession or genome for the experimental strains. Using CBS 8066 would misattribute the observations to their ancestor.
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
| `just validate data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml` | 6 |
| `just validate data/normalized_yaml/bacterial/mrs_medium.yaml` | 13 |
| `just validate data/normalized_yaml/algae/eg_jm.yaml` | 2 |
| `just validate data/normalized_yaml/algae/ppy.yaml` | 7 |
| `just validate data/normalized_yaml/bacterial/ym_agar.yaml` | 43 |
| `just validate data/normalized_yaml/bacterial/potato_dextrose_agar.yaml` | 37 |

`just validate-growth` exited 0 at each checkpoint.

| Checkpoint | Evidence items | MISSING_CACHE | MISSING_REFERENCE | NO_EVIDENCE |
| --- | ---: | ---: | ---: | ---: |
| Baseline and stopped proposal batch | 1,192 | 311 | 820 | 61 |
| Archaeal records | 1,219 | 311 | 847 | 61 |
| Specialized and yeast records | 1,239 | 311 | 867 | 61 |
| Including the bacterial record | 1,242 | 311 | 870 | 61 |
| Including CCAP PPY and after the 760 scope correction | 1,249 | 311 | 877 | 61 |
| JCM yeast observations and DSM 70478 on 186 | 1,324 | 311 | 952 | 61 |
| CCAP 251/1B on EG:JM | 1,325 | 311 | 953 | 61 |

**The 133 new MISSING_REFERENCE rows are all catalogue URLs.** They comprise 74 MediaDive, 32 BacDive, 19 DSMZ catalogue and 8 CCAP excerpts. The [growth validator](scripts/validate_evidence_references.py) recognizes PMID and DOI syntax only. Its exit status cannot certify these URL snippets. I left the validator and baseline intact.

- `.venv/bin/python .temp/audit_all.py` independently compared the edited records with the base revision and inventory. It verified the source medium numbers, collection designations, NCBI labels, assembly aliases, evidence and variant links. All 133 excerpts matched literally in the content of 87 identifier-specific cache files. Of these excerpts, 123 support strain entries and 10 support variant definitions. The longest single excerpt was 15 words. The largest combined quotation was 18 words per URL. The TSV comparison preserved all 1,192 baseline rows and matched the new rows one-for-one by path, excerpt and URL. The verification script and caches are private worktree artifacts.
- `uv run python -m pytest -o addopts='' tests/test_organism_culture_type.py tests/test_kgx_variant_growth_scope.py -q` passed all 25 tests. The independent audit also called the export function on every added target. It produced 109 parent edges and suppressed all 10 variant-scoped edges. I checked the edge function directly. Koza was unavailable for a full KGX export.
- `.venv/bin/python .temp/audit_report.py` matched the 73 strain rows to all 119 observations in the YAML, including the supporting links, variant assignments and assemblies. It also checked the local record links and per-record validation totals.
- `just validate-strict --workers 3 --quiet --out .temp/verify/strict-marv.tsv` checked 15,915 files with zero schema errors. `just assign-ids-check` and `just check-id-catalog` passed on the EG:JM run. `just validate-products` initially reported a missing SSSOM product. After `just generate-sssom`, it passed with 91 non-blocking warnings, including on the run with EG:JM. Generated products are excluded from this branch.
- Both merge checks exited 1. `just verify-merges` found 1,246 name conflicts and 3,286 fingerprint issues in the unchanged merge files. `just audit-merge-freshness --list` compared 6,325 tracked records with 10,786 freshly derived records. Of 15,062 differences, 2,049 changed, 4,276 appeared only in tracked output and 8,737 appeared only in regenerated output. The final run with EG:JM reproduced the counts seen before the PPY and JCM additions. I left tracked merge files untouched.
- `git diff --check 3d84470ad9` passed. Shared-library lookups did not yield a verified copy. I retained public source captures in the worktree without publishing a separate library copy.

## Open decisions

The shared PubMed search remains stopped pending clarification about valid zero-hit replies. The service returned parsed zero counts on stock solutions. I did not treat this as permission to skip ahead or retry. Offset 9607 was interrupted. The first complete bacterial medium is at offset 10076. The remaining offsets have not been searched through that endpoint. UTEX also remains stopped after rate limiting. No results are inferred for unsearched records.
