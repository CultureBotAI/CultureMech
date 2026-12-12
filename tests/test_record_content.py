from culturemech.record_content import FACETS, content_vector


def test_flattened_metadata_matches_detail_sections() -> None:
    assert content_vector({}) == "---"
    assert content_vector({"name": "Label", "original_name": "Label", "media_term": "old"}) == "---"
    record = {
        "name": "Label",
        "original_name": "Archive name",
        "media_term": {"term": {"id": "CAT:42"}},
        "curation_history": [{"action": "import"}, {"action": "review", "notes": "PMID:1234"}],
    }
    assert content_vector(record) == "+++"
    assert FACETS.matching({"original": "present", "citations": "present"})(content_vector(record))
    for notes, state in [("doi:10.1234/example", "+"), ("DOI: PMID:0", "-"), ("revised", "-")]:
        assert content_vector({"curation_history": [{"notes": notes}]}) == "--" + state
    assert not FACETS.matching({"original": "unassessed"})(content_vector(record))
