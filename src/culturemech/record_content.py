"""Record-level catalogue documentation shared by the browser and static index."""

import re
from pathlib import Path

from culturemech.claw_facets.facets import STATES, Facets, verify

COMPONENT = Path(__file__).with_name("claw_facets")
PROFILE = {
    "version": 1,
    "features": [
        {"key": "identifier", "short": "ID", "label": "External record identifier"},
        {"key": "original", "short": "Name", "label": "Distinct original name"},
        {"key": "citations", "short": "Tag", "label": "PMID or DOI tags in curation notes"},
    ],
}
FACETS = Facets(PROFILE)
STATE_LABELS = {name: label for name, _, label in STATES.values()}
PUBLICATION_TAG = re.compile(r"\b(?:PMID:[1-9][0-9]*\b|DOI:10\.\d{4,9}/[^\s<>]+)", re.I)


def content_vector(record: dict) -> str:
    media_term = record.get("media_term")
    term = media_term.get("term") if isinstance(media_term, dict) else None
    original = record.get("original_name")
    indicators = (
        isinstance(term, dict) and bool(str(term.get("id") or "").strip()),
        bool(original and original != record.get("name")),
    )
    history = record.get("curation_history", [])
    tag = "-"
    if not isinstance(history, list):
        tag = "?"
    else:
        for event in history:
            if not isinstance(event, dict) or not isinstance(event.get("notes", ""), str):
                tag = "?"
            elif PUBLICATION_TAG.search(event.get("notes", "")):
                tag = "+"
                break
    return "".join("+" if recorded else "-" for recorded in indicators) + tag


def copy_component(directory: Path, names: tuple[str, ...]) -> None:
    verify(COMPONENT)
    for name in names:
        (directory / name).write_bytes((COMPONENT / name).read_bytes())
