"""Render CultureMech medium YAMLs to per-record HTML pages.

Walks `data/merge_yaml/merged/*.yaml` (configurable), applies the
Jinja2 template at `src/culturemech/templates/media.html.j2`, writes
output to `pages/media/{slug}.html`.

Idempotent: skips a record when its HTML is fresher than the source YAML AND
was built with the current template+renderer signature (a short hash embedded in
each page). Editing the Jinja template or this renderer changes the signature, so
stale pages are regenerated automatically — no --force needed. Pass --force to
regenerate everything unconditionally.

Phase 2 of the dismech-pattern port; see
../culturebotai-claw/docs/proposals/phase2_culturemech_html_pages_and_qc_dashboard.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, cast
from urllib.parse import quote

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

from culturemech.recipe_ingredients import ingredient_rows
from culturemech.record_links import normalized_records
from culturemech.utils.volume_units import unsupported_volume_fraction

# Make the shared kg_microbe_browser package importable. PYTHONPATH may
# already provide it; sibling-dir fallback covers default `python -m` runs.
# parents[2] is CultureMech repo root; sibling is culturebotai-claw.
for _claw_candidate in (
    Path(__file__).resolve().parents[2].parent / "culturebotai-claw" / "src",
    Path(__file__).resolve().parents[4] / "KG-Hub" / "KG-Microbe" / "culturebotai-claw" / "src",
):
    if _claw_candidate.is_dir():
        sys.path.insert(0, str(_claw_candidate))
        break

try:
    from kg_microbe_browser import build_ingredient_composition_graph
except ImportError:
    COMPOSITION_GRAPHS_AVAILABLE = False

    def build_ingredient_composition_graph(medium: dict, max_ingredients: int = 30) -> str:
        return ""

else:
    COMPOSITION_GRAPHS_AVAILABLE = True


if TYPE_CHECKING:  # the runtime import stays inside the function, see below
    from culturemech.ingredients.chebi_structures import Structure


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_YAML_DIR = REPO_ROOT / "data" / "merge_yaml" / "merged"
DEFAULT_OUT_DIR = REPO_ROOT / "pages" / "media"
DEFAULT_INDEX_DIR = REPO_ROOT / "pages"
TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
TAXONMECH_IDS = Path(__file__).parent / "data/taxonmech_published_ids.txt"

# CURIE → resolver URL templates. Anything not listed → no link.
_CURIE_RESOLVERS = {
    "CHEBI": "https://www.ebi.ac.uk/ols4/ontologies/chebi/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FCHEBI_{}",
    "FOODON": "https://www.ebi.ac.uk/ols4/ontologies/foodon/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FFOODON_{}",
    "ENVO": "https://www.ebi.ac.uk/ols4/ontologies/envo/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FENVO_{}",
    "UBERON": "https://www.ebi.ac.uk/ols4/ontologies/uberon/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FUBERON_{}",
    "NCBITaxon": "https://www.ebi.ac.uk/ols4/ontologies/ncbitaxon/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FNCBITaxon_{}",
    "NCIT": "https://www.ebi.ac.uk/ols4/ontologies/ncit/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FNCIT_{}",
    "GO": "https://www.ebi.ac.uk/ols4/ontologies/go/classes/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FGO_{}",
    "TOGO": "https://togomedium.org/medium/{}",
    "DSMZ": "https://mediadive.dsmz.de/medium/{}",
    "MEDIADIVE": "https://mediadive.dsmz.de/medium/{}",
}


def curie_to_url(curie: str | None) -> str:
    if not curie or ":" not in curie:
        return ""
    prefix, local = curie.split(":", 1)
    template = _CURIE_RESOLVERS.get(prefix)
    if not template:
        return ""
    return template.format(quote(local, safe=""))


@lru_cache(maxsize=1)
def community_links() -> dict[str, str]:
    path = Path(__file__).parent / "data/community-record-links.json"
    if not path.is_file():
        return {}
    return cast(dict[str, str], json.loads(path.read_text())["links"])


def reference_url(value: str) -> str:
    if re.match(r"https?://[^\s<>]+$", value):
        return value
    if re.fullmatch(r"CultureMech:\d{6}", value) and value in normalized_records(REPO_ROOT):
        return (
            "https://culturebotai.github.io/CultureMech/pages/normalized/"
            + value.split(":")[1]
            + ".html"
        )
    if re.fullmatch(r"CommunityMech:\d{6}", value):
        return community_links().get(value, "")
    if re.fullmatch(r"PMID:\d+", value):
        return "https://pubmed.ncbi.nlm.nih.gov/" + value.split(":")[1] + "/"
    if re.match(r"(?i)doi:10\.\d+/\S+$", value):
        return "https://doi.org/" + quote(value[4:], safe="/:()")
    return curie_to_url(value)


def break_at_underscores(value: object) -> Markup:
    """Allow source names and paths to wrap without changing their displayed text."""
    return Markup("_<wbr>").join(str(value).split("_"))


_WEB_ADDRESS = re.compile(r"(https?://[^\s<>]+)", re.I)


def wrap_addresses(value: object) -> Markup:
    """Allow a displayed URL in plain text to wrap, preserving text and escaping."""
    parts = _WEB_ADDRESS.split(str(value))
    for i in range(1, len(parts), 2):
        parts[i] = Markup('<span class="web-address">{}</span>').format(parts[i])
    return Markup("").join(parts)


def identifier_link(value: object) -> Markup:
    text = "" if value is None else str(value)
    url = reference_url(text)
    if url:
        label = wrap_addresses(text) if text == url else text
        return Markup('<a href="{}" rel="noreferrer">{}</a>').format(url, label)
    return Markup('{} <span class="muted">(source link unavailable)</span>').format(text)


_TEXT_RE = re.compile(
    r"https?://[^\s<>]+|(?:CommunityMech|CultureMech|PMID):\d+|DOI:10\.\d+/[^\s<>]+", re.I
)


def linked_text(value: object) -> Markup:
    text = "" if value is None else str(value)
    parts = []
    start = 0
    for match in _TEXT_RE.finditer(text):
        parts.extend([escape(text[start : match.start()]), identifier_link(match.group())])
        start = match.end()
    parts.append(escape(text[start:]))
    return Markup("").join(parts)


def structured(value: object) -> Markup:
    if isinstance(value, dict):
        return Markup('<dl class="kv">{}</dl>').format(
            Markup("").join(
                Markup("<dt>{}</dt><dd>{}</dd>").format(
                    str(k).replace("_", " ").capitalize(), structured(v)
                )
                for k, v in value.items()
                if v is not None and v != [] and v != {}
            )
        )
    if isinstance(value, list):
        return Markup("<ul>{}</ul>").format(
            Markup("").join(Markup("<li>{}</li>").format(structured(v)) for v in value)
        )
    text = "" if value is None else str(value)
    if reference_url(text):
        return identifier_link(text)
    return linked_text(text)


@lru_cache(maxsize=1)
def normalized_source_index() -> dict[str, str]:
    candidates: dict[str, set[str]] = {}
    for identifier, path in normalized_records(REPO_ROOT).items():
        candidates.setdefault(Path(path).stem, set()).add(identifier)
    return {stem: next(iter(ids)) for stem, ids in candidates.items() if len(ids) == 1}


def _source_key(record: dict) -> tuple[str | None, str | None]:
    term = (record.get("media_term") or {}).get("term")
    return record.get("name"), (term or {}).get("id")


@lru_cache(maxsize=1)
def _source_ids(root: Path) -> dict[tuple[str | None, str | None], set[str]]:
    """Index exact names and source IDs only when filenames are insufficient."""
    ids: dict[tuple[str | None, str | None], set[str]] = {}
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    for identifier, path in normalized_records(root).items():
        record = yaml.load((root / path).read_bytes(), Loader=loader)
        if isinstance(record, dict) and record.get("id") == identifier:
            ids.setdefault(_source_key(record), set()).add(identifier)
    return ids


def _contributor(name: str, medium: dict) -> str | None:
    sources = medium.get("merged_from", [])
    if sources.count(name) != 1:
        return None
    canonical = str(medium.get("id", ""))
    path = normalized_records(REPO_ROOT).get(canonical)
    if path and Path(path).stem == name:
        return canonical
    if len(sources) == 1:
        key = _source_key(medium)
        if name != key[0]:
            return None
        return canonical if _source_ids(REPO_ROOT).get(key) == {canonical} else None

    refs = {
        s["source_id"]
        for s in medium.get("synonyms") or []
        if isinstance(s, dict) and s.get("name") == name and s.get("source_id")
    }
    if len(refs) != 1:
        return None
    matches = _source_ids(REPO_ROOT).get((name, refs.pop()), set())
    return next(iter(matches)) if len(matches) == 1 and canonical not in matches else None


def source_observations(medium: dict) -> dict[str, int]:
    """Link observations to their own source, without attributing them to a merge."""
    counts = {}
    for stem in medium.get("merged_from") or []:
        identifier = normalized_source_index().get(str(stem))
        if not identifier:
            continue
        path = REPO_ROOT / normalized_records(REPO_ROOT)[identifier]
        raw = path.read_bytes()
        if b"target_organisms" not in raw:
            continue
        source = yaml.safe_load(raw)
        if not isinstance(source, dict) or source.get("id") != identifier:
            continue
        targets = source.get("target_organisms")
        if isinstance(targets, list) and targets:
            counts[identifier] = len(targets)
    return counts


def normalized_source(value: object, medium: dict | None = None) -> Markup:
    text = str(value)
    identifier = normalized_source_index().get(text)
    if not identifier and medium:
        identifier = _contributor(text, medium)
    if identifier:
        return Markup('<a href="{}">{}</a> <span class="muted">({})</span>').format(
            reference_url(identifier), break_at_underscores(text), identifier
        )
    return Markup('{} <span class="muted">(normalized source unresolved)</span>').format(
        break_at_underscores(text)
    )


_SLUG_RE = re.compile(r"[^A-Za-z0-9._-]+")


def slug_for(medium: dict, source_path: Path) -> str:
    """Return a filesystem-safe CURIE local part or YAML stem."""
    cid = str(medium.get("id") or "")
    candidate = cid.split(":", 1)[1] if ":" in cid else source_path.stem
    slug = _SLUG_RE.sub("_", candidate).strip("._")
    return slug or "recipe"


def safe_mermaid(value: str) -> Markup:
    """Strip the ```mermaid fence from the graph builder's output and
    wrap escaped source in <pre class="mermaid"> for the Mermaid JS init.

    Graph text is derived from imported recipe data.  It must remain text: a
    closing ``</pre>`` in an ingredient label must not become page markup.
    """
    if not value:
        return Markup("")
    s = value.strip()
    if s.startswith("```mermaid"):
        s = s[len("```mermaid") :].lstrip()
    if s.endswith("```"):
        s = s[:-3].rstrip()
    return Markup('<pre class="mermaid">\n') + escape(s) + Markup("\n</pre>")


def cross_mech_ingredient_links(ing: dict | None) -> Markup:
    """Return cross-Mech links for an ingredient entry."""
    if not isinstance(ing, dict):
        return Markup("")
    name = str(ing.get("preferred_term") or "").strip()
    term_id = str((ing.get("term") or {}).get("id") or "").strip()
    if any(c in name for c in "<>\"'") or any(c in term_id for c in "<>\"'"):
        return Markup("")
    query_text = name or term_id
    if not query_text:
        return Markup("")
    q = quote(query_text, safe="")
    mim_url = f"https://culturebotai.github.io/MediaIngredientMech/?q={q}"
    cmm_url = f"https://culturebotai.github.io/CMMMech/pages/chemicals.html?q={q}"
    return Markup(
        '<div class="cross-mech small muted">Cross-Mech: '
        '<a href="{}" rel="noreferrer">MediaIngredientMech</a> &middot; '
        '<a href="{}" rel="noreferrer">CMMMech</a></div>'
    ).format(mim_url, cmm_url)


def published_taxon_ids() -> frozenset[str]:
    try:
        lines = TAXONMECH_IDS.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return frozenset()
    return frozenset(line for line in lines if line and not line.startswith("#"))


def _taxon_link(organisms: object) -> Markup:
    """Link the first published target, or offer a search using an organism name."""
    if not isinstance(organisms, list) or not organisms:
        return Markup("")
    published = published_taxon_ids()
    anchor = Markup(
        '<a href="https://culturebotai.github.io/TaxonMech/pages/{}" rel="noreferrer">{}</a> &middot; '
    )
    label = ""
    for org in organisms:
        if not isinstance(org, dict):
            continue
        term = org.get("term")
        identifier = term.get("id") if isinstance(term, dict) else None
        if isinstance(identifier, str) and identifier in published:
            return anchor.format("taxon.html?id=" + quote(identifier, safe=""), "TaxonMech")
        name = org.get("preferred_term")
        if not label and isinstance(name, str):
            label = name.strip()
    if label:
        return anchor.format("browse.html?q=" + quote(label, safe=""), "Search TaxonMech")
    return Markup("")


def cross_mech_medium_links(medium: dict | None) -> Markup:
    """Return cross-Mech suite links for a medium record."""
    if not isinstance(medium, dict):
        return Markup("")
    mname = str(medium.get("name") or medium.get("preferred_term") or "").strip()
    if not mname or any(c in mname for c in "<>\"'"):
        return Markup("")
    orgs = medium.get("target_organisms") or []
    first_org = ""
    if isinstance(orgs, list) and orgs and isinstance(orgs[0], dict):
        cand = str(orgs[0].get("preferred_term") or "").strip()
        if cand and not any(c in cand for c in "<>\"'"):
            first_org = cand
    ings = ingredient_rows(medium)
    first_ing = ""
    if isinstance(ings, list) and ings and isinstance(ings[0], dict):
        cand = str(ings[0].get("preferred_term") or "").strip()
        if cand and not any(c in cand for c in "<>\"'"):
            first_ing = cand
    q_med = quote(mname, safe="")
    q_ing = quote(first_ing or mname, safe="")
    q_org = quote(first_org or mname, safe="")
    return Markup(
        '<a href="https://culturebotai.github.io/MediaIngredientMech/?q={}" rel="noreferrer">MediaIngredientMech</a> &middot; '
        '<a href="https://culturebotai.github.io/CommunityMech/browser.html?q={}" rel="noreferrer">CommunityMech</a> &middot; '
        '{}<a href="https://culturebotai.github.io/TraitMech/?q={}" rel="noreferrer">TraitMech</a> &middot; '
        '<a href="https://culturebotai.github.io/HabitatMech/?q={}" rel="noreferrer">HabitatMech</a> &middot; '
        '<a href="https://culturebotai.github.io/CMMMech/pages/chemicals.html?q={}" rel="noreferrer">CMMMech</a>'
    ).format(q_ing, q_med, _taxon_link(orgs), q_org, q_med, q_ing)


def make_env(templates_dir: Path = TEMPLATES_DIR) -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(["html", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals["ingredient_rows"] = ingredient_rows
    env.globals["unsupported_volume_fraction"] = unsupported_volume_fraction
    env.globals["curie_to_url"] = curie_to_url
    env.globals["chebi_structure"] = chebi_structure
    env.globals["cross_mech_ingredient_links"] = cross_mech_ingredient_links
    env.globals["cross_mech_medium_links"] = cross_mech_medium_links
    env.filters["safe_mermaid"] = safe_mermaid
    env.filters["identifier_link"] = identifier_link
    env.filters["linked_text"] = linked_text
    env.filters["wrap_addresses"] = wrap_addresses
    env.filters["break_at_underscores"] = break_at_underscores
    env.filters["structured"] = structured
    env.filters["normalized_source"] = normalized_source
    env.filters["reference_url"] = reference_url
    return env


def chebi_structure(ingredient: dict | None) -> Structure | None:
    """Formula and mass for one ingredient, or None.

    Degrades to None rather than raising: a missing structure table must cost
    a column, not the whole publish. The renderer already has a degraded mode
    for the composition graphs and this follows it.
    """
    try:
        from culturemech.ingredients.chebi_structures import structure_for
    except ImportError:  # pragma: no cover - packaging failure
        return None
    try:
        return structure_for(ingredient)
    except Exception:  # noqa: BLE001 - a broken table must not stop the publish
        return None


# Embedded in every rendered page so a template/renderer change forces a
# re-render even when the source YAML is unchanged. The mtime-only skip below
# would otherwise silently no-op a template edit (you'd need --force).
_SIG_MARKER = "<!-- culturemech-build-sig: {} -->"


def build_signature(templates_dir: Path = TEMPLATES_DIR) -> str:
    """sha256 of renderer templates/assets + this source (12 hex chars).

    Folded into the skip decision: if either the Jinja template or the renderer
    changes, the signature changes and stale pages are regenerated.
    """
    h = hashlib.sha256()
    for path in sorted(p for p in templates_dir.rglob("*") if p.is_file()):
        h.update(path.relative_to(templates_dir).as_posix().encode())
        h.update(path.read_bytes())
    for path in (
        REPO_ROOT / "data/culturemech_id_registry.tsv",
        Path(__file__).parent / "data/community-record-links.json",
        TAXONMECH_IDS,
    ):
        if path.is_file():
            h.update(path.read_bytes())
    h.update(Path(__file__).with_name("record_links.py").read_bytes())
    h.update(Path(__file__).with_name("recipe_ingredients.py").read_bytes())
    h.update(Path(__file__).resolve().read_bytes())
    return h.hexdigest()[:12]


def relative_href(from_dir: Path, target: Path) -> str:
    """Return a browser-friendly relative path from a directory to a target."""
    return Path(os.path.relpath(target, start=from_dir)).as_posix()


def browser_for_index(index_dir: Path) -> Path:
    """Locate app/ beside the published pages/ tree, including nested indexes."""
    pages_root = next(
        (parent for parent in (index_dir, *index_dir.parents) if parent.name == "pages"),
        index_dir,
    )
    return pages_root.parent / "app" / "browser.html"


def render_one(
    env: Environment,
    source_path: Path,
    out_dir: Path,
    index_dir: Path,
    build_sig: str,
    force: bool = False,
) -> tuple[str, dict | None, str]:
    """Returns (status, parsed_medium, slug). status is rendered/skipped/error:reason."""
    try:
        with open(source_path) as f:
            medium = yaml.safe_load(f) or {}
    except Exception as e:
        return f"error:{type(e).__name__}", None, ""
    if not isinstance(medium, dict) or not medium.get("id"):
        return "error:no-id", None, ""
    slug = slug_for(medium, source_path)
    out_path = out_dir / f"{slug}.html"
    # A normalized source can change without touching the merged YAML.
    if sources := medium.get("merged_from"):
        links = "".join(normalized_source(source, medium) for source in sources)
        build_sig = hashlib.sha256((build_sig + links).encode()).hexdigest()[:12]
    observations = source_observations(medium)
    if observations:
        # A source can gain or lose observations while the merged YAML stays unchanged.
        build_sig = hashlib.sha256((build_sig + json.dumps(observations)).encode()).hexdigest()[:12]
    if not force and out_path.exists():
        # Skip only when the page is fresher than its YAML AND was built with the
        # current template+renderer signature; a template/renderer edit changes
        # the signature and forces a re-render (mtime alone would miss it).
        if out_path.stat().st_mtime >= source_path.stat().st_mtime:
            try:
                fresh_build = _SIG_MARKER.format(build_sig) in out_path.read_text()
            except OSError:
                fresh_build = False
            if fresh_build:
                return "skipped", medium, slug
    template = env.get_template("media.html.j2")
    # source_path is shown in the footer; render it relative to the repo
    # root when reachable (matches index-link convention) and fall back to a
    # plain absolute string for paths the renderer was invoked on from
    # outside the repo (or via a relative path that doesn't anchor at REPO_ROOT).
    abs_source = source_path.resolve()
    try:
        src_display = str(abs_source.relative_to(REPO_ROOT))
    except ValueError:
        src_display = str(abs_source)
    html = template.render(
        medium=medium,
        source_observations=observations,
        composition_graph=build_ingredient_composition_graph(
            {**medium, "ingredients": ingredient_rows(medium)}
        ),
        source_path=src_display,
        index_href=relative_href(out_path.parent, index_dir / "index.html"),
        style_href=relative_href(out_path.parent, index_dir / "style.css"),
        theme_href=relative_href(out_path.parent, index_dir / "record-theme.js"),
        browser_href=relative_href(out_path.parent, browser_for_index(index_dir)),
        mermaid_init_href=relative_href(out_path.parent, index_dir / "mermaid-init.js"),
    )
    out_path.write_text(html + f"\n{_SIG_MARKER.format(build_sig)}\n")
    return "rendered", medium, slug


# ---------- index page ----------


def write_index(
    env: Environment,
    index_dir: Path,
    page_dir: Path,
    all_records: list[dict],
    *,
    include_content_facets: bool = False,
) -> None:
    """Write an autoescaped index with links relative to its actual layout."""
    from culturemech.record_content import FACETS, content_vector, copy_component

    content_facets = FACETS if include_content_facets else None
    by_cat: dict[str, list[dict[str, str]]] = {}
    for r in all_records:
        cat = r["medium"].get("category") or "uncategorized"
        slug = r["slug"]
        by_cat.setdefault(cat, []).append(
            {
                "id": r["medium"].get("id") or "",
                "layer": "Merged" if r["medium"].get("merged_from") else "Normalized",
                "name": r["medium"].get("name") or r["medium"].get("preferred_term") or slug,
                "href": relative_href(index_dir, page_dir / f"{slug}.html"),
                "content_vector": content_vector(r["medium"]) if content_facets else "",
            }
        )
    groups = [
        (category, sorted(items, key=lambda item: item["name"].lower()))
        for category, items in sorted(by_cat.items())
    ]
    layers = {item["layer"] for _, items in groups for item in items}
    html = env.get_template("index.html.j2").render(
        layer=next(iter(layers)) if len(layers) == 1 else "",
        count=sum(len(items) for _, items in groups),
        groups=groups,
        content_facets=content_facets,
        composition_graphs_available=COMPOSITION_GRAPHS_AVAILABLE,
        growth_review_href=relative_href(
            index_dir, browser_for_index(index_dir).parent.parent / "pages/media_growth_review.html"
        ),
        browser_href=relative_href(index_dir, browser_for_index(index_dir)),
    )
    index_dir.mkdir(parents=True, exist_ok=True)
    if content_facets:
        copy_component(index_dir, ("record-facets.css",))
    (index_dir / "index.html").write_text(html)


def copy_assets(templates_dir: Path, index_dir: Path) -> None:
    """Copy renderer-owned static assets beside the generated index."""
    for name in (
        "style.css",
        "mermaid-init.js",
        "record-theme.js",
        "composition-frame.html",
        "composition-frame.js",
        "composition-frame.css",
    ):
        source = templates_dir / name
        if source.is_file():
            (index_dir / name).write_bytes(source.read_bytes())


def render_pages(
    *,
    yaml_dir: Path | None = None,
    source_files: Sequence[Path] | None = None,
    out_dir: Path = DEFAULT_OUT_DIR,
    index_dir: Path = DEFAULT_INDEX_DIR,
    templates_dir: Path = TEMPLATES_DIR,
    limit: int | None = None,
    force: bool = False,
    include_content_facets: bool = False,
) -> int:
    """Render a directory or an explicit set of recipe files.

    Returns a process-style exit code so Click, argparse, just, and tests share
    exactly the same implementation.
    """
    if source_files:
        files = [Path(path) for path in source_files]
        missing = [path for path in files if not path.is_file()]
        if missing:
            for path in missing[:5]:
                print(f"file not found: {path}", file=sys.stderr)
            return 2
    else:
        yaml_dir = Path(yaml_dir or DEFAULT_YAML_DIR)
        if not yaml_dir.is_dir():
            print(f"yaml-dir not found: {yaml_dir}", file=sys.stderr)
            return 2
        files = sorted(yaml_dir.rglob("*.yaml"))

    if limit is not None:
        files = files[:limit]

    out_dir = Path(out_dir)
    index_dir = Path(index_dir)
    templates_dir = Path(templates_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    index_dir.mkdir(parents=True, exist_ok=True)

    _source_ids.cache_clear()
    env = make_env(templates_dir)
    build_sig = hashlib.sha256(
        (build_signature(templates_dir) + relative_href(out_dir, index_dir)).encode()
    ).hexdigest()[:12]
    print(f"Rendering up to {len(files)} medium pages → {out_dir}")
    if not COMPOSITION_GRAPHS_AVAILABLE:
        print(
            "warning: culturebotai-claw is unavailable; publishing without composition graphs",
            file=sys.stderr,
        )

    rendered = skipped = errors = 0
    successful: list[dict] = []
    for path in files:
        status, medium, slug = render_one(env, path, out_dir, index_dir, build_sig, force=force)
        if status == "rendered":
            rendered += 1
        elif status == "skipped":
            skipped += 1
        else:
            errors += 1
            if errors <= 5:
                print(f"  {path.name}: {status}", file=sys.stderr)
        if medium and slug:
            successful.append({"medium": medium, "slug": slug})

    print(f"  rendered: {rendered}")
    print(f"  skipped:  {skipped}")
    print(f"  errors:   {errors}")
    print("Writing index...")
    write_index(env, index_dir, out_dir, successful, include_content_facets=include_content_facets)
    copy_assets(templates_dir, index_dir)
    print(f"  → {index_dir / 'index.html'}")
    return 0 if errors == 0 else 1


# ---------- CLI ----------


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    source = ap.add_mutually_exclusive_group()
    source.add_argument("--yaml-dir", type=Path)
    source.add_argument(
        "--file",
        dest="source_files",
        type=Path,
        action="append",
        help="render exactly this YAML file; repeat to render multiple files",
    )
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--index-dir", type=Path, default=DEFAULT_INDEX_DIR)
    ap.add_argument(
        "--content-facets",
        action="store_true",
        help="include source-backed record content strips in the normalized browser index",
    )
    ap.add_argument("--template-dir", type=Path, default=TEMPLATES_DIR)
    ap.add_argument(
        "--limit", type=int, default=None, help="render at most N records (smoke testing)"
    )
    ap.add_argument(
        "--force", action="store_true", help="regenerate even when HTML is fresher than YAML"
    )
    args = ap.parse_args(argv)
    return render_pages(
        yaml_dir=args.yaml_dir or DEFAULT_YAML_DIR,
        source_files=args.source_files,
        out_dir=args.out_dir,
        index_dir=args.index_dir,
        templates_dir=args.template_dir,
        limit=args.limit,
        force=args.force,
        include_content_facets=args.content_facets,
    )


if __name__ == "__main__":
    sys.exit(main())
