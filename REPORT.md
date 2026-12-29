# Slice C growth evidence

**263 verified strain–medium pairs across 14 normalized records.** These cover 191 strain designations (140 DSM, 43 JCM and 8 CCAP) after consolidating documented aliases. All pairs have scientific names and culture collection numbers. I verified 79 distinct assembly accessions for 99 pairs. Seventeen observations are restricted to 14 named variants. The other 246 support the parent medium.

This is a partial search of slice C on `research/growth-examples-c-20261228`, based on `3d84470ad9`. After repeated zero-hit searches, I stopped PubMed and followed the owner’s direction to use only collection sources. UTEX returned HTTP 429. The 32 leads in REVIEW are excluded from the counts. The collection-only continuation added 66 pairs. I checked all catalogue excerpts offline because the growth validator only recognizes paper identifiers.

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

### Collection-only follow-up

At `c13ee01d39`, I rechecked all 6,315 assigned paths in 66 windows using `.venv/bin/python .temp/collections/index.py`. Of 5,599 media, 1,847 had a MediaDive identifier in `media_term`. Another 519 had both a database name and a database ID under `sources`. The other 3,233 may contain links elsewhere. The field counts measure local coverage. I checked external collection pages for selected candidates.

I checked the [DSMZ 97 table](https://mediadive.dsmz.de/strains/medium/97) and [DSMZ 372 table](https://mediadive.dsmz.de/strains/medium/372), including all six cached pages for 372. They contained 19 and 111 distinct listings respectively. I screened for named haloarchaea with a positive growth indicator, a DSM number and no text in the modifications column. Excluding earlier decisions, the selected genera yielded 64 links for 57 strains. I checked the current DSMZ cultivation listing and the corresponding BacDive growth row before accepting a link.

The collection-only follow-up added **66 pairs for 58 strains**. The additions comprise 6 on DSMZ 97, 56 on DSMZ 372 and two each on DSMZ 589 and 1160. Of the 64 links from the initial screen, 61 passed and three remain in REVIEW. The other five additions came from a supplier-specific 372 listing and the [589](https://mediadive.dsmz.de/strains/medium/589) and [1160](https://mediadive.dsmz.de/strains/medium/1160) collection tables.

The table accounts for all 130 listings on 97 and 372. I checked the totals with `.venv/bin/python .temp/collections/dispositions.py`. The held group includes a conflicting growth indicator on 372. The genus-only group had no verified strain-specific assembly in this review.

| Medium | Previously accepted | Newly accepted | Held, including earlier reviews | Genus only | Other modifications left unassessed | Outside selected genera | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 97 | 7 | 6 | 4 | 2 | 0 | 0 | 19 |
| 372 | 14 | 56 | 3 | 21 | 12 | 5 | 111 |

I chose a single representative assembly when the BacDive genome description named the same DSM number or a documented equivalent. This added 41 distinct accessions for 45 pairs. I kept these accessions unversioned as shown in the catalogue. The assembly links point to accession records. The linked BacDive strain pages supply the evidence for these new assignments. I rechecked the genome links and alternate designations with `.venv/bin/python .temp/collections/independent.py`. Each of the 41 accessions pointed to one strain in the follow-up. None of the 85 alternate collection numbers checked occurred under more than one of those strains.

### Cross-check across slice C

I used `.venv/bin/python .temp/collections/crosswalk.py` to compare the accepted strains’ cached catalogue pages with the 1,847 distinct MediaDive identifiers and 102 unambiguous CCAP recipe URLs in this slice. Seven other CCAP URLs each referred to multiple local records. No accepted pair depended on those URLs.

I checked 268 strain pages, including pages used only for corroboration. Matching the links and growth indicators to the slice produced 282 distinct candidates for the accepted strains. All 263 accepted pairs were present. Of the 19 remaining links, 11 were already in REVIEW. The other eight were references to component media in DSMZ preparation lists. Seven link to 514 as part of 760, and [DSM 10152](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10152) also links to 141 as part of 766. None establishes growth on the component alone. This check covers the strains researched here. Other strains in the collections remain unassessed.

### Local citation screen

I re-read the 6,315 files in 66 windows of up to 100 paths, checking each offset, ID and record kind against the initial inventory. At commit `11c6029fea`, 217 media had a structured PMID or DOI outside curation history. Of those, 175 lacked a target organism. These comprised 155 bacterial, 8 specialized, 7 algal and 5 fungal records. They cited 48 distinct PMID strings and 35 distinct DOI strings. An article can have both identifiers. I assessed the 1992 and 1996 yeast papers, the 2017 algal study and the 2024 Marvania genome paper below. The remaining citations still need individual assessment.

At `93cb176480`, I repeated the same 66-window screen with `.venv/bin/python .temp/final_inline.py`. It found 174 media with a structured paper citation and no target organism (155 bacterial, 8 specialized, 6 algal, 5 fungal). Only [EG:JM](data/normalized_yaml/algae/eg_jm.yaml) left this set. These counts describe where the YAML contains literature identifiers. They cannot establish whether each article contains usable growth evidence.

I screened the citation fields of those 174 records with `.venv/bin/python .temp/evidence-check/in_notes.py`. A search for common collection numbers and versioned genome assembly accessions flagged 35 records (27 bacterial, 2 specialized and 6 algal). Only 2 of the 35 had a structured paper excerpt. The matched identifiers occurred in titles, notes or explanations. None occurred in the structured excerpts themselves. The screen covers selected identifier formats in the local YAML. A missed match says nothing about the full paper.

I checked five algal strain leads from [Emami et al. (2015)](https://www.nature.com/articles/srep10036) against the CCAP catalogue. One stays in REVIEW and four are excluded below. No new observations are counted from this screen.

### Yeast catalogue review

I checked eight MediaDive searches for [K. lactis](https://mediadive.dsmz.de/strains?search=Kluyveromyces%20lactis&limit=100) and the Saccharomyces names [cerevisiae](https://mediadive.dsmz.de/strains?search=Saccharomyces%20cerevisiae&limit=100), [pastorianus](https://mediadive.dsmz.de/strains?search=Saccharomyces%20pastorianus&limit=100), [eubayanus](https://mediadive.dsmz.de/strains?search=Saccharomyces%20eubayanus&limit=100), [uvarum](https://mediadive.dsmz.de/strains?search=Saccharomyces%20uvarum&limit=100), [bayanus](https://mediadive.dsmz.de/strains?search=Saccharomyces%20bayanus&limit=100), [carlsbergensis](https://mediadive.dsmz.de/strains?search=Saccharomyces%20carlsbergensis&limit=100) and [paradoxus](https://mediadive.dsmz.de/strains?search=Saccharomyces%20paradoxus&limit=100). The returned tables had 109 strain designations and 172 medium links. Each candidate required verification on the accession’s own page.

| Result of this review | Links |
| --- | ---: |
| Already documented at `a97d7458d9` | 79 |
| Added after source and identity checks | 78 |
| Held for taxonomic review | 5 |
| Held because the DSMZ page redirected to search | 2 |
| Set aside by source screening, including two previously held JCM links | 8 |
| **Total** | **172** |

I did not pursue human or animal specimen leads in this review. The 78 additions comprise 46 on DSMZ 186, 6 each on DSMZ 129 and 393, and 10 each on JCM 25 and 30. Four previously documented pairs gained an assembly without increasing the pair count.

## PubMed stop and validation

- Ran `just propose-growth --category bacterial --offset 9600 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty` once with a local response monitor. Stopped on repeated empty result lists after 30 parsed ESearch replies with zero hits. These were valid zero-count results. PubMed returned no HTTP 429 during this run. Seven empty proposals were written for offsets 9600–9606. Offset 9607 was interrupted (exit 130). The batch is incomplete and the shared endpoint remains stopped.
- `just apply-growth --proposal-dir workspace/reports/growth_evidence_proposals/bacterial` previewed 7 proposals and 0 changes. There were no PMIDs to fetch or approved proposals to apply.
- `just validate-growth` exited 0 before and after the interrupted batch. Both runs checked 1,192 items with 311 MISSING_CACHE, 820 MISSING_REFERENCE and 61 NO_EVIDENCE. The two TSVs compared byte-for-byte equal with `cmp`.
- No growth claim follows from the empty searches. In particular, CultureMech:014856 is a stock entry for MediaDive solution 6155. No strain was identified growing on a complete medium by that search.

## Accepted pairs

| Normalized record | Medium | Category and offset | Pairs |
| --- | --- | --- | ---: |
| [CultureMech:000647](data/normalized_yaml/bacterial/mrs_medium.yaml) | [DSMZ 11](https://mediadive.dsmz.de/medium/11) | bacterial 12347 | 3 |
| [CultureMech:000600](data/normalized_yaml/bacterial/payne_seghal_gibbons_medium.yaml) | [DSMZ 1160](https://mediadive.dsmz.de/medium/1160) | bacterial 12625 | 2 |
| [CultureMech:002667](data/normalized_yaml/bacterial/potato_dextrose_agar.yaml) | [JCM 30](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=30) | bacterial 12756 | 47 |
| [CultureMech:002617](data/normalized_yaml/bacterial/ym_agar.yaml) | [JCM 25](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=25) | bacterial 14265 | 47 |
| [CultureMech:001500](data/normalized_yaml/bacterial/ypd_medium.yaml) | [DSMZ 393](https://mediadive.dsmz.de/medium/393) | bacterial 14276 | 6 |
| [CultureMech:001474](data/normalized_yaml/archaea/halobacteria_medium.yaml) | [DSMZ 372](https://mediadive.dsmz.de/medium/372) | archaea 419 | 70 |
| [CultureMech:001716](data/normalized_yaml/archaea/halobacterium_lacusprofundii_medium.yaml) | [DSMZ 589](https://mediadive.dsmz.de/medium/589) | archaea 424 | 2 |
| [CultureMech:002162](data/normalized_yaml/archaea/halobacterium_medium.yaml) | [DSMZ 97](https://mediadive.dsmz.de/medium/97) | archaea 425 | 13 |
| [CultureMech:015367](data/normalized_yaml/specialized/marine_thermococcus_medium.yaml) | [DSMZ 760](https://mediadive.dsmz.de/medium/760) | specialized 152 | 7 |
| [CultureMech:015342](data/normalized_yaml/specialized/spiribacter_medium_830_12_marine_salts.yaml) | [DSMZ 1537](https://mediadive.dsmz.de/medium/1537) | specialized 368 | 1 |
| [CultureMech:000071](data/normalized_yaml/algae/eg_jm.yaml) | [CCAP EG:JM](https://www.ccap.ac.uk/wp-content/uploads/MR_EG_JM.pdf) | algae 144 | 1 |
| [CultureMech:000117](data/normalized_yaml/algae/ppy.yaml) | [CCAP PPY](https://www.ccap.ac.uk/wp-content/uploads/MR_PPY.pdf) | algae 207 | 7 |
| [CultureMech:010445](data/normalized_yaml/fungal/potato_dextrose_agar.yaml) | [DSMZ 129](https://mediadive.dsmz.de/medium/129) | fungal 74 | 6 |
| [CultureMech:010463](data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml) | [DSMZ 186](https://mediadive.dsmz.de/medium/186) | fungal 95 | 51 |

### How the evidence was checked

- **JCM 25 and 30, 94 pairs.** The initial [J25 strain table](https://mediadive.dsmz.de/strains/medium/J25?search=Saccharomyces%20cerevisiae&limit=100) and [J30 strain table](https://mediadive.dsmz.de/strains/medium/J30?search=Saccharomyces%20cerevisiae&limit=100) covered *S. cerevisiae*. The yeast review above supplied the additional leads. For every accepted strain I verified the positive “Growth observed” check and the exact numbered medium in the same MediaDive entry. I checked for modifications and quoted the literal medium label. I left culture purity unset. JCM 666 was listed as rehydration fluid and was excluded.
- **DSMZ 11, 97, 372, 589, 760, 1160 and 1537, 98 pairs.** Each strain’s own DSMZ catalogue entry lists the medium. BacDive shows a positive growth result on the exact medium row. The excerpt names the medium and number. The adjacent Growth cell encodes Yes in the icon’s title and alt text. The explanation gives the row’s source number.
- **DSMZ 129, 186 and 393, 63 pairs.** I checked the cultivation entry, its numbered recipe link and any strain summary. Where DSMZ names two media as alternatives, each link has its own support. The two potato dextrose agars are distinct source records. A listing for DSMZ 129 cannot support an assignment to JCM 30.
- **CCAP EG:JM, 1 pair.** The [CCAP 251/1B maintenance entry](https://www.ccap.ac.uk/catalogue/strain-251-1b) links to the exact CCAP EG_JM recipe and reports other organisms present. I left culture type unset. The [genome study](https://doi.org/10.12688/wellcomeopenres.22468.1) also identifies the strain and names EG:JM. Its historical formulation remains unresolved. The current collection entry establishes the medium identity.
- **CCAP PPY, 7 pairs.** I checked each collection number, scientific name, axenic status and serial maintenance statement. Each maintenance entry links to the recipe matching both local ingredient amounts. PPY is filed in the algae directory. The targets are freshwater ciliates.

The tables and strain pages share catalogue provenance. They do not represent independent experiments. I did not infer growth rates or negative results. The supplier-specific negative observation for DSM 1307 is explicit in the DSMZ entry. The bacterial directory includes the two JCM agar records used for yeast. The category and the medium names supplied no growth evidence.

I compared the numbered recipes with MediaDive and the JCM recipes with the accessible RIKEN recipe pages. Direct RIKEN requests timed out and its alternate host returned HTTP 503. The 94 JCM observations cite retrievable MediaDive strain pages cached by the repository validator. I corrected the prefixed reference titles for 11, 97, 129, 372, 393, 1160 and J25 after the original files failed title validation. On EG:JM I matched the existing article title to Crossref’s encoded ampersand and final punctuation after the original title failed validation. I checked the decoded wording against the article. All original ingredients, evidence and history are preserved. I used the validated recipe writer and a round-trip comparison. The PubMed apply script attaches evidence to metrics and cannot represent these qualitative catalogue observations.

<details>
<summary>View the 191 strain designations, primary catalogue links and 263 medium matches</summary>

Each medium links to the specific catalogue entry for its strain. Where the assembly is unresolved, the scientific name and collection number identify the strain.

| Scientific name | Strain | Supported medium or variant | Verified assembly |
| --- | --- | --- | --- |
| *Haloarcula argentinensis* | DSM 12282 | [DSMZ 372](https://bacdive.dsmz.de/strain/5906) | [GCA_000336895.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336895.1/) |
| *Haloarcula hispanica* | DSM 4426 | [DSMZ 372](https://bacdive.dsmz.de/strain/5900) | [GCA_000223905.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000223905.1/) |
| *Haloarcula japonica* | DSM 6131 | [DSMZ 372](https://bacdive.dsmz.de/strain/5905) | [GCA_000336635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336635.1/) |
| *Haloarcula marismortui* | DSM 3752 | [DSMZ 372](https://bacdive.dsmz.de/strain/5904), [DSMZ 97](https://bacdive.dsmz.de/strain/5904) | [GCA_000011085.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000011085.1/) |
| *Haloarcula quadrata* | DSM 11927 | [DSMZ 372, static](https://bacdive.dsmz.de/strain/5907) | [GCA_003634715.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_003634715.1/) |
| *Haloarcula vallismortis* | DSM 3756 | [DSMZ 372](https://bacdive.dsmz.de/strain/5903), [DSMZ 97](https://bacdive.dsmz.de/strain/5903) | [GCA_000337775.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337775.1/) |
| *Halobacterium noricense* | DSM 15987 | [DSMZ 372, liquid and static](https://bacdive.dsmz.de/strain/5915) | [GCA_021233435.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_021233435.1/) |
| *Halobacterium salinarum* | DSM 668 | [DSMZ 372](https://bacdive.dsmz.de/strain/5908), [DSMZ 97](https://bacdive.dsmz.de/strain/5908) | [GCA_059569135](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_059569135/) |
| *Halobacterium salinarum* | DSM 669 | [DSMZ 372](https://bacdive.dsmz.de/strain/5909) | [GCA_020736485](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_020736485/) |
| *Halobacterium salinarum* | DSM 670 | [DSMZ 372](https://bacdive.dsmz.de/strain/5910), [DSMZ 97](https://bacdive.dsmz.de/strain/5910) | [GCA_059569115](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_059569115/) |
| *Halobacterium salinarum* | DSM 671 | [DSMZ 372](https://bacdive.dsmz.de/strain/5911), [DSMZ 97](https://bacdive.dsmz.de/strain/5911) | [GCA_000069025](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000069025/) |
| *Halobacterium salinarum* | DSM 3754 | [DSMZ 372](https://bacdive.dsmz.de/strain/5912) | [GCA_008124605.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_008124605.1/) |
| *Halobacterium salinarum* | DSM 21899 | [DSMZ 372](https://bacdive.dsmz.de/strain/24073) | Unresolved |
| *Halobacterium salinarum* | DSM 22414 | [DSMZ 372](https://bacdive.dsmz.de/strain/23038), [DSMZ 97](https://bacdive.dsmz.de/strain/23038) | Unresolved |
| *Halococcus morrhuae* | DSM 1307 | [DSMZ 372 with Oxoid yeast extract for DSM 1307](https://bacdive.dsmz.de/strain/5916) | [GCA_052043925](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_052043925/) |
| *Halococcus morrhuae* | DSM 1308 | [DSMZ 372](https://bacdive.dsmz.de/strain/5917), [DSMZ 97](https://bacdive.dsmz.de/strain/5917) | Unresolved |
| *Halococcus morrhuae* | DSM 1309 | [DSMZ 372](https://bacdive.dsmz.de/strain/5918), [DSMZ 97](https://bacdive.dsmz.de/strain/5918) | Unresolved |
| *Halococcus morrhuae* | DSM 1310 | [DSMZ 372](https://bacdive.dsmz.de/strain/5919), [DSMZ 97](https://bacdive.dsmz.de/strain/5919) | Unresolved |
| *Halococcus saccharolyticus* | DSM 5350 | [DSMZ 372](https://bacdive.dsmz.de/strain/5923) | [GCA_000336915](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336915/) |
| *Halococcus salifodinae* | DSM 8989 | [DSMZ 372](https://bacdive.dsmz.de/strain/5924) | [GCA_052043865](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_052043865/) |
| *Halococcus salifodinae* | DSM 13045 | [DSMZ 372](https://bacdive.dsmz.de/strain/5925) | Unresolved |
| *Halococcus salifodinae* | DSM 13046 | [DSMZ 372](https://bacdive.dsmz.de/strain/5926) | Unresolved |
| *Halococcus salifodinae* | DSM 13070 | [DSMZ 372](https://bacdive.dsmz.de/strain/5927) | Unresolved |
| *Halococcus salifodinae* | DSM 13071 | [DSMZ 372](https://bacdive.dsmz.de/strain/5928) | Unresolved |
| *Haloferax denitrificans* | DSM 4425 | [DSMZ 372](https://bacdive.dsmz.de/strain/5930) | [GCA_000337795](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337795/) |
| *Haloferax elongans* | DSM 27209 | [DSMZ 372](https://bacdive.dsmz.de/strain/24080) | [GCA_000336755](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336755/) |
| *Haloferax gibbonsii* | DSM 4427 | [DSMZ 372](https://bacdive.dsmz.de/strain/5931) | [GCA_000336775](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336775/) |
| *Haloferax larsenii* | DSM 27190 | [DSMZ 372](https://bacdive.dsmz.de/strain/24077) | [GCA_000336955](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336955/) |
| *Haloferax lucentense* | DSM 14919 | [DSMZ 372](https://bacdive.dsmz.de/strain/5935) | [GCA_000336795](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336795/) |
| *Haloferax mediterranei* | DSM 1411 | [DSMZ 372](https://bacdive.dsmz.de/strain/5932) | [GCA_005406325.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_005406325.1/) |
| *Haloferax mucosum* | DSM 27191 | [DSMZ 372](https://bacdive.dsmz.de/strain/24081) | [GCA_000337815](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337815/) |
| *Haloferax namakaokahaiae* | DSM 29988 | [DSMZ 372](https://bacdive.dsmz.de/strain/132502) | [GCA_042663225](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_042663225/) |
| *Haloferax prahovense* | DSM 18310 | [DSMZ 372](https://bacdive.dsmz.de/strain/5937) | [GCA_000336815](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336815/) |
| *Haloferax sulfurifontis* | DSM 116515 | [DSMZ 372](https://bacdive.dsmz.de/strain/175113) | Unresolved |
| *Haloferax volcanii* | DSM 3757 | [DSMZ 372](https://bacdive.dsmz.de/strain/5933), [DSMZ 97](https://bacdive.dsmz.de/strain/5933) | [GCA_000025685.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000025685.1/) |
| *Haloferax volcanii* | DSM 5716 | [DSMZ 372](https://bacdive.dsmz.de/strain/5934) | Unresolved |
| *Haloferax volcanii* | DSM 27206 | [DSMZ 372](https://bacdive.dsmz.de/strain/24079) | [GCA_030535215](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_030535215/) |
| *Halogeometricum borinquense* | DSM 11551 | [DSMZ 372](https://bacdive.dsmz.de/strain/5873) | [GCA_000172995](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000172995/) |
| *Halomicrobium mukohataei* | DSM 12286 | [DSMZ 372](https://bacdive.dsmz.de/strain/5874) | [GCA_000023965](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000023965/) |
| *Halopiger aswanensis* | DSM 13151 | [DSMZ 372](https://bacdive.dsmz.de/strain/5974) | [GCA_003610195](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_003610195/) |
| *Halorhabdus rudnickae* | DSM 29498 | [DSMZ 372](https://bacdive.dsmz.de/strain/140165) | Unresolved |
| *Halorhabdus rudnickae* | DSM 29499 | [DSMZ 372](https://bacdive.dsmz.de/strain/132981) | Unresolved |
| *Halorhabdus tiamatea* | DSM 18392 | [Anaerobic DSMZ 372 for DSM 18392](https://bacdive.dsmz.de/strain/5882) | [GCA_000470655](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000470655/) |
| *Halorubrum aidingense* | DSM 23496 | [DSMZ 372](https://bacdive.dsmz.de/strain/5952) | [GCA_000336995](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000336995/) |
| *Halorubrum coriense* | DSM 10284 | [DSMZ 372](https://bacdive.dsmz.de/strain/5944) | [GCA_000337035](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337035/) |
| *Halorubrum distributum* | DSM 23453 | [DSMZ 372](https://bacdive.dsmz.de/strain/5946) | [GCA_000337435](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337435/) |
| *Halorubrum distributum* | DSM 23454 | [DSMZ 372](https://bacdive.dsmz.de/strain/5954) | [GCA_000337015](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337015/) |
| *Halorubrum distributum* | DSM 23497 | [DSMZ 372](https://bacdive.dsmz.de/strain/5957) | [GCA_000337395](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337395/) |
| *Halorubrum ezzemoulense* | DSM 11365 | [DSMZ 372](https://bacdive.dsmz.de/strain/23047) | Unresolved |
| *Halorubrum ezzemoulense* | DSM 17463 | [DSMZ 372](https://bacdive.dsmz.de/strain/5947) | [GCA_000421805](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000421805/) |
| *Halorubrum lacusprofundi* | DSM 5036 | [DSMZ 589](https://bacdive.dsmz.de/strain/5940) | [GCA_000022205](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000022205/) |
| *Halorubrum lacusprofundi* | DSM 5037 | [DSMZ 589](https://bacdive.dsmz.de/strain/5941) | Unresolved |
| *Halorubrum lipolyticum* | DSM 21995 | [DSMZ 372](https://bacdive.dsmz.de/strain/5951) | [GCA_000337375](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337375/) |
| *Halorubrum saccharovorum* | DSM 1137 | [DSMZ 372](https://bacdive.dsmz.de/strain/5938), [DSMZ 97](https://bacdive.dsmz.de/strain/5938) | [GCA_000337915.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337915.1/) |
| *Halorubrum sfaxense* | DSM 23331 | [DSMZ 372](https://bacdive.dsmz.de/strain/131574) | Unresolved |
| *Halorubrum sodomense* | DSM 3755 | [Static DSMZ 372 for DSM 3755](https://bacdive.dsmz.de/strain/5939) | [GCA_900111935](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900111935/) |
| *Halorubrum tebenquichense* | DSM 14210 | [DSMZ 372](https://bacdive.dsmz.de/strain/5945) | [GCA_000337415](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337415/) |
| *Halorubrum trapanicum* | DSM 12287 | [DSMZ 372](https://bacdive.dsmz.de/strain/5942) | [GCA_017873555](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_017873555/) |
| *Halorubrum xinjiangense* | DSM 21996 | [DSMZ 372](https://bacdive.dsmz.de/strain/5949) | [GCA_900102375](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900102375/) |
| *Halostagnicola kamekurae* | DSM 22427 | [DSMZ 372](https://bacdive.dsmz.de/strain/5970) | [GCA_900116205](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900116205/) |
| *Kluyveromyces lactis* | DSM 3795 | [DSMZ 393](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3795) | Unresolved |
| *Kluyveromyces lactis* | DSM 4394 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4394) | [GCA_030564225.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_030564225.1/) |
| *Kluyveromyces lactis* | DSM 4909 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4909) | Unresolved |
| *Kluyveromyces lactis* | DSM 70793 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70793) | Unresolved |
| *Kluyveromyces lactis* | DSM 70800 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70800) | Unresolved |
| *Kluyveromyces lactis* | DSM 70807 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70807) | Unresolved |
| *Kluyveromyces lactis* | JCM 5219 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%205219), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%205219) | Unresolved |
| *Kluyveromyces lactis* | JCM 9563 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%209563), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%209563) | Unresolved |
| *Kluyveromyces lactis var. lactis* | DSM 70799 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70799), [JCM 25](https://mediadive.dsmz.de/strains/view/DSM%2070799), [JCM 30](https://mediadive.dsmz.de/strains/view/DSM%2070799) | [GCA_000002515.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000002515.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | DSM 2601 | [DSMZ 11](https://bacdive.dsmz.de/strain/6493) | [GCA_001888655.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001888655.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | DSM 20174 | [DSMZ 11](https://bacdive.dsmz.de/strain/6629) | [GCA_014131735.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014131735.1/) |
| *Lactiplantibacillus plantarum subsp. plantarum* | DSM 20205 | [DSMZ 11](https://bacdive.dsmz.de/strain/6499) | [GCA_002749655.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002749655.1/) |
| *Marvania coccoides* | CCAP 251/1B | [CCAP EG:JM](https://www.ccap.ac.uk/catalogue/strain-251-1b) | [GCA_963854735.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_963854735.1/) |
| *Natrialba aegyptia* | DSM 13077 | [DSMZ 372](https://bacdive.dsmz.de/strain/5963), [DSMZ 97](https://bacdive.dsmz.de/strain/5963) | [GCA_000337535.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337535.1/) |
| *Natrialba asiatica* | DSM 12278 | [DSMZ 372](https://bacdive.dsmz.de/strain/5961) | [GCA_000337555](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337555/) |
| *Natrialba taiwanensis* | DSM 12281 | [DSMZ 372](https://bacdive.dsmz.de/strain/5962) | [GCA_000337595](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337595/) |
| *Natrinema hispanicum* | DSM 18328 | [DSMZ 372](https://bacdive.dsmz.de/strain/5886) | [GCA_004217335](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_004217335/) |
| *Natrinema pallidum* | DSM 3751 | [DSMZ 372](https://bacdive.dsmz.de/strain/5889), [DSMZ 97](https://bacdive.dsmz.de/strain/5889) | [GCA_000337615.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337615.1/) |
| *Natrinema pallidum* | DSM 15623 | [DSMZ 372](https://bacdive.dsmz.de/strain/5890), [DSMZ 1160](https://bacdive.dsmz.de/strain/5890) | Unresolved |
| *Natrinema pellirubrum* | DSM 15624 | [DSMZ 372](https://bacdive.dsmz.de/strain/5891), [DSMZ 1160](https://bacdive.dsmz.de/strain/5891) | [GCA_000230735](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000230735/) |
| *Natrinema salaciae* | DSM 25054 | [DSMZ 372](https://bacdive.dsmz.de/strain/5894) | Unresolved |
| *Natrinema salaciae* | DSM 25055 | [DSMZ 372](https://bacdive.dsmz.de/strain/5895) | [GCA_900110865](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900110865/) |
| *Natrinema thermotolerans* | DSM 11552 | [DSMZ 372](https://bacdive.dsmz.de/strain/5884) | [GCA_000337115](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337115/) |
| *Natrinema versiforme* | DSM 16034 | [DSMZ 372](https://bacdive.dsmz.de/strain/5892) | [GCA_000337195](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000337195/) |
| *Natronobacterium haloterrestre* | DSM 13078 | [DSMZ 372](https://bacdive.dsmz.de/strain/5872) | [GCA_900112205](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900112205/) |
| *Saccharomyces cerevisiae* | DSM 1333 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-1333) | [GCA_007556415.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_007556415.1/) |
| *Saccharomyces cerevisiae* | DSM 1334 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-1334) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 1848 | [DSMZ 129 at pH 5](https://www.dsmz.de/collection/catalogue/details/culture/DSM-1848), [DSMZ 186 at pH 5](https://www.dsmz.de/collection/catalogue/details/culture/DSM-1848) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 2155 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-2155) | [GCA_947343155.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_947343155.1/) |
| *Saccharomyces cerevisiae* | DSM 3797 | [DSMZ 393](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3797) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 3798 | [DSMZ 393](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3798) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 3799 | [DSMZ 393](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3799) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 3820 | [DSMZ 393](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3820) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 4266 | [DSMZ 186 at pH 5](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) | [GCA_000766535.2](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000766535.2/) |
| *Saccharomyces cerevisiae* | DSM 4267 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4267) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 11285 | [DSMZ 129](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11285), [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11285) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 27351 | [DSMZ 129](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27351), [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27351) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70416 | [DSMZ 393](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70416) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70449 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449), [JCM 25](https://mediadive.dsmz.de/strains/view/DSM%2070449), [JCM 30](https://mediadive.dsmz.de/strains/view/DSM%2070449) | [GCA_900178425.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900178425.1/) |
| *Saccharomyces cerevisiae* | DSM 70451 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70451) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70452 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70452) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70453 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70453) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70454 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70454) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70455 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70455) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70456 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70456) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70457 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70457) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70458 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70458) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70459 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70459) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70460 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70460) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70461 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70461) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70462 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70462) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70463 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70463) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70464 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70464) | [GCA_947343375.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_947343375.1/) |
| *Saccharomyces cerevisiae* | DSM 70465 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70465) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70466 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70466) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70467 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70467) | [GCA_947344295.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_947344295.1/) |
| *Saccharomyces cerevisiae* | DSM 70468 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70468) | [GCA_947344425.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_947344425.1/) |
| *Saccharomyces cerevisiae* | DSM 70469 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70469) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70471 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70471) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70478 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70478), [JCM 25](https://mediadive.dsmz.de/strains/view/DSM%2070478), [JCM 30](https://mediadive.dsmz.de/strains/view/DSM%2070478) | [GCA_947344605.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_947344605.1/) |
| *Saccharomyces cerevisiae* | DSM 70487 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70487) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70509 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70509) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70514 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70514) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70523 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70523) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70868 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70868) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 70869 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70869) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 107176 | [DSMZ 129](https://www.dsmz.de/collection/catalogue/details/culture/DSM-107176), [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-107176) | Unresolved |
| *Saccharomyces cerevisiae* | DSM 107177 | [DSMZ 129 at pH 6](https://www.dsmz.de/collection/catalogue/details/culture/DSM-107177), [DSMZ 186 at pH 6](https://www.dsmz.de/collection/catalogue/details/culture/DSM-107177) | Unresolved |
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
| *Saccharomyces paradoxus* | DSM 6579 | [DSMZ 129](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6579), [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6579) | [GCF_002079055.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_002079055.1/) |
| *Saccharomyces paradoxus* | DSM 70470 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70470) | Unresolved |
| *Saccharomyces paradoxus* | JCM 10612 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2010612), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2010612) | Unresolved |
| *Saccharomyces paradoxus* | JCM 10613 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2010613), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2010613) | Unresolved |
| *Saccharomyces paradoxus* | JCM 10614 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2010614), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2010614) | Unresolved |
| *Saccharomyces paradoxus* | JCM 10615 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2010615), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2010615) | Unresolved |
| *Saccharomyces paradoxus* | JCM 10616 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%2010616), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%2010616) | Unresolved |
| *Saccharomyces pastorianus* | DSM 2548 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-2548) | Unresolved |
| *Saccharomyces pastorianus* | DSM 6580 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6580) | [GCA_013181335.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_013181335.1/) |
| *Saccharomyces pastorianus* | DSM 6581 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6581) | [GCA_013183815.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_013183815.1/) |
| *Saccharomyces pastorianus* | JCM 7256 | [JCM 25](https://mediadive.dsmz.de/strains/view/JCM%207256), [JCM 30](https://mediadive.dsmz.de/strains/view/JCM%207256) | [GCA_056824455.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_056824455.1/) |
| *Saccharomyces uvarum* | DSM 70547 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70547) | Unresolved |
| *Saccharomyces x bayanus* | DSM 70412 | [DSMZ 186](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70412), [JCM 25](https://mediadive.dsmz.de/strains/view/DSM%2070412), [JCM 30](https://mediadive.dsmz.de/strains/view/DSM%2070412) | [GCA_013180695.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_013180695.1/) |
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

- The [DSM 27209 caution](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27209) concerns direct recovery of preserved material. I retained that qualification with the positive growth row and did not classify the medium as a failure.

- The [strain entry for DSM 1307](https://www.dsmz.de/collection/catalogue/details/culture/DSM-1307) reports different outcomes by yeast extract supplier. I scoped the [positive result](https://bacdive.dsmz.de/strain/5916) to its documented variant and retained the explicit negative observation in that variant’s evidence. This contributes one pair. [DSM 3755](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3755) and [DSM 18392](https://www.dsmz.de/collection/catalogue/details/culture/DSM-18392) have separate restrictions for agitation and atmosphere. None of the three contributes an unrestricted parent edge.
- [DSMZ 589](https://mediadive.dsmz.de/rest/medium/589) and [CultureMech:001716](data/normalized_yaml/archaea/halobacterium_lacusprofundii_medium.yaml) match on the eight non-water ingredients, the three stock components and the stock addition. The normalized record assigns a mass concentration to water where the source gives a volume. I left the formulation unchanged. Both [DSM 5036](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5036) and [DSM 5037](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5037) qualify by the medium identifier. The first specifies one water option and the second explicitly covers both.
- I verified [DSM 15623](https://bacdive.dsmz.de/strain/5890) and [DSM 15624](https://bacdive.dsmz.de/strain/5891) on 372 and 1160 separately. All nine non-water entries in [DSMZ 1160](https://mediadive.dsmz.de/rest/medium/1160) match the normalized formulation. The bacterial directory placement of 1160 does not determine the organism.
- For [DSM 14919](https://bacdive.dsmz.de/strain/5935), the collection heading uses *Haloferax lucentense*. The same page lists *Haloferax volcanii* as a synonym and gives DSM 14919 on the linked genome record. I preserved the catalogue name and the distinct strain taxon label. BacDive also explicitly maps the older *Haloterrigena* names of [DSM 18328](https://bacdive.dsmz.de/strain/5886) and [DSM 11552](https://bacdive.dsmz.de/strain/5884) to *Natrinema*. The [DSM 23331 entry](https://www.dsmz.de/collection/catalogue/details/culture/DSM-23331) marks it as a proposed type strain. The [BacDive record](https://bacdive.dsmz.de/strain/131574) supplies the matching species taxon.
- [BacDive 5872](https://bacdive.dsmz.de/strain/5872) explicitly lists *Halobiforma haloterrestris*, the [DSMZ catalogue name](https://www.dsmz.de/collection/catalogue/details/culture/DSM-13078), as a synonym of *Natronobacterium haloterrestre* DSM 13078.
- For [DSM 669](https://bacdive.dsmz.de/strain/5909) I used the complete assembly for NRC 34001, an alias in both [DSMZ](https://www.dsmz.de/collection/catalogue/details/culture/DSM-669) and BacDive. The [DSM 671 genome row](https://bacdive.dsmz.de/strain/5911) identifies R1 and DSM 671 together. For [DSM 8989](https://bacdive.dsmz.de/strain/5924) I selected the complete assembly with the exact DSM number. Multiple assemblies do not increase the growth count.

- Of 38 *S. cerevisiae* listings on each JCM medium, I accepted 35 JCM numbers plus [DSM 70449](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70449) (JCM 7255, CBS 1171) and [DSM 70478](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70478) (JCM 2220, CBS 400, NCYC 91). The assembly for NCYC 91 now identifies DSM 70478 across all three records. The strain counts consolidate verified aliases and do not imply genetic independence.
- [JCM 22014](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=22014) lists DSM 70799 and NRRL Y-1140. [JCM 7258](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=7258) lists DSM 70412 and CBS 380. [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=4931&mode=Info) identifies DSM 70412 as type material of *Saccharomyces x bayanus*. I retained the DSM designations across all three records and preserved the hybrid marker in the canonical name. [JCM 7256](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=7256) lists CBS 1513.
- The [DSM 70547 catalogue heading](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70547) uses *S. bayanus*. Its strain history calls it the type of *S. uvarum*. [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=230603&mode=Info) confirms both DSM 70547 and CBS 395 as type material. I used *S. uvarum*. None of the 39 *S. uvarum* or 8 *S. x bayanus* assembly reports I checked had a matching collection number in the strain, isolate or voucher fields.
- [DSM 1848](https://www.dsmz.de/collection/catalogue/details/culture/DSM-1848) and [DSM 107177](https://www.dsmz.de/collection/catalogue/details/culture/DSM-107177) have explicit pH qualifications in their summaries on both 129 and 186. I reused the existing 186 variant for DSM 1848, added three pH variants and scoped all four observations. No restriction was transferred between strains.

- [DSM 15987](https://www.dsmz.de/collection/catalogue/details/culture/DSM-15987) is limited to a liquid, static variant of 372. [DSM 11927](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11927) is limited to a static variant. Each target links to its variant. Neither adds a positive assertion on the unrestricted parent.
- The entries preserve poor growth on agar for DSM 3752 and the supplier qualifications for DSM 670, DSM 12286, DSM 21995, DSM 29988, DSM 3754, DSM 1411 and DSM 11927.
- DSM 1308 is pinned by its full name and collection number. The NCBI Datasets query for taxon 2250 returned 4 assembly records, all for DSM 1307. None was transferred. Species-level taxonomy terms remain species-level where strain terms were unavailable.
- The seven *Thermococcus* observations on 760 are restricted to five pH variants. Following the [culture type rule](scripts/curate_organism_culture_type.py), I removed the parent culture type I had set in this pass. All seven targets remain scoped to their variants. DSMZ 514 is a component of 760. I counted no additional growth on 514. For [DSM 27149](https://www.dsmz.de/collection/catalogue/details/culture/DSM-27149), the catalogues quote the organism name and the taxon label follows NCBI.
- [DSM 11906](https://www.dsmz.de/collection/catalogue/details/culture/DSM-11906) has no assigned assembly because the taxon query for 71280 returned an empty object. For [DSM 10152](https://www.dsmz.de/collection/catalogue/details/culture/DSM-10152), [GCA_900012635.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900012635.1/) identifies isolate 1. I could not establish that this was GC 74. Both pairs qualify by strain.
- The [DSM 28542 catalogue](https://www.dsmz.de/collection/catalogue/details/culture/DSM-28542) ties *Spiribacter curvatus* to UAH-SP71. For *Lactiplantibacillus plantarum* subsp. *plantarum*, I checked each DSM number separately. The assembly for [DSM 20205](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20205) names ATCC 8014. The other two assemblies name their DSM strains directly.
- I checked 1,952 assembly reports from NCBI Datasets across six yeast taxa, comparing explicit strain and BioSample designations. I recorded one representative assembly per verified designation, retaining existing matches. A second assembly of the same strain never adds a growth observation. The aliases used in this review follow below. The linked assembly and strain pages are in the table above.

| Collection designation | Verified assembly alias |
| --- | --- |
| DSM 1333 | NRRL Y-567 |
| DSM 2155 | NCYC 79 |
| DSM 4266 | X 2180-1A |
| DSM 6579 | CBS 432 |
| DSM 6580 | CBS 1538 |
| DSM 6581 | CBS 1503 |
| DSM 70412 | CBS 380 |
| DSM 70464 | NCYC 1414 |
| DSM 70467 | NCYC 1413 |
| DSM 70468 | NCYC 1415 |
| DSM 70478 | NCYC 91 |
| DSM 70799 | NRRL Y-1140 |
| JCM 7256 | CBS 1513 |

[DSM 4266](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4266) is restricted to its documented pH variant. The assembly specifies X2180-1A directly. I did not transfer the genome of its parent S288C.

- For CCAP 251/1B, [Table 1 and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11833223/) identify the primary assembly GCA_963854735.1 and sequencing sample SAMEA12753646. [BioSamples](https://www.ebi.ac.uk/biosamples/samples/SAMEA12753646) identifies that sample as derived from [SAMEA12753552](https://www.ebi.ac.uk/biosamples/samples/SAMEA12753552), the voucher in the [assembly report](https://api.ncbi.nlm.nih.gov/datasets/v2/genome/accession/GCA_963854735.1/dataset_report). Both list CCAP251/1B and specimen Ox800021. I counted the strain once and omitted the alternate haplotype.
- For the PPY strains, NCBI Datasets returned only SB210 or SB210-E for *Tetrahymena thermophila* and no assembly reports for *T. pyriformis* or *T. vorax*. I could not verify an exact genome match for any of these strains.

## REVIEW and rejections

The 7 PubMed proposals contain 0 REVIEW candidates. I held 32 other strain–medium leads for review. These comprise 18 DSMZ, 4 UTEX, 4 CCAP, 4 JCM and 2 paper-based matches.

- [DSM 115343](https://www.dsmz.de/collection/catalogue/details/culture/DSM-115343) redirected to a search page. I held both indexed links, 129 and 186. A missing catalogue entry cannot establish a negative result.
- The *S. bayanus* listings for [DSM 70411](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70411), [DSM 70508](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70508) and [DSM 70511](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70511) on 186 and [JCM 21976](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=21976) on 25 and 30 need accession-specific taxonomy review. The NCBI name query failed for the unmarked name. I did not transfer either type-strain identification to these four designations.

- [MediaDive for DSM 5036](https://mediadive.dsmz.de/strains/view/DSM%205036) marks growth on 372 with a cross. [BacDive](https://bacdive.dsmz.de/strain/5940) marks it positive. For [DSM 5037](https://bacdive.dsmz.de/strain/5941), BacDive and [MediaDive](https://mediadive.dsmz.de/strains/view/DSM%205037) report growth on 372. The DSMZ cultivation entries for both strains list only 589. I held both 372 leads and assigned neither a negative result.
- [DSM 5511](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5511) has conflicting genus labels within the catalogue entry. [MediaDive](https://mediadive.dsmz.de/strains/view/DSM%205511) uses *Haloterrigena turkmenica* on 372. The DSMZ name field uses *Kribbella turkmenica*. I left the identity unresolved.
- [BacDive 5909](https://bacdive.dsmz.de/strain/5909) marks DSM 669 positive on both 97 and 372. The [DSMZ entry](https://www.dsmz.de/collection/catalogue/details/culture/DSM-669) currently lists only 372. I counted 372 and held 97. An omission is not evidence of failed growth.
- DSMZ 97 with DSM 1411, DSM 11927 or DSM 3754 remains in REVIEW. MediaDive lists these strains, but their current DSMZ catalogue entries list only 372. BacDive also omits 97 for DSM 1411. An omitted listing does not establish failure to grow.
- DSM 1308, [DSM 1309](https://bacdive.dsmz.de/strain/5918) and [DSM 1310](https://bacdive.dsmz.de/strain/5919) on DSMZ 146 remain in REVIEW. The [collection table](https://mediadive.dsmz.de/strains/medium/146) supports all three. The local [record](data/normalized_yaml/archaea/halococcus_medium.yaml) carries component stock amounts as if they were final, whereas the [source](https://mediadive.dsmz.de/rest/medium/146) separates three stocks. I left this discrepancy for formulation review.
- UTEX returned HTTP 429 on the strain and medium pages. I stopped retrieval. The indexed leads for *Chlamydomonas reinhardtii* were [LB 2607](https://utex.org/products/utex-lb-2607) and [LB 2608](https://utex.org/products/utex-lb-2608) on [Modified Bold 3N](data/normalized_yaml/algae/Modified_Bolds_3N_Medium.yaml), plus [2247](https://utex.org/products/utex-2247) and [B 2246](https://utex.org/products/utex-b-2246) on [P49](data/normalized_yaml/algae/P49_Medium.yaml). No verified source cache was obtained for these claims. The P49 leads also describe agar slants, requiring a variant of the liquid parent if confirmed.
- [*Dunaliella acidophila* CCAP 19/35](https://www.ccap.ac.uk/catalogue/strain-19-35) has a catalogue entry for [AJS](data/normalized_yaml/algae/ajs.yaml). The accession specifies an ammonium requirement and a pH below the value in the [maintenance sheet](https://www.ccap.ac.uk/wp-content/uploads/SM_Dunaliellaacidophila.pdf). The linked [AJS recipe](https://www.ccap.ac.uk/wp-content/uploads/MR_AJS.pdf) includes nitrate stocks. The [paper](https://www.nature.com/articles/srep10036) used the acid substitution already recorded as a variant. I could not establish that the catalogue used that variant or the unchanged parent. I held this as one lead.
- CCAP [1630/1C](https://www.ccap.ac.uk/catalogue/strain-1630-1c), [1630/1S](https://www.ccap.ac.uk/catalogue/strain-1630-1s) and [1630/2](https://www.ccap.ac.uk/catalogue/strain-1630-2) list PPY but point to the legacy `/media/documents/PPY.pdf` path. The HTTPS check returned 404. I left these out because I could not confirm the linked version.
- [DSM 11906](https://bacdive.dsmz.de/strain/16870) and [DSM 10322](https://bacdive.dsmz.de/strain/16867) on [DSMZ 926](data/normalized_yaml/archaea/alkaliphilic_thermococcus_medium.yaml) are BacDive positives. Their current DSMZ entries specify 760, with 514 listed only as a component. I did not resolve this difference.
- [DSM 10152](https://bacdive.dsmz.de/strain/16866) has support for 766. In the [local record](data/normalized_yaml/archaea/thermococcus_chitinophagus_medium.yaml), 19 ingredients unique to two constituent stocks match their stock amounts instead of their contributions to the final medium. The [source](https://mediadive.dsmz.de/rest/medium/766) separates those stocks from the main recipe. The formulation needs review. I did not count the constituent media as growth observations.
- DSM 70424 appears on the two JCM medium tables. I could not corroborate a JCM accession in its [DSMZ alias list](https://www.dsmz.de/collection/catalogue/details/culture/DSM-70424). I held both leads to avoid a possible duplicate.
- *Saccharomyces cerevisiae* CBS 8066 has explicit glucose and ethanol control observations in [Verduyn et al. (1992)](https://doi.org/10.1002/yea.320080703). I inspected the [TU Delft copy](https://repository.tudelft.nl/file/File_025a63db-3c03-4a9d-b18c-d37a795e6cad), printed p. 502 and Table 3 on p. 510. The printed molybdate formula and the database dose remain unreconciled in [MediaDB 397](data/normalized_yaml/fungal/yeast_mineral_medium_10_g_l_glucose.yaml) and [398](data/normalized_yaml/fungal/yeast_mineral_medium_7_5_g_l_ethanol.yaml). I left both matches in review and did not transfer the benzoate treatments to the basal recipes.

### Other rejected leads

- [Emami et al.](https://www.nature.com/articles/srep10036) report *Chlorella vulgaris* CCAP 211/63 on Jaworski’s medium. The paper does not pin the formulation to [CCAP JM](data/normalized_yaml/algae/jm.yaml) or supply a complete recipe. The [strain catalogue](https://www.ccap.ac.uk/catalogue/strain-211-63) lists EG:JM and cryopreservation. I excluded the JM match.
- [CCAP 19/27](https://www.ccap.ac.uk/catalogue/strain-19-27), [19/7A](https://www.ccap.ac.uk/catalogue/strain-19-7A) and [19/7C](https://www.ccap.ac.uk/catalogue/strain-19-7c) each list two alternatives, f/2 and f/2 Quad. The [paper’s time course](https://www.nature.com/articles/srep10036) specifically names f/2 for 19/27 and 19/7C, but does not give a source identifier or full concentrations to verify the [local formulation](data/normalized_yaml/algae/f_2.yaml). The paper and catalogue also differ on the species of 19/7C. I excluded all three catalogue matches.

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
| `just validate data/normalized_yaml/archaea/halobacterium_lacusprofundii_medium.yaml` | 4 |
| `just validate data/normalized_yaml/archaea/halobacterium_medium.yaml` | 24 |
| `just validate data/normalized_yaml/archaea/halobacteria_medium.yaml` | 93 |
| `just validate data/normalized_yaml/specialized/marine_thermococcus_medium.yaml` | 14 |
| `just validate data/normalized_yaml/specialized/spiribacter_medium_830_12_marine_salts.yaml` | 1 |
| `just validate data/normalized_yaml/fungal/universal_medium_for_yeasts_ym.yaml` | 53 |
| `just validate data/normalized_yaml/bacterial/payne_seghal_gibbons_medium.yaml` | 11 |
| `just validate data/normalized_yaml/bacterial/mrs_medium.yaml` | 13 |
| `just validate data/normalized_yaml/algae/eg_jm.yaml` | 2 |
| `just validate data/normalized_yaml/algae/ppy.yaml` | 7 |
| `just validate data/normalized_yaml/bacterial/ym_agar.yaml` | 53 |
| `just validate data/normalized_yaml/bacterial/potato_dextrose_agar.yaml` | 47 |
| `just validate data/normalized_yaml/bacterial/ypd_medium.yaml` | 10 |
| `just validate data/normalized_yaml/fungal/potato_dextrose_agar.yaml` | 15 |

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
| Additional yeast checks on 129, 186, 393, J25 and J30 | 1,405 | 311 | 1,033 | 61 |
| DSM 70547 after type-strain verification | 1,406 | 311 | 1,034 | 61 |
| First collection-only additions on 97 and 372 | 1,428 | 311 | 1,056 | 61 |
| Collection additions on 372, 589 and 1160 | 1,480 | 311 | 1,108 | 61 |
| Supplier-specific DSM 1307 variant | 1,482 | 311 | 1,110 | 61 |

**The 290 new MISSING_REFERENCE rows are all catalogue URLs.** They comprise 94 MediaDive, 98 BacDive, 90 DSMZ catalogue and 8 CCAP excerpts. The [growth validator](scripts/validate_evidence_references.py) recognizes PMID and DOI syntax only. Its exit status cannot certify these URL snippets. I left the validator and baseline intact.

- `.venv/bin/python .temp/audit_all.py` through `a97d7458d9`, `.venv/bin/python .temp/food_audit.py` through `c13ee01d39` and `.venv/bin/python .temp/collections/check.py` on the expanded set independently compared the edited records with the base revision and inventory. They verified the source medium numbers, collection designations, NCBI labels, assembly aliases, evidence and variant links. All 290 new excerpts matched literally in the content of 217 identifier-specific cache files. Of these excerpts, 274 support strain entries and 16 support variant definitions. The longest single excerpt was 15 words. The largest combined quotation was 22 words per URL. The TSV comparison preserved all 1,192 baseline rows and matched the new rows one-for-one by path, excerpt and URL. The verification scripts and caches are private worktree artifacts.
- `uv run python -m pytest -o addopts='' tests/test_organism_culture_type.py tests/test_kgx_variant_growth_scope.py -q` passed all 25 tests. The independent audit also called the export function on every added target. It produced 246 parent edges and suppressed all 17 variant-scoped edges. I checked the edge function directly. Koza was unavailable for a full KGX export.
- `.venv/bin/python .temp/collections/audit_report.py` matched the 191 strain rows to all 263 observations in the YAML, including the supporting links, variant assignments and assemblies. It also checked the local record links and per-record validation totals.
- `just validate-strict --workers 3 --quiet --out .temp/verify/strict-collections-final.tsv` checked 15,915 files with zero schema errors. `just assign-ids-check` and `just check-id-catalog` passed during the collection follow-up. `just validate-products` initially reported a missing SSSOM product. After `just generate-sssom`, it passed with 91 non-blocking warnings. The collection-only recheck reproduced that result. Generated products are excluded from this branch.
- Both merge checks exited 1. `just verify-merges` found 1,246 name conflicts and 3,286 fingerprint issues in the unchanged merge files. `just audit-merge-freshness --list` compared 6,325 tracked records with 10,786 freshly derived records. Of 15,062 differences, 2,049 changed, 4,276 appeared only in tracked output and 8,737 appeared only in regenerated output. Both checks failed before this collection-only continuation. The runs after the 44-pair batch and after the final supplier-specific observation reproduced all the earlier counts. I left tracked merge files untouched. The independent check `.venv/bin/python .temp/food_fingerprints.py` compared all 14 edited records with the base and the revision before the DSM 70547 addition. Ingredients, solutions and formulation fingerprints were identical at each comparison.
- `git diff --check 3d84470ad9` passed. Shared-library lookups did not yield a verified copy. I stopped the pending Emami et al. PDF lookup after five minutes and consulted the publisher’s text and CCAP listings directly. I kept the evidence caches in this worktree and did not publish a separate library copy. During the collection-only continuation I used no new paper sources.

### Rechecking catalogue evidence offline

I ran `.venv/bin/python .temp/collections/sources.py` on the final records. For each unique pair I checked the collection number and medium together on the cited page. This yielded 94 positive MediaDive growth indicators, 98 BacDive rows marked positive, 63 DSMZ cultivation listings and 8 CCAP maintenance statements. A further 11 strain excerpts qualify those observations without adding pairs. The two yeast naming exceptions are documented above with their type-material links.

The following narrower check can be rerun at the repository root with this branch checked out and the original URL caches present. It reads only local files. It verifies the source identifier and literal wording, leaving interpretation of the catalogue fields to the reviewer. Expected output is 14 records, 274 organism excerpts, 16 variant excerpts, 217 distinct URLs and at most 22 quoted words per URL. The private caches are excluded from Git.

```bash
.venv/bin/python - <<'PY'
from collections import Counter
from pathlib import Path
from subprocess import check_output
import yaml
from linkml_reference_validator.cli.shared import load_validation_config
from linkml_reference_validator.etl.reference_fetcher import ReferenceFetcher

cache = ReferenceFetcher(load_validation_config(None))
words, excerpts = Counter(), Counter()
base = '3d84470ad9'
files = check_output(['git', 'diff', '--name-only', base, '--',
                      'data/normalized_yaml'], text=True).splitlines()
for path in files:
    before = yaml.safe_load(check_output(['git', 'show', f'{base}:{path}']))
    after = yaml.safe_load(Path(path).read_text())
    for key in ('target_organisms', 'variants'):
        assert not before.get(key)
        for row in after.get(key, []):
            assert row['evidence']
            for e in row['evidence']:
                ref, quote = 'url:' + e['reference'], e['snippet']
                header, body = cache.get_cache_path(ref).read_text().split('## Content\n', 1)
                assert 'reference_id: ' + ref in header.splitlines()
                assert e['supports'] == 'SUPPORT' and quote.strip() and quote in body
                words[ref] += len(quote.split())
                excerpts[key] += 1
print(len(files), dict(excerpts), len(words), max(words.values()))
PY
```

## Search limits

After the owner’s clarification I continued with collection sources only in the existing worktree. PubMed remains stopped. The interrupted PubMed search ended at bacterial offset 9607. No later offset was queried through PubMed. UTEX also remains stopped after HTTP 429. Unsearched records carry no implied result.
