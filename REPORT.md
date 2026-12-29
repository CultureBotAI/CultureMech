# Slice B growth evidence

The assigned interval is bacterial offsets 4800–9599, inclusive, at
`3d84470ad97751a3003a76ec968cbaa0ed969646`. The proposal script's
`iter_recipes(None, None, {'bacterial'}, 4800, 4800)` returned 4,800 files
in 48 batches of 100. The first file is `ird_marine_desulfovibrio_medium_3.yaml`
and the last is `mediadive_6154_Mail_sol_C30.yaml`.

## Progress

Batch 4800–4899 is in progress. Through offset 4805, the six proposal
files contain three candidates, all left at `REVIEW`. No examples have
been added and no normalized records have changed at this checkpoint.
The first five proposal files contain no candidates. PubMed returned
valid search responses with zero matches for those queries.

## Rejected near misses

All three hits below matched the words “isolation medium” for
`CultureMech:007150` (MediaDB 252), a defined liquid formulation.

| PMID | Reason for exclusion |
| --- | --- |
| [35066396](https://pubmed.ncbi.nlm.nih.gov/35066396/) | The named strains have explicit outcomes on a new chromogenic solid medium. The abstract does not establish a match to MediaDB 252 or a variant of it. |
| [16346171](https://pubmed.ncbi.nlm.nih.gov/16346171/) | The abstract leaves the isolate unnamed and attributes the doubling time to supplemented media. Neither side can be pinned to this record. |
| [35103809](https://pubmed.ncbi.nlm.nih.gov/35103809/) | The study pools sponge isolates across seven agars. The abstract does not link a specified strain to this medium. |

## Commands and validation

- Before edits, `just validate-growth` exited 0. The resulting TSV contained
  1,192 checks with 311 `MISSING_CACHE`, 820 `MISSING_REFERENCE`,
  61 `NO_EVIDENCE` and zero snippet mismatches. These counts match the
  owner's baseline. A private copy is retained for row-level comparison.
- `just propose-growth --category bacterial --offset 4800 --limit 100 --retmax 1 --rate 0.5 --apply --write-empty`
  runs serially with a local response check for HTTP 429 and repeated
  unusable responses. The check distinguishes a valid zero count from
  a missing response body.

## Source access

The shared catalogue lookup for `source:mediadive:medium-strains-765-json`
returned no local record. Drive retrieval returned a generic failure.
No shared copy is claimed. Source files, logs and proposals stay outside Git.
