# Previewing permanent MIM record IDs in the CultureMech resolver

The [unpublished MIM trial](https://github.com/CultureBotAI/MediaIngredientMech/pull/2180)
adds a final `mim_id` column to the seven-field label CSV. CultureMech at
`29d3ffd95860c5fc2a4daab23c302c240f199474` rejects that header. The offline
[comparison](../scripts/adhoc/preview_mim_ids.py) for [#865](https://github.com/CultureBotAI/CultureMech/issues/865)
checks the raw rejection, validates the eight fields, preserves the ordered
record IDs and passes the seven resolution fields through the existing reader.
The reader still checks ambiguity, row groups and rejected redirects.
A historical record ID identifies the owner of that row, including rejected
records. It has no authority to assign an ingredient to a graph node.

The comparison leaves the packaged contract, label index and resolver unchanged.
A production refresh still needs the final released artifact, its matching
registry, review of source bindings and a versioned reader contract.

## Run on the frozen rehearsal only

The preview pins the resolver from [#806](https://github.com/CultureBotAI/CultureMech/pull/806).
That revision adds the `SOURCE_CONFLICT` result. The occurrence pipeline
checks source evidence separately. A label comparison here cannot resolve
the conflicting JCM1503 evidence or authorize a new assignment.

Set `TRIAL` to the unsigned MIM CSV with SHA-256
`67b00f367594c4ad5c113915ca0148b821740c3bcb61e501614a9a3681f7ab69`.
It came from the native MIM list exporter at
`51586049c001bfbe578949523257aed3f2328c00` with the proposed 31 aliases.
Use the MIM [history and permanent ID procedure](https://github.com/CultureBotAI/MediaIngredientMech/blob/e9aeb3dd09a8de1718c66a9468c1e04101dc6d48/docs/CULTUREMECH_BINDING_HISTORY.md)
to locate the full `source-mentions.tsv` and `references.tsv` files. These
private rehearsal inputs are outside this checkout. The preview checks
their exact digests, the packaged CSV and the resolver source. Select a new
unused output directory per run. Run from CultureMech in its Python environment.

```sh
uv run python scripts/adhoc/preview_mim_ids.py --candidate "$TRIAL" --check
uv run python scripts/adhoc/preview_mim_ids.py --candidate "$TRIAL" --pilot \
  --mentions "$MENTIONS" --references "$REFERENCES" --output "$WORK/pilot"
```

Check that `pilot/effects.tsv` contains one held vitamin K3 case with five
positive mentions, the same CHEBI:28869 answer and assignment disabled.
The case includes two solution descriptions. Inspect it before the full replay.

```sh
uv run python scripts/adhoc/preview_mim_ids.py --candidate "$TRIAL" --full \
  --mentions "$MENTIONS" --references "$REFERENCES" --output "$WORK/full"
cmp "$WORK/pilot/index-rows.tsv" "$WORK/full/index-rows.tsv"
```

## Interpret the output

Each `effects.tsv` entry groups mentions by original source case, role and
resolver result. A case can produce more than one entry when individual
recipes have different local identifiers. Use the mentions column for totals.
All prior grounding fields are replayed against each original ingredient
descriptor. Separate variant holds lack a resolvable descriptor in this
table and remain in the separate MIM held-mention ledger. The summary records
the inputs and output hashes. The row ledger preserves the record ID and
mapping status at each one-based CSV data position.

| Target comparison | Positive mentions | Context only |
|---|---:|---:|
| Same nonempty identifier | 200,471 | 154 |
| Different nonempty identifier | 4,778 | 2 |
| Newly answered | 892 | 0 |
| Lost answer | 326 | 0 |
| Empty under both indexes | 3,317 | 7 |

The packaged reader and preview can give the same identifier for different
reasons. In the [held-source example](https://github.com/CultureBotAI/CultureMech/issues/867),
206 Lipoate and Nicotinate mentions keep the old acid ID through a local
fallback after the index stops supplying those synonyms. Four others switch
to CHEBI:32544. A supported source decision and a supported SSSOM assertion
must be evaluated separately. Among previously supported positive cases,
108 PIPES mentions and 16 clarified rumen fluid mentions switch targets.
Review each before use. No historical decision is propagated by the preview.

The full replay produced `effects.tsv` SHA-256
`92032c4f9af61bff2e3dd761f1b2143238f3b7c894c3ba2d388f29c1e7da7073`
and `index-rows.tsv` SHA-256
`c150536cb22202c6fc22fb753ea8afc41e112e7a0940936bff87583db048380b`.
