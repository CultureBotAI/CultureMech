# Slice B growth evidence

**72 distinct strain–medium pairs were added to 61 normalized records.**
Of those, 63 pairs link to 58 distinct assemblies. The remaining nine
are identified by scientific names and collection deposits. Five pairs
are specific to inline variants. No quantitative growth measurements
were added.

All six batches containing media are complete. They covered 498 media
and 102 stock solutions. The 42 excluded batches are listed below.
All 61 edited records passed individual validation. All 77 new evidence
excerpts matched their cached sources. Two checks of the separate merged
layer failed. See [final checks](#final-record-and-product-checks).

The assigned interval is bacterial offsets 4800–9599, inclusive, at
`3d84470ad97751a3003a76ec968cbaa0ed969646`. The proposal script's
`iter_recipes(None, None, {'bacterial'}, 4800, 4800)` returned 4,800 files
in 48 batches of 100. The first file is `ird_marine_desulfovibrio_medium_3.yaml`
and the last is `mediadive_6154_Mail_sol_C30.yaml`.

## Evidence and scope

The catalogue sources account for 65 explicit MediaDive growth records,
four DSMZ catalogue observations and two BacDive observations. One further
pair comes from [PMID 25899502](https://pubmed.ncbi.nlm.nih.gov/25899502/).
For each MediaDive claim I checked the deposit, species and positive
growth flag in the response for the specific medium. The
[MediaDive API documentation](https://mediadive.dsmz.de/doc/index.html)
defines that flag as observed growth. Each strain–medium combination
is counted once, including when multiple sources agree.

Four observations are limited to strain-specific variants because DSMZ
flags modifications. Their exact differences remain unresolved. A fifth
observation is limited to a concentration variant. None of these five
establishes growth on the unmodified parent. Assembly links support
identity only. A missing assembly leaves the deposit as the strain
identifier.

## Which records can support growth claims

I loaded all 4,800 files in proposal order with PyYAML and applied
`scripts.record_kinds.is_solution_record` and `has_solution_shape` to the
actual mappings. This was a structural inventory, separate from literature review.

| Offsets | Media | Solutions |
| --- | ---: | ---: |
| 4800–4899 | 99 | 1 |
| 4900–4999 | 99 | 1 |
| 5000–5099 | 99 | 1 |
| 5100–5199 | 100 | 0 |
| 5200–5299 | 98 | 2 |
| 5300–5399 | 3 | 97 |
| 5400–9599 | 0 | 4,200 |
| Total | 498 | 4,302 |

Offsets 4808, 4921, 5011, 5249 and 5256 explicitly carry
`record_kind: SOLUTION`. All 4,297 files at 5303–9599 have solution
structure. A solution ID does not identify a complete growth medium.
The original offsets are preserved. The inventory does not count as a
PubMed search or a scientific assessment.

### Excluded batches

The owner excluded the 42 batches containing only solutions from
PubMed searches. Rechecking all normalized files in proposal order
confirmed that the following inclusive ranges cover 4,200 solutions
and zero media. The six retained batches contain 498 media and 102
solutions. No growth claim is assigned to a stock solution.

| Excluded offsets | Excluded offsets | Excluded offsets |
| --- | --- | --- |
| 5400–5499 | 5500–5599 | 5600–5699 |
| 5700–5799 | 5800–5899 | 5900–5999 |
| 6000–6099 | 6100–6199 | 6200–6299 |
| 6300–6399 | 6400–6499 | 6500–6599 |
| 6600–6699 | 6700–6799 | 6800–6899 |
| 6900–6999 | 7000–7099 | 7100–7199 |
| 7200–7299 | 7300–7399 | 7400–7499 |
| 7500–7599 | 7600–7699 | 7700–7799 |
| 7800–7899 | 7900–7999 | 8000–8099 |
| 8100–8199 | 8200–8299 | 8300–8399 |
| 8400–8499 | 8500–8599 | 8600–8699 |
| 8700–8799 | 8800–8899 | 8900–8999 |
| 9000–9099 | 9100–9199 | 9200–9299 |
| 9300–9399 | 9400–9499 | 9500–9599 |

## Batch results

| Reviewed offsets | Files | Empty | Candidates | Distinct PMIDs | SUPPORT | REVIEW | Pairs added | Records changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4800–4899 | 100 | 88 | 25 | 25 | 1 | 24 | 14 | 12 |
| 4900–4999 | 100 | 78 | 52 | 49 | 0 | 52 | 19 | 17 |
| 5000–5099 | 100 | 87 | 26 | 26 | 0 | 26 | 13 | 11 |
| 5100–5199 | 100 | 89 | 25 | 25 | 0 | 25 | 7 | 5 |
| 5200–5299 | 100 | 84 | 32 | 30 | 0 | 32 | 18 | 15 |
| 5300–5399 | 100 | 100 | 0 | 0 | 0 | 0 | 1 | 1 |
| Total | 600 | 526 | 160 | 152 | 1 | 159 | 72 | 61 |

Each proposal was checked against its normalized record path and ID.
`SUPPORT` and `REVIEW` are the original proposal classifications. The
total PMID count is deduplicated across batches. One proposal supported
an addition. All 159 remaining candidates were kept in review. These
classifications cover PubMed leads only. Independently verified
collection records account for the other 71 accepted pairs.

## Accepted observations

| Offset and record | Strain | Basis and limits |
| --- | --- | --- |
| 4800 · `CultureMech:007721` | *Maridesulfovibrio salinus* P1BSR, JCM 31065, DSM 101510 | [MediaDive J1117](https://mediadive.dsmz.de/rest/medium-strains/J1117) records positive growth. [JCM 31065](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=31065) confirms the deposit and medium. The TOGO record specifies JCM 1117 as its source. |
| 4801 · `CultureMech:002210` | *Balneicella halophila* KHALBd91, JCM 19909, DSM 28579 | [MediaDive J1026](https://mediadive.dsmz.de/rest/medium-strains/J1026) and [JCM 19909](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=19909) agree. The deposit identifies the organism despite the different genus in the medium name. |
| 4802 · `CultureMech:000834` | *Thermanaerothrix daxensis* GNS-1, DSM 23592 | [DSMZ 23592](https://www.dsmz.de/collection/catalogue/details/culture/DSM-23592) lists medium 1373 for this deposit. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001306145.1/) names strain GNS-1. |
| 4803 · `CultureMech:003273` | *Mesotoga infera* VNs100, JCM 18154, DSM 25546 | [MediaDive J926](https://mediadive.dsmz.de/rest/medium-strains/J926) and [JCM 18154](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=18154) support this record only. The linked parent was left untouched. |
| 4804 · `CultureMech:002218` | *Desulfogranum aggregans* SM40, JCM 19994, DSM 28693 | [MediaDive J1034](https://mediadive.dsmz.de/rest/medium-strains/J1034) records growth and [JCM 19994](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=19994) confirms the deposit, alias and medium. |
| 4809 · `CultureMech:006956` | *Streptomyces zagrosensis* HM 1154, DSM 42018 | [BacDive 16018](https://bacdive.dsmz.de/strain/16018), reference 21422, records growth and colony morphology on ISP 2 formulation 5265. The agar concentration differs from the parent. The claim is scoped to the new variant. The record at 4812 already links to 4809 as a source duplicate. |
| 4819 · `CultureMech:001681` | *S. zagrosensis* HM 1154, DSM 42018 | The same [BacDive record](https://bacdive.dsmz.de/strain/16018) marks growth on ISP 4, explicitly identified as DSM 547. Its strain aliases include CECT 8305, the strain named by [GCA_014203645.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_014203645.1/). |
| 4819 · `CultureMech:001681` | *Streptomyces polymachus* T258, KACC 18247, NBRC 110905 | [PMID 25899502](https://pubmed.ncbi.nlm.nih.gov/25899502/) reports growth on numbered ISP 4 and separately describes aerial spores there. [DSMZ](https://www.dsmz.de/microorganisms/medium/pdf/DSMZ_Medium547.pdf) identifies ISP 4 as medium 547. The abstract does not verify the normalized concentrations. [Taxon 1550619](https://ddbj.nig.ac.jp/tx_search/1550619?view=info) confirms the type deposits. The NCBI genome lookup returned an empty object, so the assembly remains unresolved. |
| 4825 · `CultureMech:002206` | *Lentibacillus amyloliquefaciens* LAM0015, JCM 19838 | [MediaDive J1022](https://mediadive.dsmz.de/rest/medium-strains/J1022) reports growth of [JCM 19838](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=19838). The current [GenBank assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001307805.2/) is version 2. |
| 4826 · `CultureMech:002230` | *Alkalicoccus urumqiensis* BZ-SZ-XJ18, DSM 29145 | [MediaDive J1046](https://mediadive.dsmz.de/rest/medium-strains/J1046) row 16106 reports positive growth. [JCM 30195](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=30195) confirms the alias. |
| 4826 · `CultureMech:002230` | *Alkalicoccus halolimnae* BZ-SZ-XJ29, DSM 29191 | [MediaDive J1046](https://mediadive.dsmz.de/rest/medium-strains/J1046) row 16122 reports positive growth. [BacDive 140264](https://bacdive.dsmz.de/strain/140264) confirms the strain designation and deposit. |
| 4886 · `CultureMech:000996` | *Kallotenue papyrolyticum* JKG1, DSM 26889 | [DSMZ 26889](https://www.dsmz.de/collection/catalogue/details/culture/DSM-26889) specifies medium 1525. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000526415.1/) identifies JKG1. |
| 4893 · `CultureMech:000998` | *Kiritimatiella glycovorans* L21-Fru-AB, DSM 26986 | [DSMZ 26986](https://www.dsmz.de/collection/catalogue/details/culture/DSM-26986) explicitly lists 1526a. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001017655.1/) names the same strain. |
| 4894 · `CultureMech:000999` | *K. glycovorans* L21-Fru-AB, DSM 26986 | [DSMZ 26986](https://www.dsmz.de/collection/catalogue/details/culture/DSM-26986) also lists 1526b as an alternative. This is a separate medium ID for the same deposit. |
| 4902 · `CultureMech:001382` | *Kosmotoga arenicorallina* S304, DSM 22549 | [MediaDive 284](https://mediadive.dsmz.de/rest/medium-strains/284) records growth for [DSM 22549](https://www.dsmz.de/collection/catalogue/details/culture/DSM-22549). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001636545.1/) identifies S304. |
| 4903 · `CultureMech:000603` | *Kosmotoga olearia* TBF 19.5.1, DSM 21960 | [MediaDive 1163](https://mediadive.dsmz.de/rest/medium-strains/1163) row 12212 and [DSM 21960](https://www.dsmz.de/collection/catalogue/details/culture/DSM-21960) agree on the medium. |
| 4903 · `CultureMech:000603` | *Tepiditoga spiralis* sy52, DSM 105848 | [MediaDive 1163](https://mediadive.dsmz.de/rest/medium-strains/1163) row 27832 and [DSM 105848](https://www.dsmz.de/collection/catalogue/details/culture/DSM-105848) independently identify this second deposit on the same medium. DSMZ specifies a strain-specific variant. The exact changes remain unresolved. |
| 4904 · `CultureMech:003331` | *Kosmotoga pacifica* SLHLJ1, DSM 26965, JCM 19180 | [JCM 19180](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=19180) names JCM 982, the DSM alias and the assembly. [MediaDive J982](https://mediadive.dsmz.de/rest/medium-strains/J982) explicitly records the DSM deposit. |
| 4905 · `CultureMech:000707` | *Kosmotoga shengliensis* 2SM-2, DSM 22460 | [DSM 22460](https://www.dsmz.de/collection/catalogue/details/culture/DSM-22460) and [MediaDive 1248](https://mediadive.dsmz.de/rest/medium-strains/1248) agree. [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=501340) confirms the species. The assembly lookup gave no match. |
| 4910 · `CultureMech:000638` | *Kushneria aurantia* A10, DSM 21353 | [MediaDive 1195](https://mediadive.dsmz.de/rest/medium-strains/1195) and [DSM 21353](https://www.dsmz.de/collection/catalogue/details/culture/DSM-21353) agree. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000382245.1/) identifies the deposit directly. |
| 4925 · `CultureMech:000713` | *Lactobacillus kefiranofaciens* subsp. *kefiranofaciens* WT-2B, DSM 5016 | [MediaDive 1253](https://mediadive.dsmz.de/rest/medium-strains/1253) row 3115 is positive for [DSM 5016](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5016). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001435275.1/) identifies that deposit directly. |
| 4925 · `CultureMech:000713` | *L. kefiranofaciens* subsp. *kefiranofaciens* WT-8, DSM 5017 | [MediaDive 1253](https://mediadive.dsmz.de/rest/medium-strains/1253) row 3116 and [DSM 5017](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5017) identify the second strain. No assembly was verified for WT-8. Its term is the subspecies. |
| 4927 · `CultureMech:002115` | *Lactobacillus acetotolerans* S-34, DSM 20351 | [MediaDive 93](https://mediadive.dsmz.de/rest/medium-strains/93) and [DSM 20351](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20351) agree. The species term is verified. No exact assembly match was established. |
| 4928 · `CultureMech:001771` | *Limosilactobacillus pontis* LTH 2587, DSM 8475 | [MediaDive 638](https://mediadive.dsmz.de/rest/medium-strains/638) and [DSM 8475](https://www.dsmz.de/collection/catalogue/details/culture/DSM-8475) identify this pair. The duplicate KOMODO source was left untouched. |
| 4930 · `CultureMech:002650` | *L. pontis* LTH 2587, DSM 8475, JCM 11051 | [JCM 11051](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=11051) explicitly names 292 and the DSM alias. [MediaDive J292](https://mediadive.dsmz.de/rest/medium-strains/J292) records growth. |
| 4931 · `CultureMech:002571` | *L. acetotolerans* S-34, DSM 20351, JCM 7524 | [JCM 7524](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=7524) lists medium 20 and the DSM alias. [MediaDive J20](https://mediadive.dsmz.de/rest/medium-strains/J20) reports positive growth. The assembly remains unresolved. |
| 4932 · `CultureMech:000849` | *Lamprobacter modestohalophilus* Sivash, DSM 25653 | [MediaDive 1389](https://mediadive.dsmz.de/rest/medium-strains/1389) records growth. [DSMZ](https://www.dsmz.de/collection/catalogue/details/culture/DSM-25653) lists both Sivash and Syvash. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_016583905.1/) identifies DSM 25653. |
| 4934 · `CultureMech:000784` | *Larkinella arboricola* Z-0532, DSM 21851 | [MediaDive 1327](https://mediadive.dsmz.de/rest/medium-strains/1327) and [DSM 21851](https://www.dsmz.de/collection/catalogue/details/culture/DSM-21851) agree. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_003259745.1/) identifies the deposit. |
| 4987 · `CultureMech:001181` | *Leadbettera azotonutricia* ZAS-9, DSM 13862 | [MediaDive 169b](https://mediadive.dsmz.de/rest/medium-strains/169b) and [DSM 13862](https://www.dsmz.de/collection/catalogue/details/culture/DSM-13862) agree. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000214355.1/) identifies ZAS-9. |
| 4988 · `CultureMech:001939` | *Lebetimonas acidiphila* Pd55, DSM 16356 | [MediaDive 795a](https://mediadive.dsmz.de/rest/medium-strains/795a) and [DSM 16356](https://www.dsmz.de/collection/catalogue/details/culture/DSM-16356) identify the pair. The assembly remains unresolved. |
| 4995 · `CultureMech:002794` | *Lentibacillus halodurans* 8-1, DSM 18342, JCM 12770 | [MediaDive J444](https://mediadive.dsmz.de/rest/medium-strains/J444) reports growth. [BacDive](https://bacdive.dsmz.de/strain/1364) links the deposits to CGMCC 1.3702, the strain in [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900112045.1/). |
| 4996 · `CultureMech:000912` | *Salinivibrio siamensis* ND1-1, DSM 26187 | [MediaDive 1449](https://mediadive.dsmz.de/rest/medium-strains/1449) and [DSM 26187](https://www.dsmz.de/collection/catalogue/details/culture/DSM-26187) agree. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001996005.1/) names the equivalent deposit JCM 14472. |
| 4999 · `CultureMech:002042` | *Leptospirillum ferrooxidans* BU-1, DSM 2391 | [MediaDive 882](https://mediadive.dsmz.de/rest/medium-strains/882) and [DSM 2391](https://www.dsmz.de/collection/catalogue/details/culture/DSM-2391) identify BU-1. No matching assembly was verified. DSMZ specifies a strain-specific variant. The exact changes remain unresolved. |
| 5000 · `CultureMech:001726` | *Oenococcus oeni* Baudry 1, DSM 20252 | [MediaDive 59](https://mediadive.dsmz.de/rest/medium-strains/59) and [DSM 20252](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20252) agree. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000372485.1/) lists the deposit and the AWRIB129 alias. |
| 5001 · `CultureMech:001943` | *Leucothrix mucor* 1, Le m9, DSM 2157 | [MediaDive 79](https://mediadive.dsmz.de/rest/medium-strains/79) and [DSM 2157](https://www.dsmz.de/collection/catalogue/details/culture/DSM-2157) identify the same deposit. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000419525.1/) names DSM 2157. |
| 5004 · `CultureMech:001002` | *Limihaloglobus sulfuriphilus* SM-Chi-D1, DSM 100118 | [MediaDive 1526e](https://mediadive.dsmz.de/rest/medium-strains/1526e) and [DSM 100118](https://www.dsmz.de/collection/catalogue/details/culture/DSM-100118) agree on the suffixed medium ID. |
| 5005 · `CultureMech:001001` | *Limisalsivibrio acetivorans* L21-Ace-BES, DSM 26904 | [MediaDive 1526d](https://mediadive.dsmz.de/rest/medium-strains/1526d) reports growth of [DSM 26904](https://www.dsmz.de/collection/catalogue/details/culture/DSM-26904). The evidence is specific to 1526d. |
| 5006 · `CultureMech:002087` | *Limnobacter thiooxidans* CS-K2, DSM 13612 | [MediaDive 919](https://mediadive.dsmz.de/rest/medium-strains/919) reports growth. [DSMZ](https://www.dsmz.de/collection/catalogue/details/culture/DSM-13612) identifies CS-K2, the exact strain in [GCA_036323495.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_036323495.1/). |
| 5035 · `CultureMech:002314` | *Longimonas haloalkaliphila* BSker3, JCM 31343 | [MediaDive J1140](https://mediadive.dsmz.de/rest/medium-strains/J1140) reports growth and [JCM 31343](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=31343) names the strain and medium. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_055379825.1/) confirms the same deposit. |
| 5063 · `CultureMech:001729` | *Kothea flammea* SH139, DSM 116129 | [MediaDive 600b](https://mediadive.dsmz.de/rest/medium-strains/600b) and [DSM 116129](https://www.dsmz.de/collection/catalogue/details/culture/DSM-116129) both specify 600b. No evidence was transferred to 600a. |
| 5065 · `CultureMech:001735` | *Verrucomicrobium spinosum* DSM 4136, ATCC 43997 | [MediaDive 607](https://mediadive.dsmz.de/rest/medium-strains/607) records growth. [DSM 4136](https://www.dsmz.de/collection/catalogue/details/culture/DSM-4136) confirms the ATCC and JCM 18804 aliases. |
| 5065 · `CultureMech:001735` | *Rubinisphaera brasiliensis* DSM 5305, ATCC 49424 | A separate [MediaDive 607](https://mediadive.dsmz.de/rest/medium-strains/607) row names [DSM 5305](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5305). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000165715.3/) confirms the exact deposit. |
| 5067 · `CultureMech:001728` | *Rhodopirellula baltica* SH 1, DSM 10527 | [MediaDive 600a](https://mediadive.dsmz.de/rest/medium-strains/600a) reports growth. [BacDive 11942](https://bacdive.dsmz.de/strain/11942) links SH 1 and DSM 10527 to the [assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000196115.1/) whose short strain field reads 1. |
| 5068 · `CultureMech:001727` | *Blastopirellula marina* DSM 3645, ATCC 49069 | [MediaDive 600](https://mediadive.dsmz.de/rest/medium-strains/600) reports growth. [DSM 3645](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3645) confirms the deposit and medium. |
| 5068 · `CultureMech:001727` | *Pirellula staleyi* DSM 6068, ATCC 27377 | [MediaDive 600](https://mediadive.dsmz.de/rest/medium-strains/600) and [DSM 6068](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6068) agree. Used the current [GenBank accession](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000025185.1/). The corresponding RefSeq entry was suppressed following an annotation failure. |
| 5072 · `CultureMech:001901` | *Filomicrobium fusiforme* 128, DSM 5304 | [MediaDive 768](https://mediadive.dsmz.de/rest/medium-strains/768) and [DSM 5304](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5304) agree. No matching assembly was established. |
| 5179 · `CultureMech:002004` | *Macromonas bipunctata* D405, DSM 12705 | [MediaDive 847](https://mediadive.dsmz.de/rest/medium-strains/847) reports growth of [DSM 12705](https://www.dsmz.de/collection/catalogue/details/culture/DSM-12705). The [assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002837135.1/) names DSM 12705. |
| 5184 · `CultureMech:001484` | *Paramagnetospirillum magnetotacticum* MS-1, DSM 3856 | [MediaDive 380](https://mediadive.dsmz.de/rest/medium-strains/380) and [DSM 3856](https://www.dsmz.de/collection/catalogue/details/culture/DSM-3856) agree. |
| 5184 · `CultureMech:001484` | *Magnetospirillum gryphiswaldense* MSR-1, DSM 6361 | A separate [MediaDive 380](https://mediadive.dsmz.de/rest/medium-strains/380) row identifies [DSM 6361](https://www.dsmz.de/collection/catalogue/details/culture/DSM-6361). [BacDive](https://bacdive.dsmz.de/strain/13944) confirms the MSR-1 assembly. DSMZ specifies a strain-specific variant. The exact changes remain unresolved. |
| 5186 · `CultureMech:003013` | *P. magnetotacticum* MS-1, DSM 3856, JCM 21281 | [JCM 21281](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=21281) confirms the DSM alias and JCM 669. [MediaDive J669](https://mediadive.dsmz.de/rest/medium-strains/J669) explicitly records growth. |
| 5187 · `CultureMech:000954` | *Magnetovibrio blakemorei* MV-1, DSM 18854 | [MediaDive 1487](https://mediadive.dsmz.de/rest/medium-strains/1487) and [DSM 18854](https://www.dsmz.de/collection/catalogue/details/culture/DSM-18854) identify the deposit. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001746755.1/) confirms MV-1. |
| 5190 · `CultureMech:000477` | *Maledivibacter halophilus* M1, DSM 5387 | [MediaDive 104d](https://mediadive.dsmz.de/rest/medium-strains/104d) and [DSM 5387](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5387) agree. |
| 5190 · `CultureMech:000477` | *Halotolerantifilum yawarlongkerapense* SD5, DSM 117693 | A separate [MediaDive 104d](https://mediadive.dsmz.de/rest/medium-strains/104d) row names [DSM 117693](https://www.dsmz.de/collection/catalogue/details/culture/DSM-117693). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_054506745.1/) confirms SD5. DSMZ specifies a strain-specific variant. The exact changes remain unresolved. |
| 5211 · `CultureMech:000447` | *Maricaulis salignorans* MCS 18, DSM 16077 | [MediaDive 1025](https://mediadive.dsmz.de/rest/medium-strains/1025) records growth of [DSM 16077](https://www.dsmz.de/collection/catalogue/details/culture/DSM-16077). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900103475.1/) confirms the strain identity. |
| 5211 · `CultureMech:000447` | *Maricaulis virginensis* VC-5, DSM 16079 | [MediaDive 1025](https://mediadive.dsmz.de/rest/medium-strains/1025) records growth of [DSM 16079](https://www.dsmz.de/collection/catalogue/details/culture/DSM-16079). DSMZ equates VC-5 with VKM B-1513, the strain in the [assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_027922185.1/). |
| 5214 · `CultureMech:000463` | *Maridesulfovibrio ferrireducens* 61, DSM 16995 | [MediaDive 1040](https://mediadive.dsmz.de/rest/medium-strains/1040) records growth of [DSM 16995](https://www.dsmz.de/collection/catalogue/details/culture/DSM-16995). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900101105.1/) confirms the strain identity. |
| 5214 · `CultureMech:000463` | *Maridesulfovibrio frigidus* 18, DSM 17176 | [MediaDive 1040](https://mediadive.dsmz.de/rest/medium-strains/1040) records growth of [DSM 17176](https://www.dsmz.de/collection/catalogue/details/culture/DSM-17176). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000711735.1/) confirms the strain identity. |
| 5258 · `CultureMech:001102` | *Marinibactrum halimedae* Q-192, DSM 102970 | [MediaDive 1621](https://mediadive.dsmz.de/rest/medium-strains/1621) records growth of [DSM 102970](https://www.dsmz.de/collection/catalogue/details/culture/DSM-102970). The [assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_030160855.1/) names NBRC 110095, a DSMZ-listed alias for Q-192. |
| 5259 · `CultureMech:001012` | *Labilibaculum filiforme* 59.16B, DSM 101180 | [MediaDive 1534](https://mediadive.dsmz.de/rest/medium-strains/1534) records growth of [DSM 101180](https://www.dsmz.de/collection/catalogue/details/culture/DSM-101180). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002843315.1/) confirms the strain identity. |
| 5259 · `CultureMech:001012` | *Labilibaculum manganireducens* 59.10-2M, DSM 102944 | [MediaDive 1534](https://mediadive.dsmz.de/rest/medium-strains/1534) records growth of [DSM 102944](https://www.dsmz.de/collection/catalogue/details/culture/DSM-102944). The [assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_002843385.1/) identifies 59.10-2M. The species reference assembly is for another isolate. |
| 5260 · `CultureMech:001011` | *Balneicella halophila* KHALHBd91, DSM 28579 | [MediaDive 1533](https://mediadive.dsmz.de/rest/medium-strains/1533) records growth of [DSM 28579](https://www.dsmz.de/collection/catalogue/details/culture/DSM-28579). DSMZ spells the designation KHALHBd91 and JCM uses KHALBd91. Both identify JCM 19909 as DSM 28579. The evidence here is independent of JCM 1026 at 4801. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_003096835.1/) confirms the strain identity. |
| 5261 · `CultureMech:002155` | *Marinithermus hydrothermalis* T1, DSM 14884 | [MediaDive 973](https://mediadive.dsmz.de/rest/medium-strains/973) records growth of [DSM 14884](https://www.dsmz.de/collection/catalogue/details/culture/DSM-14884). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_000195335.1/) confirms the strain identity. |
| 5262 · `CultureMech:002123` | *Marinitoga aeolica* BP5-C20A, DSM 112332 | [MediaDive 945a](https://mediadive.dsmz.de/rest/medium-strains/945a) records growth of [DSM 112332](https://www.dsmz.de/collection/catalogue/details/culture/DSM-112332). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_029910535.1/) confirms the strain identity. |
| 5263 · `CultureMech:002072` | *Marinitoga hydrogenitolerans* AT1271, DSM 16785 | [MediaDive 904a](https://mediadive.dsmz.de/rest/medium-strains/904a) records growth of [DSM 16785](https://www.dsmz.de/collection/catalogue/details/culture/DSM-16785). The duplicate link to KOMODO 904 does not extend this observation beyond 904a. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900129175.1/) confirms the strain identity. |
| 5264 · `CultureMech:002138` | *Marinitoga litoralis* MC3, DSM 21709 | [MediaDive 959a](https://mediadive.dsmz.de/rest/medium-strains/959a) records growth of [DSM 21709](https://www.dsmz.de/collection/catalogue/details/culture/DSM-21709). This observation is confined to the existing pH variant 959a. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_016908145.1/) confirms the strain identity. |
| 5265 · `CultureMech:002071` | *Marinitoga camini* MV1075, DSM 13578 | [MediaDive 904](https://mediadive.dsmz.de/rest/medium-strains/904) records growth of [DSM 13578](https://www.dsmz.de/collection/catalogue/details/culture/DSM-13578). No exact assembly was verified. |
| 5267 · `CultureMech:002748` | *Marinobacter alkaliphilus* ODP1200D-1.5, JCM 12291 | [MediaDive J392](https://mediadive.dsmz.de/rest/medium-strains/J392) and [JCM 12291](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=12291) identify the same deposit. JCM quotes the species name. [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_055394375.1/) confirms the strain identity. |
| 5268 · `CultureMech:000499` | *Marinobacter lutaoensis* T 5054, DSM 17466 | [MediaDive 1066](https://mediadive.dsmz.de/rest/medium-strains/1066) records growth of [DSM 17466](https://www.dsmz.de/collection/catalogue/details/culture/DSM-17466). [JCM 11179](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=11179) confirms T5054 and the [assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_001981305.1/). |
| 5270 · `CultureMech:001542` | *Salimicrobium album* DSM 20748, ATCC 49811 | [MediaDive 434](https://mediadive.dsmz.de/rest/medium-strains/434) records growth of [DSM 20748](https://www.dsmz.de/collection/catalogue/details/culture/DSM-20748). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900107115.1/) confirms the strain identity. |
| 5271 · `CultureMech:001746` | *Marinomonas communis* Baumann 8, DSM 5604 | [MediaDive 617](https://mediadive.dsmz.de/rest/medium-strains/617) records growth of [DSM 5604](https://www.dsmz.de/collection/catalogue/details/culture/DSM-5604). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_004363305.1/) confirms the strain identity. |
| 5272 · `CultureMech:000670` | *Marinospirillum celere* v1c_Sn-red, DSM 18438 | [MediaDive 1212](https://mediadive.dsmz.de/rest/medium-strains/1212) records growth of [DSM 18438](https://www.dsmz.de/collection/catalogue/details/culture/DSM-18438). [NCBI](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_900112235.1/) confirms the strain identity. |
| 5302 · `CultureMech:001253` | *Streptomyces barkulensis subsp. lavasanensis* 33D, DSM 115979 | [MediaDive 1820](https://mediadive.dsmz.de/rest/medium-strains/1820) records growth of [DSM 115979](https://www.dsmz.de/collection/catalogue/details/culture/DSM-115979). DSMZ lists a proposed subspecies. The [complete assembly](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_060435045.1/) identifies DSM 115979 at species rank. The species reference strain RC 1831 was excluded. |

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

The remaining 21 `REVIEW` candidates in batch 4800 are accounted for below.

| Offset | PMID | Decision |
| --- | --- | --- |
| 4808 and 4822 | 7153333, 20005265, 35261128 | Excluded pathogen-related leads from further cultivation work. Offset 4808 is also explicitly classified as a solution. No claims were applied. |
| 4809 | 25030519 | The paper verifies the type-strain aliases and reports ISP2 morphology. Its abstract does not distinguish the parent from formulation 5265. Retained for identity only. |
| 4809 | 41125992 | CLV91 is described as sequenced. The abstract does not supply an assembly or collection number or pin the local agar formulation. |
| 4812 | 31692847 | The collection numbers belong to the assay panel. The ISP-2 purification statement concerns the unnamed isolates. |
| 4812 | 40098520 | Genus-level isolate numbers and a fermentation medium do not establish a named deposited strain on the local agar. |
| 4812 | 35715695 | PSAA01 has an MTCC deposit, but the species is unresolved and the production experiment cannot be assigned to the local solid formulation. |
| 4876 | 37714133, 36788587, 28625647, 39341860 | The JM matches concern signalling, a strain called JM, lung cancer and space agriculture. None ties a deposit to medium C40. |
| 4880 | 30658943, 27283783 | Human growth and a tobacco genotype called K35 do not identify a strain grown on C44. |
| 4883 | 28356896, 23954324 | A low-potassium assay and essential-oil pharmacology do not identify a deposited strain grown on C42. |
| 4887 | 5669900 | A species-level replication study mentions rich and poor media without establishing MediaDB 308 or a specific deposit. |
| 4891 | 32666897, 33161961 | Unrelated human health papers. Neither reports microbial growth on medium P3. |
| 4892 | 35930039, 30743350 | Excluded plant-pathogen leads from further cultivation work. No assertion was made for TOGO M2195. |

A separate catalogue lead, [JCM 30194](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=30194),
has a positive growth flag for JCM 1046. The entry identifies only the
genus and provides no verified genome link. It is excluded from both the
accepted examples and the PubMed proposal counts.

### Batch 4900

| Offset | PMID | Reason for leaving the proposal in review |
| --- | --- | --- |
| 4901, 4907, 4914 | 25172869, 21338629, 37100568, 16461697, 26313288, 31689528 | Pathogen or selective-medium leads excluded from further cultivation work. No growth assertions applied. |
| 4911 | 33537094, 25483641 | Oncology papers matched the short search term L1. |
| 4911 | 35038384, 34009528 | A deposited yeast appears in a production experiment and another paper uses mineral salts medium. Neither pins CCAP medium C45. The inverse-litre unit also matches the search term. |
| 4913 | 36625579, 28095989, 25476540 | Virology and renal-cell studies give no suitable microbial pair on TOGO M1640. |
| 4913 | 36648604 | HRM-150 is identified only to genus. The brine comparison does not pin M1640. |
| 4919 | 19482922 | G20 and the medium name are present. The abstract does not identify JCM 707 or provide a complete formulation. |
| 4922 | 28671528 | *Bombella apis* MRM1 (KCTC 52452, JCM 31623) formed colonies. The [article](https://doi.org/10.1099/ijsem.0.001921) identifies the supplier in the isolation methods. [BD](https://www.bd.com/en-us/products-and-solutions/products/product-page.288210) offers the named agar, but I could not verify that the authors used product 288210 as specified in TOGO M2434. The paper does not establish all concentrations. |
| 4924 | 11908648 | Supplemented broth. No unambiguous match to the specified product or a deposited strain in the abstract. |
| 4924 | 15365855 | *Bifidobacterium longum* CCRC 14634 is pinned. The abstract does not establish the BD product in TOGO M2435. |
| 4925 | 34683479, 40680682 | A review and a community study did not establish growth by either deposit on DSMZ 1253. The two accepted observations come from the collection records. |
| 4935 | 39670468, 39385243, 34521079 | The acronym matched oncology and materials-science papers. |
| 4935 | 2648393 | The abstract does not identify the local LB formulation, a deposited strain or a genome. No transfer from another LB recipe. |
| 4941, 4943 | 34692907, 38497647, 35254815, 26995927, 24501447 | Six proposals across five articles. PMID 38497647 matched both records. No abstract established which LB agar formulation was used, TOGO M2829 or M3224. |
| 4951, 4953 | 2648393, 10568808, 28316420 | The first abstract still does not pin the recipe. The other pathogen-related leads were excluded. The last appeared for both records. |
| 4969 | 33927049 | A modified LB formulation is described without establishing the precise base agar M1492. |
| 4969 | 39769124 | The OD value marks a step in a production experiment. It does not establish growth on this solid formulation. |
| 4969 | 30835838 | A liquid LB Miller comparison cannot establish the M1492 agar formulation. |
| 4969 | 19486412 | Failure to degrade a compound does not mean the strain failed to grow. The local medium identity is also unresolved. |
| 4974 | 22019454 | K12 and a broth comparison are reported. The abstract does not distinguish a particular deposited K-12 strain or genome. |
| 4982 | 28122010 | The abstract describes LBS variants and biofilm phenotypes. It does not pin the deposit or match one exact formulation to M2922. |
| 4983 | 3667695, 8291444, 16689866 | Two cell-biology hits. In the third, LC 2 denotes a bacterial isolate. This does not identify the numbered medium 1132. |
| 4985 | 35548583 | Excluded a pathogen-related lead. |
| 4985 | 22350066 | ATCC 27405 is explicit. [TOGO M3166](https://togomedium.org/sparqlist/api/gmdb_medium_by_gmid?gm_id=M3166) describes its formulation as adapted from LC medium. The [original paper](https://academic.oup.com/jimb/article/39/6/943/5994520) does not establish growth on that adaptation. |
| 4986 | 40960502, 32138583, 26372179, 30602257 | The LCA searches returned bile-acid, stem-cell and carbon-footprint papers. They do not identify agar M1743. |
| 4994 | 14596657, 32657695 | Two medical uses of Lennox unrelated to the formulation. |
| 4998 | 19869166 | Excluded a pathogen-related lead. |

[MediaDive 284](https://mediadive.dsmz.de/rest/medium-strains/284) also lists
DSM 40814. Its [DSMZ entry](https://www.dsmz.de/collection/catalogue/details/culture/DSM-40814)
lists other media. I left this separate catalogue lead unresolved pending
corroboration. Omission from the DSMZ list is not evidence of non-growth.

### Batch 5000

| Offset | PMID | Reason for leaving the proposal in review |
| --- | --- | --- |
| 5003 | 26148884, 36097106 | The LG matches concern mammalian cells. Neither identifies a bacterial strain grown on MediaDB 186. |
| 5012 | 39187449 | This liquid fermentation study identifies a fungus at species level. The abstract does not pin a deposited strain and TOGO M3216. |
| 5040, 5041 | 37100568, 16461697, 6270772, 7667643, 2687163 | Excluded pathogen-related and selective-medium searches from further cultivation work. A cached paper validating older evidence elsewhere gives no basis for transferring that evidence. |
| 5052 | 31752386, 15802220, 25939041 | A pathogen-related article, protein-processing study and mouse study do not warrant a strain-specific assertion on TOGO M2986. |
| 5053 | 24182923 | The general article does not supply a strain-specific outcome tied to TOGO M3210 in its abstract. |
| 5078 | 37031251, 18629439 | Sponge cell culture and fungal growth in liquid media do not identify a deposited strain grown on agar M1776. |
| 5080 | 11888158, 15347761 | Excluded the animal-associated spiroplasma studies from further cultivation work. |
| 5083 | 30028351, 26535649 | Pharmacokinetics and pepper embryogenesis do not establish a microbial pair on medium 1347. |
| 5085 | 35559790 | The abstract names a deposited strain and reports growth in M2GSC. [TOGO M2685](https://togomedium.org/sparqlist/api/gmdb_medium_by_gmid?gm_id=M2685) provides no source link or comments bridging the name to the article. A complete formulation match remains unresolved. |
| 5087 | 36344080, 12721768, 11877747 | Endocrinology and radiation studies are unrelated to JCM medium 995. |
| 5093 | 35505080, 35264656 | Neonatal supplementation and a consortium study do not pin strain-specific growth on MediaDB 133. |
| 5093 | 40835707 | Named deposits and M63 are present. The abstract does not identify MediaDB 133 or provide the complete formulation for comparison. |
| 5098 | 836025 | A pooled isolation study does not identify a deposited isolate on JCM 209 in its abstract. |

For offset 5006 the alternative [GCA_004291335.1](https://www.ncbi.nlm.nih.gov/datasets/genome/GCA_004291335.1/)
carries an NCBI contamination warning. I excluded it. The separate CS-K2
assembly above has current status and no atypical flag.

The record at 5063 explicitly identifies 600b in its medium term,
original import and source PDF. Its existing `SOURCE_DUPLICATE` link
points to a 600a record. I left that link unchanged for review. Each of
600, 600a and 600b has independent evidence for its own deposits.

### Batch 5100

| Offset | PMID | Reason for leaving the proposal in review |
| --- | --- | --- |
| 5110 | 32350213, 34906603, 170174, 34598726 | Pathogen, engineered-strain, resistance or production work. No supported pair was assigned to the exact M9 formulation in TOGO M2053. |
| 5113 | 26832668 | The abstract does not establish the local M9 formulation in TOGO M2790. |
| 5165 | 36771240, 38057158 | Maternal vitamin D and seed germination. Neither identifies medium 1447. |
| 5166 | 34583621, 34274015 | Porcine donor cells and a pathogen-surveillance study. No evidence was assigned to JCM 1179. |
| 5173 | 29769672, 39202378, 37851874, 39341860 | The MA matches concern pancreas regeneration, pepper, oncology and space agriculture. No deposit linked to M2368. |
| 5174 | 23041955, 33654978 | Neurology and a red-alga study. The latter does not identify NBRC M117, the source of TOGO M1438. |
| 5175 | 37630585, 23979495 | Plant stress and mulberry studies do not establish a pair on NBRC M118. |
| 5177 | 17269696 | Hybridoma production, unrelated to the numbered microbial medium. |
| 5178 | 32244824, 43030036, 33355265, 26264020 | The growth experiment references GCM and FCM. It does not establish NBRC M1284. The other matches concern macrophages, country rankings and plant biotechnology. |
| 5183 | 30714827 | The ecotoxicity study mentions MSR-1 but does not establish JCM 660 in its abstract. The independent DSMZ 380 observation was kept separate. |
| 5191 | 33974519, 24619360 | Pathogen or toxin-related fungal leads excluded from further cultivation work. |

All five entries for [JCM 558](https://mediadive.dsmz.de/rest/medium-strains/J558)
were genus-only in the source consulted. I could not verify the species
or an exact genome for those deposits. No observation was added at 5185.

### Batch 5200

| Offset | PMID | Reason for leaving the proposal in review |
| --- | --- | --- |
| 5205 | 27528088, 26059709 | The rhizobacterial study uses a yeast extract–mannitol agar without establishing JCM 598 or deposit identifiers. The wound study is unrelated. |
| 5217 | 32123983, 28917709 | The isolate paper names Marine Agar 2216 without establishing KOMODO 123. The second paper deals with a host interaction and was excluded. |
| 5218 | 32123983, 31376108 | WN023 (KCTC 52855) formed colonies on Marine Agar 2216, but the abstract leaves the product and match to TOGO M110 or JCM 118 unresolved. The second study reports group results on diluted media. |
| 5236 | 25038887 | HS6 (ATCC BAA-2613, CICC 10858) grew in Hope Marine Broth 2216. TOGO M1546 identifies the Difco product from NBRC 339. Equivalence of the two products was not established. |
| 5272 | 26297573 | The paper mentions v1c_Sn-red as a phylogenetic neighbour. Its characterization concerns PH27A. The DSM 18438 observation is supported independently by the collection. |
| 5275 | 27773936 | MASM refers to a compound studied in human cells. It does not identify MediaDive C47. |
| 5278 | 23613352, 23681744 | The first paper reports growth of DSM 17395 in Marine Broth. The second uses Machado Benassi medium. Neither abstract establishes KOMODO 924. |
| 5282 | 29995837 | Human clinical consensus statement. No C48 growth evidence. |
| 5284 | 37190189 | Mouse model of breast cancer, unrelated to JCM 662. |
| 5288 | 38898293, 30659597, 34953525, 38024258 | MC denotes a mini-chemostat in the experimental paper. The other matches concern human development, oncology or surveillance. None identifies CCAP C49. |
| 5289 | 9713364 | Human liver immunology. No C50 growth observation. |
| 5290 | 22540983 | Human melanocyte differentiation. The shared abbreviation does not identify NBRC 1632. |
| 5291 | 25041068, 20159576 | Liver fibrosis and a fungal study. The latter names IAM 2706 and mCD, but its abstract does not connect the formulation to MediaDB 407. |
| 5292 | 33301708, 11441343, 35475531 | Tumour metabolism, cytogenetics and polymer chemistry. None establishes CCAP C51 growth. |
| 5296 | 31506575, 40094545, 26847768, 39555114 | Human tumour models or a plant pathogen study. No candidate was used to assert growth on DSMZ 1816. |
| 5297 | 38703775, 35602032, 34953525, 24526471 | Only the nutrition study reports relevant growth. Its MDM was developed for ZJ614 and ZJ625 and the abstract establishes neither a match to DSMZ 1825 nor deposit or assembly IDs. The other hits concern macrophages, oncology or healing. |

The only automatically extracted growth metric in batch 5200 came
from the nephroma paper at 5292 (PMID 11441343). I rejected it.

The [JCM catalogue](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_number?JCM=13533)
and [MediaDive J517](https://mediadive.dsmz.de/rest/medium-strains/J517)
identify JCM 13533 only to genus. I left offset 5213 unresolved. The
J533 strain endpoint returned HTTP 404 at 5212. The same happened for
970, 1267a and 1188b at offsets 5269, 5273 and 5274. I did not interpret
a failed lookup as a negative growth result.

At offset 5266, [DSM 14283](https://www.dsmz.de/collection/catalogue/details/culture/DSM-14283)
and [DSM 17373](https://www.dsmz.de/collection/catalogue/details/culture/DSM-17373)
both require a strain-specific qualification for DSMZ 945. The record
already links to a separate record for DSM 17373. I left the scope of
those variants unresolved and did not count either as growth on the base.

### Batch 5300

All 100 proposals were empty, including the three medium records. The
MediaDive J258 strain endpoint returned HTTP 404 at 5300. At 5301
I could not verify a deposit linked to TOGO M2068 or its source,
NBRC 1375. The observation for DSMZ 1820 at 5302 comes directly from
the numbered collection record. The complete assembly for DSM 115979
was selected over a contig-level assembly for the same deposit.

## Commands and validation

- Before edits, `just validate-growth` exited 0. The resulting TSV contained
  1,192 checks with 311 `MISSING_CACHE`, 820 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE` and zero snippet mismatches. These counts match the
  owner's baseline. A private copy is retained for row-level comparison.
- `just propose-growth --category bacterial --offset 4800 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  completed with a local response check for HTTP 429 and repeated
  unusable responses. The check distinguishes a valid zero count from
  a missing response body.
- `just fetch-pubmed --pmids 25030519 --rate 0.5 --dry-run` inspected the
  selection without a second live PubMed job. The proposer already cached
  abstracts. After the proposal process exited, the scoped archive command
  `just fetch-pubmed --pmids 25030519 25899502 --rate 0.5` fetched both
  records with zero errors. Only the second paper supports a growth claim.
- Ran `just apply-growth --proposal-dir .temp/growth-b/vetted` and
  `just apply-growth --proposal-dir .temp/growth-b/paper`, each as a
  preview and again with `--apply` on private copies. The writer omits
  qualitative evidence and strain fields. Curated those separately and used
  round-trip YAML to preserve the original layout and history.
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
- Ran `just apply-growth --proposal-dir .temp/growth-b/jcm-vetted` as a
  preview and again with `--apply` on private copies, then checked the
  strain aliases and transferred just the additions. All four checks passed.

  ```sh
  just validate data/normalized_yaml/bacterial/ird_marine_desulfovibrio_medium_3.yaml
  just validate data/normalized_yaml/bacterial/ird_marinifilum_medium.yaml
  just validate data/normalized_yaml/bacterial/ird_mesotoga_medium.yaml
  just validate data/normalized_yaml/bacterial/ird_sm40_medium.yaml
  ```

- After those additions, `just validate-growth` exited 0 with 1,200 items,
  311 `MISSING_CACHE`, 827 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`, one
  `OK` and zero mismatches. A multiset comparison of the TSV against
  the baseline retained every original row. The seven additional
  `MISSING_REFERENCE` rows are catalogue URLs. All eight new excerpts
  match the cached files literally, including the MediaDive growth flags.

- Ran `just apply-growth --proposal-dir .temp/growth-b/dsm-ird` in preview
  mode and with `--apply` on a private copy for offset 4802. The first
  `just validate data/normalized_yaml/bacterial/ird_medium.yaml` returned
  HTTP 503 during DSMZ retrieval. The same command passed on retry.
  `just validate-growth` checked 1,201 items with 311 `MISSING_CACHE`,
  828 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`, one `OK` and zero mismatches.
  The additional URL excerpt matched the cached DSMZ page literally.

- Ran `just apply-growth --proposal-dir .temp/growth-b/saline` as a preview
  and again with `--apply` on copies. The two commands
  `just validate data/normalized_yaml/bacterial/jcm_medium_no_1022.yaml` and
  `just validate data/normalized_yaml/bacterial/jcm_medium_no_1046.yaml`
  passed after correcting the J1022 citation title to the literal name
  in its cached MediaDive record. `just validate-growth` exited 0 with
  1,204 items, 311 `MISSING_CACHE`, 831 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`,
  one `OK` and no mismatches. All 12 new excerpts matched the validator
  caches verbatim, including the 11 catalogue excerpts.
- `just assign-ids-check` passed. The first `just validate-products` exited
  2 because the required ignored mapping file was missing. A worktree-wide
  `find` including ignored paths confirmed the missing input. After
  `just generate-sssom` built it locally, `just validate-products` passed
  with 91 non-blocking warnings.
- The remaining three DSMZ checks passed, including schema, terms and references.

  ```sh
  just validate data/normalized_yaml/bacterial/kallotenue_medium.yaml
  just validate data/normalized_yaml/bacterial/kiritimatiella_l21_ls_medium.yaml
  just validate data/normalized_yaml/bacterial/kiritimatiella_tyg_medium.yaml
  ```

- At the end of batch 4800, `just validate-growth` exited 0 with 1,207
  items, 311 `MISSING_CACHE`, 834 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`,
  one `OK` and zero mismatches. A multiset comparison preserved every
  baseline row. The 15 additions comprise one PMID and 14 catalogue
  excerpts including variant evidence. All 15 were also matched literally
  against the reference caches. The URL limitation of the corpus gate
  accounts for all 14 additional `MISSING_REFERENCE` rows.
- `just validate-strict --out .temp/growth-b/strict.tsv --workers 3 --quiet`
  passed for all 15,915 files. `just verify-merges` failed on 1,246 name
  conflicts and 3,286 fingerprint issues in the existing derived layer.
  `git diff --quiet 3d84470ad9 -- data/merge_yaml` confirmed that layer
  was unchanged. No merged records were edited.
- Started `just propose-growth --category bacterial --offset 4900 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  after the first batch, archival fetch and corpus gate finished.

- At the first batch checkpoint, `TMPDIR="$PWD/.temp/growth-b" UV_NO_SYNC=1 just audit-merge-freshness --json`
  exited 1. It counted 6,325 tracked and 10,786 regenerated records, with
  4,276 only in the tracked set, 8,737 only in the regenerated set and
  2,049 changed. The comparison did not establish the cause of this drift.
  The regenerated files were temporary.
- Ran `just apply-growth --proposal-dir .temp/growth-b/kosm` as a preview
  and with `--apply` on private copies. Five individual checks passed.
  The last two needed a correction to the existing citation title, verified
  against the cached official response for each medium.

  ```sh
  just validate data/normalized_yaml/bacterial/kosmotoga_medium.yaml
  just validate data/normalized_yaml/bacterial/kosmotoga_olearia_medium.yaml
  just validate data/normalized_yaml/bacterial/kosmotoga_pacifica_medium.yaml
  just validate data/normalized_yaml/bacterial/kosmotoga_shengliensis_medium.yaml
  just validate data/normalized_yaml/bacterial/kushneria_aurantia_medium.yaml
  ```

- At the first checkpoint of batch 4900, `just validate-growth` exited 0
  with 1,213 items, 309 `MISSING_CACHE`, 840 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE`, three `OK` and zero mismatches. The proposal search
  cached PMID 16461697, moving two pre-existing checks from missing cache
  to `OK` without any YAML edit to that record. All 21 new excerpts match
  cached sources literally, including the 20 catalogue excerpts.

- Ran `just apply-growth --proposal-dir .temp/growth-b/kefir` in preview
  mode and with `--apply` on a private copy. Both source excerpts passed
  `just validate data/normalized_yaml/bacterial/lactobacillus_kefiranofaciens.yaml`.
  Independent cache comparisons matched all 23 added excerpts literally.

- Ran `just apply-growth --proposal-dir .temp/growth-b/pontis` as a preview
  and with `--apply` on six private copies. All of the following passed.
  The first two required correcting existing citation titles to match the
  official MediaDive responses for 93 and 638.

  ```sh
  just validate data/normalized_yaml/bacterial/lactobacillus_medium_ii.yaml
  just validate data/normalized_yaml/bacterial/lactobacillus_medium_iii.yaml
  just validate data/normalized_yaml/bacterial/lactobacillus_pontis_medium.yaml
  just validate data/normalized_yaml/bacterial/lactobacillus_sakei_medium.yaml
  just validate data/normalized_yaml/bacterial/lamprobacter_medium.yaml
  just validate data/normalized_yaml/bacterial/larkinella_arboricola_medium.yaml
  ```

- The next `just validate-growth` exited 0 with 1,221 items, 309
  `MISSING_CACHE`, 848 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`, three `OK`
  and zero mismatches. Comparing path, container, identifier and excerpt
  preserved every baseline item. All 29 new excerpts matched the caches
  literally, including 28 URLs.

- The 4900 proposal command completed. The subsequent
  `just fetch-pubmed --pmids 28671528 15365855 22350066 28122010 --rate 0.5`
  archived four reviewed near misses with zero errors. None was applied.
  Ran `just apply-growth --proposal-dir .temp/growth-b/late` in preview
  mode and with `--apply` on five private copies. Individual checks passed
  after matching the existing medium 1449 citation title to the official
  MediaDive payload.

  ```sh
  just validate data/normalized_yaml/bacterial/leadbettera_medium.yaml
  just validate data/normalized_yaml/bacterial/lebetimonas_medium.yaml
  just validate data/normalized_yaml/bacterial/lentibacillus_ganousis_medium.yaml
  just validate data/normalized_yaml/bacterial/lentibacillus_medium.yaml
  just validate data/normalized_yaml/bacterial/leptospirillum_hh_medium.yaml
  ```

- After batch 4900, `just validate-growth` exited 0 with 1,226 checks,
  309 `MISSING_CACHE`, 853 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`,
  three `OK` and zero mismatches. All 1,192 original items were retained.
  Only the two previously noted cache verdicts changed. The 34 additions
  were one PMID and 33 URL excerpts, all independently verified as literal
  substrings in the corresponding cache files.
- Started `just propose-growth --category bacterial --offset 5000 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  after the second archive fetch and evidence check completed.

- Ran `just apply-growth --proposal-dir .temp/growth-b/limi` as a preview
  and with `--apply` on five private copies. All five checks passed after
  the existing titles for 59, 79 and 919 were matched to the cached
  MediaDive responses and the second title on 79 to the DSMZ PDF.

  ```sh
  just validate data/normalized_yaml/bacterial/leuconostoc_oenos_medium.yaml
  just validate data/normalized_yaml/bacterial/leucothrix_medium.yaml
  just validate data/normalized_yaml/bacterial/limihaloglobus_medium.yaml
  just validate data/normalized_yaml/bacterial/limisalsivibrio_l21_ls_medium.yaml
  just validate data/normalized_yaml/bacterial/limnobacter_medium.yaml
  ```

- At this checkpoint `just validate-growth` exited 0 with 1,231 items,
  309 `MISSING_CACHE`, 858 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`,
  three `OK` and zero mismatches. The 39 new excerpts matched the caches,
  including 38 URLs. All 28 distinct assemblies in the changes had
  current status, matching taxon IDs and no atypical flag in the NCBI
  Datasets reports inspected.

- Ran `just apply-growth --proposal-dir .temp/growth-b/longimonas` in
  preview mode and with `--apply` on a private copy. The record passed
  `just validate data/normalized_yaml/bacterial/longimonas_haloalkaliphila_medium.yaml`.
  All 40 added excerpts matched their cached sources literally.

- Ran `just apply-growth --proposal-dir .temp/growth-b/plancto` in preview
  mode and with `--apply` on five private copies. The following checks
  passed. All 47 added excerpts matched the reference caches, and all
  35 distinct assemblies passed the NCBI metadata checks.

  ```sh
  just validate data/normalized_yaml/bacterial/m13_3x_pirellula_medium.yaml
  just validate data/normalized_yaml/bacterial/m13_verrucomicrobium_medium.yaml
  just validate data/normalized_yaml/bacterial/m13a_pirellula_medium.yaml
  just validate data/normalized_yaml/bacterial/m14_pirellula_marina_medium.yaml
  just validate data/normalized_yaml/bacterial/m17_medium_for_filomicrobium_fusiforme.yaml
  ```

- Once the 5000 proposal run finished, `just fetch-pubmed --pmids 35559790 40835707 18629439 --rate 0.5`
  archived three near misses without errors. `just validate-growth` exited
  0 with 1,239 items, 309 `MISSING_CACHE`, 866 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE`, three `OK` and zero mismatches. All 1,192 baseline
  items were retained, including two resolved cache misses. All 47 new
  excerpts matched cached files literally, including 46 URL excerpts.
- Started `just propose-growth --category bacterial --offset 5100 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  after the archive fetch and whole-corpus check completed.

- Ran `just apply-growth --proposal-dir .temp/growth-b/magnet` in preview
  mode and with `--apply` on five private copies. After the 5100 proposal
  run, `just fetch-pubmed --pmids 22984137 30714827 33654978 --rate 0.5`
  archived all three selected citations. These five checks passed.

  ```sh
  just validate data/normalized_yaml/bacterial/macromonas_medium.yaml
  just validate data/normalized_yaml/bacterial/magnetospirillum_medium.yaml
  just validate data/normalized_yaml/bacterial/magnetospirillum_medium_b.yaml
  just validate data/normalized_yaml/bacterial/magnetovibrio_medium.yaml
  just validate data/normalized_yaml/bacterial/maledivibacter_medium.yaml
  ```

- After batch 5100, `just validate-growth` exited 0 with 1,246 items,
  309 `MISSING_CACHE`, 873 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`,
  three `OK` and zero mismatches. All baseline items remained. The
  54 new excerpts, including 53 URL excerpts, matched the cached files.
  All 41 distinct assemblies passed the NCBI metadata checks.
- Started `just propose-growth --category bacterial --offset 5200 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  after the archive fetch and whole-corpus check completed.

- A check of DSMZ catalogue qualifiers found four prior observations
  tied to strain-specific modifications. I limited each to an inline
  variant and preserved the earlier curation history. The precise
  formulation differences remain unresolved. The modification flag for
  DSM 26965 describes DSMZ 282, a different medium from the independently
  documented JCM 982 at offset 4904.
- Ran `just apply-growth --proposal-dir .temp/growth-b/coastal` in
  preview mode and with `--apply` on two private copies. All six checks
  below passed, including the four revised variant records.

  ```sh
  just validate data/normalized_yaml/bacterial/kosmotoga_olearia_medium.yaml
  just validate data/normalized_yaml/bacterial/leptospirillum_hh_medium.yaml
  just validate data/normalized_yaml/bacterial/magnetospirillum_medium.yaml
  just validate data/normalized_yaml/bacterial/maledivibacter_medium.yaml
  just validate data/normalized_yaml/bacterial/maricaulis_medium.yaml
  just validate data/normalized_yaml/bacterial/maridesulfovibrio_medium.yaml
  ```

- At this checkpoint `just validate-growth` exited 0 with 1,254 checks,
  309 `MISSING_CACHE`, 881 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`,
  three `OK` and zero mismatches. All 62 new excerpts, including 61 URL
  excerpts, matched the cached files. All baseline items were retained.

- Ran `just apply-growth --proposal-dir .temp/growth-b/marine` in
  preview mode and with `--apply` on 13 private copies. The 13 checks
  below passed. Five required a repeat after correcting pre-existing
  citation titles to match the official MediaDive records for 904a,
  959a, 904, 1066 and 434. The source identifiers did not change.

  ```sh
  just validate data/normalized_yaml/bacterial/marinibactrum_medium.yaml
  just validate data/normalized_yaml/bacterial/marinifilum_medium_ird_medium.yaml
  just validate data/normalized_yaml/bacterial/marinifilum_medium.yaml
  just validate data/normalized_yaml/bacterial/marinithermus_hydrothermalis_medium.yaml
  just validate data/normalized_yaml/bacterial/marinitoga_aeolica_medium.yaml
  just validate data/normalized_yaml/bacterial/marinitoga_hydrogenitolerans_medium.yaml
  just validate data/normalized_yaml/bacterial/marinitoga_litoralis_medium.yaml
  just validate data/normalized_yaml/bacterial/marinitoga_medium.yaml
  just validate data/normalized_yaml/bacterial/marinobacter_alkaliphilus_medium.yaml
  just validate data/normalized_yaml/bacterial/marinobacter_lutaoensis_medium.yaml
  just validate data/normalized_yaml/bacterial/marinococcus_albus_medium.yaml
  just validate data/normalized_yaml/bacterial/marinomonas_vaga_medium.yaml
  just validate data/normalized_yaml/bacterial/marinospirillum_celere.yaml
  ```

- At the marine checkpoint, `just validate-growth` exited 0 with
  1,268 checks, 309 `MISSING_CACHE`, 895 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE`, three `OK` and zero mismatches. The 76 new excerpts
  including 75 URL excerpts matched the cached files literally. All
  57 distinct assembly accessions passed the NCBI metadata checks.

- Once batch 5200 finished, `just fetch-pubmed --pmids 32123983 25038887 26297573 20159576 35602032 --rate 0.5`
  archived all five selected near misses. The post-batch
  `just validate-growth` exited 0 with 1,268 checks, 309 `MISSING_CACHE`,
  895 `MISSING_REFERENCE`, 61 `NO_EVIDENCE`, three `OK` and zero
  mismatches. The original 1,192 items were all retained.
- Started `just propose-growth --category bacterial --offset 5300 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  after the archive fetch and whole-corpus check completed. This is
  the last retained batch.

- Ran `just apply-growth --proposal-dir .temp/growth-b/last` in preview
  mode and with `--apply` on a private copy. The final changed record
  passed `just validate data/normalized_yaml/bacterial/med_333.yaml`.
  After the three media at 5300–5302, `just validate-growth` exited 0
  with 1,269 items, 309 `MISSING_CACHE`, 896 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE`, three `OK` and zero mismatches. All 77 new excerpts
  matched the cached sources literally. The 76 URL excerpts account for
  the increase in `MISSING_REFERENCE`. All 58 assemblies passed the NCBI
  metadata checks.

- The full 5300 batch produced no PMIDs to archive. I did not run an
  unscoped fetch. The six sequential proposal logs each recorded 100
  files written at `--rate 0.5` with no HTTP 429 or unusable response.
  No proposal was written for any of the 4,200 excluded offsets.

### Final record and product checks

- After batch 5300, `just validate-growth` exited 0 with 1,269 checks
  and zero mismatches. The final totals were 309 `MISSING_CACHE`,
  896 `MISSING_REFERENCE`, 61 `NO_EVIDENCE` and three `OK`. A row-level
  comparison retained all 1,192 original items. Two former cache misses
  for PMID 16461697 now pass. The new items consist of one verified
  PMID excerpt and 76 URL excerpts that this command classifies as
  `MISSING_REFERENCE`. I matched each of those 76 excerpts literally
  against its cached source, including the five variant citations.
- All 61 changed records have passing schema, term and reference logs
  from the individual commands above. I checked 16 corrected reference
  titles against the official sources, 15 from MediaDive and one from
  DSMZ. No pre-existing evidence or curation history was removed.
- `just validate-strict --out .temp/growth-b/strict-final.tsv --workers 3 --quiet`
  passed on all 15,915 files. `just assign-ids-check` passed for all
  15,915 IDs. `just validate-products` passed with 91 nonblocking
  plausibility warnings.
- `just verify-merges` exited 1 with 1,246 name conflicts and 3,286
  fingerprint issues. `git diff --quiet 3d84470ad9 -- data/merge_yaml`
  confirmed the tracked merged layer was unchanged.
- `TMPDIR="$PWD/.temp/growth-b" UV_NO_SYNC=1 just audit-merge-freshness --json`
  exited 1. It compared 6,325 tracked and 10,786 temporarily regenerated
  records, with 4,276 only in the tracked set, 8,737 only in the fresh
  set and 2,049 changed. These counts match the first checkpoint.
  The cause of the drift remains unresolved. I left the derived files
  untouched.

## Source access

The shared library did not return the selected sources. Drive retrieval
failed without a specific diagnostic. Public provider copies were
inspected and cached in the worktree. Direct JCM downloads timed out.
I read the JCM catalogue pages through the web service. The cited growth
excerpts for those deposits came from cached MediaDive API responses.
No shared copy is claimed.
The DSM 9630 and DSM 21796 detail URLs returned a generic search page,
so those pages supply no evidence.
Source files, logs and proposals stay outside Git.
