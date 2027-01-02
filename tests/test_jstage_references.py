"""Exercise the real DOI lookup chain with made-up HTTP responses only."""

import hashlib

import pytest
import requests
from linkml_reference_validator.models import ReferenceContent, ReferenceValidationConfig
from validate_recipe_references import validate_data

from culturemech.validation.recipe_references import RecipeTextValidator
from culturemech.validation.write_validated import DEFAULT_SCHEMA_PATH

DOI = "10.60369/microresys.25.1_21"
REF = "doi:" + DOI
TITLE = (
    "Community composition of bacteria co-cultivated with microalgae in non-axenic algal cultures"
)
PUBLISHER = "https://www.jstage.jst.go.jp/article/microresys/25/1/25_21/_article/-char/en"
REGISTRIES = [f"https://api.crossref.org/works/{DOI}", f"https://api.datacite.org/dois/{DOI}"]
# On the English page citation_title is Japanese. The English title is in name=title.
PAGE = f"""<html><head>
<meta name="citation_doi" content="{DOI}">
<meta name="citation_title" content="原題">
<meta name="title" content="{TITLE}">
</head></html>"""


@pytest.fixture
def lookup(tmp_path, monkeypatch):
    calls = []
    publisher = requests.Response()
    publisher.url = PUBLISHER
    publisher.status_code = 200
    publisher._content = PAGE.encode()
    publisher._content_consumed = True

    def send(session, request, **kwargs):
        calls.append(request.url)
        if request.url in REGISTRIES:
            miss = requests.Response()
            miss.status_code = 404
            return miss
        assert request.url == PUBLISHER
        assert kwargs["allow_redirects"] is False
        if publisher.status_code is None:
            raise requests.Timeout()
        return publisher

    monkeypatch.setattr(requests.Session, "send", send)
    config = ReferenceValidationConfig(cache_dir=tmp_path, rate_limit_delay=0)
    return RecipeTextValidator(config), calls, publisher


def test_jstage_title_after_both_registry_misses(lookup):
    validator, calls, _ = lookup
    result = validator.validate_title(REF, TITLE, path="references[2].title")
    assert result.is_valid, result.message
    assert calls == [*REGISTRIES, PUBLISHER]
    assert result.reference_id == REF
    assert result.path == "references[2].title"
    assert validator.results == [result]
    assert PUBLISHER in result.message
    assert hashlib.sha256(PAGE.encode()).hexdigest() in result.message
    reference = validator.cache.memory[PUBLISHER]
    assert reference.doi == DOI
    assert reference.title == TITLE
    assert not reference.content
    assert reference.metadata["response_url"] == PUBLISHER
    assert reference.metadata["accessed_at"]
    assert not validator.validate("A quote", REF).is_valid


@pytest.mark.parametrize(
    "body",
    [
        PAGE.replace(DOI, DOI + "0"),
        PAGE.replace("citation_doi", "unrelated"),
        PAGE.replace(TITLE, ""),
        PAGE.replace("</head>", '<meta name="doi" content="10.1234/other"></head>'),
        PAGE.replace("</head>", '<meta name="citation_doi" content="10.1234/other"></head>'),
        "<html>Login required</html>",
    ],
)
def test_missing_or_conflicting_publisher_identity_is_unresolved(lookup, body, tmp_path):
    validator, calls, publisher = lookup
    publisher._content = body.encode()
    assert not validator.validate_title(REF, TITLE).is_valid
    assert calls == [*REGISTRIES, PUBLISHER]
    assert not list(tmp_path.rglob("*.json"))


@pytest.mark.parametrize("status", [None, 404, 503, 302, 200])
def test_unavailable_or_redirected_publisher_stays_unresolved(lookup, status, tmp_path):
    validator, calls, publisher = lookup
    publisher.status_code = status
    if status == 200:
        publisher.url = "https://example.org/redirected"
    assert not validator.validate_title(REF, TITLE).is_valid
    assert calls == [*REGISTRIES, PUBLISHER]
    assert not list(tmp_path.rglob("*.json"))


def test_registry_timeout_is_unresolved_without_an_unverified_retry(lookup, monkeypatch):
    validator, calls, _ = lookup

    def timeout(*args, **kwargs):
        raise requests.Timeout()

    monkeypatch.setattr(requests.Session, "send", timeout)
    result = validator.validate_title(REF, TITLE)
    assert not result.is_valid
    assert "Timeout" in result.message
    assert calls == []


def test_schema_plugin_validates_the_bibliography_entry(lookup):
    validator, calls, _ = lookup
    data = {"name": "fixture", "references": [{"reference": REF, "title": TITLE}]}
    assert not validate_data(data, DEFAULT_SCHEMA_PATH, validator)
    assert calls == [*REGISTRIES, PUBLISHER]
    assert validator.results[0].path == "references[0].title"


def test_title_must_match_even_on_a_cache_hit(lookup):
    validator, calls, _ = lookup
    assert validator.validate_title(REF, TITLE).is_valid
    assert not validator.validate_title(REF, TITLE + " 2").is_valid
    assert calls.count(PUBLISHER) == 1


@pytest.mark.parametrize("title", [TITLE, "Conflicting registry title"])
def test_publisher_cannot_override_a_registry_answer(lookup, monkeypatch, title):
    validator, calls, _ = lookup
    reference = ReferenceContent(reference_id=REF, title=title)
    monkeypatch.setattr(validator.fallback.fetcher, "fetch", lambda ref: reference)
    assert validator.validate_title(REF, TITLE).is_valid == (title == TITLE)
    assert calls == []
