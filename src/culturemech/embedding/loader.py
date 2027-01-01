"""Load KG-Microbe vectors and verify the local cache against the compressed source."""

import gzip
import hashlib
import json
import pickle
import tempfile
from pathlib import Path
from typing import BinaryIO

import numpy as np
from tqdm import tqdm

# Change this when parsing, filtering or the on-disk representation changes.
_POLICY = "gzip-tsv-float32-startswith-v1"
_DIGEST_SIZE = hashlib.sha256().digest_size


def _digest(stream: BinaryIO, binding: bytes = b"") -> bytes:
    """Hash from the current position without buffering a second copy of the vectors."""
    digest = hashlib.sha256(binding)
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    return digest.digest()


class _SourceReader:
    """Hash exactly the compressed bytes consumed by the gzip parser."""

    def __init__(self, stream: BinaryIO):
        self.stream = stream
        self.digest = hashlib.sha256()

    def read(self, size: int = -1) -> bytes:
        block = self.stream.read(size)
        self.digest.update(block)
        return block


class EmbeddingLoader:
    """Load and cache KG-Microbe node embeddings."""

    @staticmethod
    def load_embeddings(
        embeddings_path: Path,
        node_prefixes: list[str] | None = None,
        cache_dir: Path | None = None,
        force_reload: bool = False,
    ) -> dict[str, np.ndarray]:
        """Read the requested node prefixes, bypassing cache reuse on force_reload."""
        if node_prefixes is None:
            node_prefixes = [
                "CHEBI",
                "NCBITaxon",
                "mediadive.medium",
                "mediadive.solution",
                "FOODON",
                "mediadive.ingredient",
                "mediadive.compound",
            ]

        cache_dir = cache_dir or Path(".umap_cache")
        policy = json.dumps([_POLICY, sorted(set(node_prefixes))]).encode()
        # The filename just locates a candidate. Neither it nor file metadata proves identity.
        tag = hashlib.sha256(policy + embeddings_path.name.encode()).hexdigest()
        cache_file = cache_dir / f"graph-{tag}.pkl"
        with embeddings_path.open("rb") as source:
            if not force_reload and cache_file.is_file():
                cached = EmbeddingLoader._try_load_from_cache(cache_file, policy, _digest(source))
                if cached is not None:
                    print(f"✓ Loaded {len(cached):,} embeddings from cache")
                    return cached
                source.seek(0)

            print(f"Loading embeddings from {embeddings_path}...")
            reader = _SourceReader(source)
            embeddings = EmbeddingLoader._load_from_source(reader, node_prefixes)

        EmbeddingLoader._save_to_cache(cache_file, policy, reader.digest.digest(), embeddings)
        print(f"✓ Loaded {len(embeddings):,} embeddings")
        return embeddings

    @staticmethod
    def _try_load_from_cache(
        cache_file: Path, policy: bytes, source_digest: bytes
    ) -> dict[str, np.ndarray] | None:
        """Verify both digests before unpickling a trusted local cache."""
        try:
            with cache_file.open("rb") as stream:
                if stream.read(_DIGEST_SIZE) != source_digest:
                    return None
                expected = stream.read(_DIGEST_SIZE)
                if expected != _digest(stream, policy + source_digest):
                    return None
                stream.seek(2 * _DIGEST_SIZE)
                return pickle.load(stream)
        except (OSError, EOFError, pickle.PickleError, ValueError, ImportError) as exc:
            print(f"⚠ Cache load failed: {exc}")
            return None

    @staticmethod
    def _load_from_source(source: _SourceReader, node_prefixes: list[str]) -> dict[str, np.ndarray]:
        """Read the TSV once. A failed parse never reaches the cache writer."""
        embeddings: dict[str, np.ndarray] = {}
        prefixes = tuple(node_prefixes)
        with gzip.open(source, "rt", encoding="utf-8") as stream:
            next(stream)  # Header
            for line in tqdm(stream, desc="Loading embeddings"):
                node_id, embedding = EmbeddingLoader._parse_embedding_line(line)
                if node_id.startswith(prefixes):
                    embeddings[node_id] = embedding
        return embeddings

    @staticmethod
    def _parse_embedding_line(line: str) -> tuple[str, np.ndarray]:
        """Parse a single line from embeddings TSV."""
        parts = line.strip().split("\t")
        node_id = parts[0]
        embedding = np.array([float(x) for x in parts[1:]], dtype=np.float32)
        return node_id, embedding

    @staticmethod
    def _save_to_cache(
        cache_file: Path, policy: bytes, source_digest: bytes, embeddings: dict[str, np.ndarray]
    ) -> None:
        """Install the source hash, bound payload checksum and pickle as a single file."""
        temporary = None
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=cache_file.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(source_digest)
                stream.write(bytes(_DIGEST_SIZE))
                pickle.dump(embeddings, stream, protocol=pickle.HIGHEST_PROTOCOL)
                stream.seek(2 * _DIGEST_SIZE)
                checksum = _digest(stream, policy + source_digest)
                stream.seek(_DIGEST_SIZE)
                stream.write(checksum)
            temporary.replace(cache_file)
        except (OSError, pickle.PickleError) as exc:
            print(f"⚠ Cache save failed: {exc}")
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
