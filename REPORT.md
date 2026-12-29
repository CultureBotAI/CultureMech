# Slice C growth evidence

Work is in progress on `research/growth-examples-c-20261228`, based on `3d84470ad9`. The initial PubMed pass added **0 examples** and changed **0 recipes**. No candidates were left in REVIEW.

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

Per the slice instructions, independent collection evidence in archaea is the next priority. The remaining PubMed offsets have not been run.
