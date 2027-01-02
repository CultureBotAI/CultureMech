# Normalized text map

The landing page and record browser use `pages/text-map/`. Search by name or ID,
or link directly with `?q=CultureMech%3A012616`. The merged map at
`app/text_map.html` keeps its own projection, controls and build recipes.

## Between projections

Pages runs `uv run python scripts/stage_text_map.py` after rendering normalized
pages. It checks the saved generation without a model and joins its coordinates
to the current catalogue by CultureMech ID. It updates names and links, drops
removed records and makes newly added records searchable under **Not yet mapped**.
New records get positions on the next refresh.

The map date is the UTC projection date. Coverage counts current IDs that have
a point. A changed record still counts toward coverage. The change count tracks
differences in the text used for embedding or the map category, excluding edits
only to curation history and references. Positions still reflect the earlier text.

Publication stops if the saved files disagree, a record lacks its rendered page,
or coverage drops below the minimum set in `MIN_COVERAGE_PERCENT` in
`src/culturemech/text_map_site.py`. The boundary itself passes. The staged
`points.json` matches the visible points. For changed records it also carries
`projected_text_sha256` for the text behind the coordinates. The staged manifest
keeps the original vector receipt under `source_manifest`.

## When to refresh

Refresh after a large import, when many descriptions have changed, or when
coverage approaches the publication minimum. A small rename can wait.

From the repository root, run `just refresh-text-map` for CPU or
`just refresh-text-map mps` for Apple Metal. This exports the current records,
reuses matching vectors, projects the full map, verifies it against the inputs
and cache, and updates the derived-file inventory. Commit the new directory
under `data/text_map/`, its `current.json` pointer and the inventory together.
The recipe leaves your Git index alone. Pages stages the viewer during deployment.

The separate Python 3.13 environment is locked in `conf/embedding-runtime/`.
The pinned `BAAI/bge-large-en-v1.5` snapshot specified by `MODEL_REVISION` in
`scripts/embedding_pipeline.py` must be in the local Hugging Face cache.
The encoder reads up to 512 tokens per record. Local inputs and vectors stay
in `.temp/text-map/`. Reuse requires the same encoder profile, ID and text hash.
