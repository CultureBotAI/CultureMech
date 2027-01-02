# Normalized text map

The landing page and record browser use `pages/text-map/`. A search can be shared with
`?q=CultureMech%3A012616`. The existing `app/text_map.html` view is still the merged
catalogue with its original projection and colour controls. Its `just embed` and
`just embed-map` recipes have a different input.

## Regenerate the normalized map

Run from the repository root. The adapter needs the standard CultureMech environment.
Encoding and projection use the separate locked Python 3.13 environment in
`conf/embedding-runtime/`. The commands assume the pinned snapshot of `BAAI/bge-large-en-v1.5`
is already in the local Hugging Face cache. Its revision is `MODEL_REVISION` in
`scripts/embedding_pipeline.py`. The model reads at most 512 tokens per record.
Long descriptions can therefore leave later fields out of the vector.

```sh
mkdir -p .temp/text-map
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
uv run python -m culturemech.text_map_inputs --output .temp/text-map/input.jsonl
uv run --project conf/embedding-runtime --frozen python scripts/embedding_pipeline.py embed --device mps --batch-size 16 \
  --input .temp/text-map/input.jsonl --cache .temp/text-map/vectors.sqlite \
  --profile-output .temp/text-map/profile.json
uv run --project conf/embedding-runtime --frozen python scripts/embedding_pipeline.py project --input .temp/text-map/input.jsonl \
  --cache .temp/text-map/vectors.sqlite --profile .temp/text-map/profile.json --output data/text_map
uv run --project conf/embedding-runtime --frozen python scripts/embedding_pipeline.py check --input .temp/text-map/input.jsonl \
  --cache .temp/text-map/vectors.sqlite --output data/text_map
uv run python scripts/stage_text_map.py
```

This generation used Apple Metal (`mps`),
sentence-transformers 6.0.0, torch 2.14.0, transformers 5.17.0, tokenizers 0.23.2,
NumPy 2.3.5, PaCMAP 0.9.1, numba 0.63.1, scikit-learn 1.8.0 and faiss-cpu 1.15.0.
Use `--device cpu` elsewhere. A change of encoder profile creates a separate set
of cache entries. The cache reuses a vector only when the profile, record ID
and input text checksum agree.

Stage after rendering `pages/normalized/`. Pages CI performs only the last step for
the map. It exports current inputs again, checks the selected generation and the
viewer built from those points, checks each destination and refuses partial coverage.
A change to map inputs requires a fresh generation. A viewer-only change requires
projection and staging again, with cached vectors. Keep the selected directory
and `current.json` in `data/text_map/`. The cache, JSONL and staged pages stay local.
