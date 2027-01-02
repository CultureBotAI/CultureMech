"""UTEX product page regression fixtures. All responses are synthetic."""

from unittest.mock import Mock

import pytest
import requests
from linkml_reference_validator.models import ReferenceValidationConfig
from validate_recipe_references import validate_data

from culturemech.validation import recipe_references as rr
from culturemech.validation.write_validated import DEFAULT_SCHEMA_PATH

URL = "https://utex.org/products/bold-basal-medium"
TITLE = "Bold's medium"
SUFFIX = " | UTEX Culture Collection of Algae"
PAGE = f"""
<link rel="canonical" href="{URL}">
<title>Bold&#39;s medium{SUFFIX}</title>
<table>
<tr><th>#</th><th>Component</th><th>Amount</th>
<th>Stock Solution Concentration</th><th>Final Concentration</th></tr>
<tr><td>1</td><td>H<sub>2</sub>O</td><td>2.5 mL</td><td>10 mM</td><td>1 mM</td></tr>
<tr><td>2</td><td>Example</td><td>3 mg</td><td></td><td></td></tr>
</table>
<script>H2O 25 mL</script>
"""


@pytest.fixture
def validator(tmp_path, monkeypatch):
    def offline(*args, **kwargs):
        pytest.fail("Unexpected network access")

    monkeypatch.setattr(requests.Session, "get", offline)
    config = ReferenceValidationConfig(cache_dir=tmp_path, rate_limit_delay=0)
    cache = rr.RecipeSourceCache(config)
    response = requests.Response()
    response.url = URL
    response.status_code = 200
    response._content = PAGE.encode()
    response._content_consumed = True
    cache.session.get = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", cache.session.get)
    return rr.RecipeTextValidator(config, cache=cache)


def test_title_without_site_suffix_or_table(validator):
    validator.cache.session.get.return_value._content = b"<title>Bold&#39;s medium</title>"
    result = validator.validate_title("url:" + URL, TITLE)
    assert result.is_valid, result.message


@pytest.mark.parametrize("title", [TITLE, TITLE + SUFFIX])
def test_decoded_title_through_schema_and_cached_product(validator, title):
    data = {"name": "Example", "references": [{"reference": URL, "title": title}]}
    assert not validate_data(data, DEFAULT_SCHEMA_PATH, validator)
    assert validator.results[0].path == "references[0].title"
    assert validator.validate_title("url:" + URL, title).is_valid
    assert not validator.validate_title(URL, "Changed").is_valid
    validator.cache.session.get.assert_called_once()


@pytest.mark.parametrize(
    "title", ["", "Bold medium", "bold's medium", "Bold&#39;s medium", TITLE + " | UTEX"]
)
def test_display_title_is_exact(validator, title):
    assert not validator.validate_title(URL, title).is_valid


@pytest.mark.parametrize(
    "page",
    [
        PAGE.replace("&#39;", "&amp;#39;"),
        PAGE.replace(SUFFIX, " | Another site"),
        PAGE.replace(URL, URL + "-other"),
        PAGE + "<title>Extra</title>",
    ],
)
def test_wrong_page_or_double_encoding(validator, page):
    validator.cache.session.get.return_value._content = page.encode()
    assert not validator.validate_title(URL, TITLE).is_valid


def test_stock_title_does_not_require_a_table(validator):
    validator.cache.session.get.return_value._content = (
        PAGE.split("<table>")[0] + "<p>Stock description.</p>"
    ).encode()
    assert validator.validate_title(URL, TITLE).is_valid


def test_saved_explicit_liter_header_keeps_the_same_column_order(validator):
    # The second five-column layout in the saved UTEX tables (MES-Volvox).
    validator.cache.session.get.return_value._content = PAGE.replace(
        "Final Concentration", "Final Concentration Per 1 Liter"
    ).encode()
    assert validator.validate("H2O 2.5 mL 10 mM 1 mM", URL, expected_title=TITLE).is_valid
    assert not validator.validate("H2O 2.5 mL 1 mM 10 mM", URL, expected_title=TITLE).is_valid


def test_changed_header_is_not_compatible_evidence(validator):
    validator.cache.session.get.return_value._content = PAGE.replace(
        "Stock Solution Concentration", "Strength"
    ).encode()
    assert not validator.validate("H2O 2.5 mL", URL, expected_title=TITLE).is_valid


def test_joint_check_keeps_formula_digits_and_columns(validator):
    quote = "H2O 2.5 mL 10 mM 1 mM"
    assert validator.validate(quote, URL, expected_title=TITLE).is_valid
    assert not validator.validate(quote, URL, expected_title="Another medium").is_valid


@pytest.mark.parametrize(
    "quote",
    [
        "H3O 2.5 mL",
        "H2O 25 mL",
        "5 mL",
        "H2O 2.5 mg",
        "H2O -2.5 mL",
        "H2O 2.5 mL 1 mM 10 mM",
        "1 mM 2 Example",
    ],
)
def test_title_alone_cannot_approve_a_wrong_excerpt(validator, quote):
    assert not validator.validate(quote, URL, expected_title=TITLE).is_valid


def test_excerpt_only_still_uses_the_existing_validator(validator):
    validator.fallback.validate = Mock()
    assert validator.validate("Excerpt", URL) is validator.fallback.validate.return_value
    validator.cache.session.get.assert_not_called()


def test_redirect_is_not_title_evidence(validator):
    validator.cache.session.get.return_value.url = URL + "-other"
    assert not validator.validate_title(URL, TITLE).is_valid


@pytest.mark.parametrize(
    "url", [URL + "?id=1", URL + "/extra", URL.replace(".org", ".org.example")]
)
def test_other_urls_keep_their_validator(validator, url):
    validator.fallback.validate_title = Mock()
    assert validator.validate_title(url, TITLE) is validator.fallback.validate_title.return_value
    validator.cache.session.get.assert_not_called()
