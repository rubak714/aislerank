"""The search page from the outside, with keyword search only, so no model is needed."""

import pytest
from fastapi.testclient import TestClient

from aislerank import web
from aislerank.keyword import KeywordIndex


@pytest.fixture
def page(monkeypatch):
    monkeypatch.setattr(web, "load_methods", lambda products: {"keyword": KeywordIndex(products)})
    with TestClient(web.app) as client:
        yield client


def test_the_health_check_and_the_page(page):
    assert page.get("/health").json()["status"] == "ok"
    assert "One search, two methods" in page.get("/").text
    assert page.get("/static/page.js").status_code == 200


def test_a_search_brings_fitting_products_best_first(page):
    answer = page.get("/api/search", params={"q": "cordless jump rope", "limit": 3}).json()
    products = answer["methods"][0]["products"]
    assert len(products) == 3
    assert "jump rope" in products[0]["text"].lower()


def test_unknown_words_bring_an_empty_list_and_no_random_products(page):
    answer = page.get("/api/search", params={"q": "qqqxyzzy"}).json()
    assert answer["methods"][0]["products"] == []


@pytest.mark.parametrize("params", [{}, {"q": ""}, {"q": "!!!"}, {"q": "a" * 201}])
def test_a_search_that_makes_no_sense_is_refused(page, params):
    assert page.get("/api/search", params=params).status_code == 422
    assert page.get("/api/search", params={"q": "shoe", "limit": 10**6}).status_code == 422
