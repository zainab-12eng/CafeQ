import os
import sys

import mongomock
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import db  # noqa: E402
import services as sv  # noqa: E402


@pytest.fixture
def con():
    d = mongomock.MongoClient()["test"]
    db.seed(d)
    return d


def stock(d):
    return d.menu.find_one({"_id": 1})["stock"]


def test_cart_total(con):
    assert sv.cart_total(sv.cart_lines(con, {"1": 2})) == 500


def test_stock_and_tokens(con):
    assert sv.place_order(con, 1, {"1": 2}, "x") == 1
    assert sv.place_order(con, 1, {"1": 1}, "x") == 2
    assert stock(con) == 27


def test_no_overselling(con):
    with pytest.raises(ValueError):
        sv.place_order(con, 1, {"1": 99}, "x")
    assert stock(con) == 30


def test_cancel_restores_stock(con):
    sv.place_order(con, 1, {"1": 2}, "x")
    assert sv.cancel_order(con, 1, 1)
    assert stock(con) == 30
