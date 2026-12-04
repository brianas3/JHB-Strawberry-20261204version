"""jh_products.yaml format checks (contracts/jh_products.schema.json). The entries here are fake test data."""
import yaml

from kb.config import load_config
from kb.products import load_products

FAKE = {"name": "TEST PRODUCT (not real)", "product_line": "test", "active_ingredient": "test ingredient",
        "label_lists_strawberry": True, "label_lists_pest": True, "label_pest_line": "test line",
        "source": {"file": "test.pdf", "page": 1}, "reviewed_by": "test reviewer", "reviewed_on": "2026-10-24",
        "rate": "test rate", "future_field": "kept"}


def load(tmp_path, data):
    path = tmp_path / "jh_products.yaml"
    path.write_text(yaml.safe_dump(data))
    return load_products(load_config(), path)


def test_shipped_table_is_valid_and_empty():
    products, supporting, problems = load_products(load_config())
    assert products == {} and supporting == {} and problems == []


def test_valid_entry_is_kept_with_extra_fields(tmp_path):
    products, _, problems = load(tmp_path, {"products": {"spider_mites": [FAKE]}})
    assert problems == [] and products["spider_mites"][0]["future_field"] == "kept"


def test_bad_entries_are_rejected_with_clear_messages(tmp_path):
    no_review = {k: v for k, v in FAKE.items() if k not in ("reviewed_by", "reviewed_on")}
    no_source = {k: v for k, v in FAKE.items() if k != "source"}
    not_on_label = FAKE | {"name": "pest not on label", "label_lists_pest": False}
    page_only = FAKE | {"name": "no url or file", "source": {"page": 3}}
    products, _, problems = load(tmp_path, {
        "products": {"spider_mites": [no_review, no_source, not_on_label, page_only, FAKE],
                     "whiteflies": [FAKE], "powdery_mildew": [FAKE]}})
    text = "\n".join(problems)
    assert products == {"spider_mites": [FAKE]}                       # only the valid entry survives
    assert "missing 'reviewed_by'" in text and "missing 'source'" in text
    assert "label_lists_pest must be true" in text and "source needs a url or a file" in text
    assert "products.whiteflies: unknown pest_group" in text and "products.powdery_mildew: unknown pest_group" in text


def test_supporting_list_is_separate_and_unknown_keys_are_reported(tmp_path):
    entry = {"name": "TEST SUPPORT (not real)", "use": "plant health", "source": {"url": "https://example.org", "page": 1},
             "reviewed_by": "test reviewer", "reviewed_on": "2026-10-24"}
    products, supporting, problems = load(tmp_path, {"products": {}, "supporting": {"thrips": [entry]}, "extra": 1})
    assert products == {} and supporting == {"thrips": [entry]}
    assert problems == ["jh_products.yaml: unknown top-level key 'extra'"]


def test_advisor_shows_only_validated_products():
    from kb.advisor import Advisor
    adv = Advisor.__new__(Advisor)
    adv.products = {"spider_mites": [FAKE]}
    assert adv._products("spider_mites")["jh_products"] == [FAKE]
    assert adv._products("thrips") == {"jh_products": [],
                                       "jh_products_note": "JH Biotech product recommendations are pending JH review."}
