"""Small gzip fixtures for the graph-vector cache. No projection or external source."""

import gzip
import hashlib
import os
import pickle

import numpy as np
import pytest

from culturemech.embedding.loader import EmbeddingLoader


def _source(path, row="1\t0"):
    text = f"node\tx\ty\nCHEBI:1\t{row}\nFOODON:1\t2\t3\n"
    path.write_bytes(gzip.compress(text.encode(), mtime=0))


def _load(path, **options):
    return EmbeddingLoader.load_embeddings(
        path, ["CHEBI"], cache_dir=path.parent / "cache", **options
    )


def test_replacement_with_same_size_and_time_uses_new_vectors(tmp_path):
    path = tmp_path / "vectors.tsv.gz"
    _source(path)
    before = path.stat()
    first = _load(path)
    assert list(first) == ["CHEBI:1"]
    np.testing.assert_array_equal(first["CHEBI:1"], [1, 0])

    _source(path, "0\t1")
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
    assert path.stat().st_size == before.st_size
    np.testing.assert_array_equal(_load(path)["CHEBI:1"], [0, 1])


def test_legacy_pickle_cannot_be_promoted(tmp_path):
    path = tmp_path / "vectors.tsv.gz"
    _source(path)
    stat = path.stat()
    old = f"{path.name}|{stat.st_size}-{int(stat.st_mtime)}|CHEBI"
    tag = hashlib.sha1(old.encode()).hexdigest()[:12]
    cache = tmp_path / "cache"
    cache.mkdir()
    legacy = cache / f"CHEBI__{tag}_embeddings.pkl"
    stale = pickle.dumps({"CHEBI:1": np.array([9, 9])})
    legacy.write_bytes(stale)
    np.testing.assert_array_equal(_load(path)["CHEBI:1"], [1, 0])
    assert legacy.read_bytes() == stale


def test_cache_is_reused_but_rejects_other_vector_bytes(tmp_path, monkeypatch):
    path = tmp_path / "vectors.tsv.gz"
    _source(path)
    _load(path)
    (cache,) = (tmp_path / "cache").iterdir()
    with monkeypatch.context() as patch:
        patch.setattr(EmbeddingLoader, "_load_from_source", lambda *_: pytest.fail("cache miss"))
        np.testing.assert_array_equal(_load(path)["CHEBI:1"], [1, 0])

    original = cache.read_bytes()
    vector = np.array([1, 0], dtype=np.float32).tobytes()
    assert original.count(vector) == 1
    cache.write_bytes(original.replace(vector, np.array([8, 9], dtype=np.float32).tobytes()))
    np.testing.assert_array_equal(_load(path)["CHEBI:1"], [1, 0])


def test_failed_parse_or_cache_write_preserves_last_valid_cache(tmp_path, monkeypatch):
    path = tmp_path / "vectors.tsv.gz"
    _source(path)
    _load(path)
    (cache,) = (tmp_path / "cache").iterdir()
    before = cache.read_bytes()
    _source(path, "bad\t0")
    with pytest.raises(ValueError):
        _load(path)
    assert cache.read_bytes() == before

    def broken_dump(_obj, stream, **_kwargs):
        stream.write(b"partial")
        raise OSError("no space")

    _source(path)
    monkeypatch.setattr(pickle, "dump", broken_dump)
    np.testing.assert_array_equal(_load(path, force_reload=True)["CHEBI:1"], [1, 0])
    assert list(cache.parent.iterdir()) == [cache]
    assert cache.read_bytes() == before


def test_misplaced_cache_for_another_prefix_is_rejected(tmp_path):
    path = tmp_path / "vectors.tsv.gz"
    _source(path)
    _load(path)
    (chebi,) = (tmp_path / "cache").iterdir()
    food = EmbeddingLoader.load_embeddings(path, ["FOODON"], cache_dir=chebi.parent)
    assert list(food) == ["FOODON:1"]
    (other,) = (entry for entry in chebi.parent.iterdir() if entry != chebi)
    chebi.write_bytes(other.read_bytes())
    assert list(_load(path)) == ["CHEBI:1"]


def test_cache_binds_the_open_stream_if_the_path_changes(tmp_path, monkeypatch):
    path = tmp_path / "vectors.tsv.gz"
    replacement = tmp_path / "next.tsv.gz"
    _source(path)
    _source(replacement, "0\t1")
    original_hash = hashlib.sha256(path.read_bytes()).digest()
    parse = EmbeddingLoader._load_from_source

    def replace_before_parsing(stream, prefixes):
        replacement.replace(path)
        return parse(stream, prefixes)

    with monkeypatch.context() as patch:
        patch.setattr(EmbeddingLoader, "_load_from_source", replace_before_parsing)
        np.testing.assert_array_equal(_load(path)["CHEBI:1"], [1, 0])

    (cache,) = (tmp_path / "cache").iterdir()
    assert cache.read_bytes().startswith(original_hash)
    np.testing.assert_array_equal(_load(path)["CHEBI:1"], [0, 1])
    assert cache.read_bytes().startswith(hashlib.sha256(path.read_bytes()).digest())
