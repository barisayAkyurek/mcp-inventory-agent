import pytest

from server import database
from server.seed_data import seed_data
from server.tools.product_tools import search_products, find_alternatives
from server.tools.stock_tools import check_stock, get_critical_stock
from server.tools.supplier_tools import get_supplier_offers
from server.tools.order_tools import (
    validate_order_plan,
    create_order,
    get_order_status
)


@pytest.fixture(autouse=True)
def setup_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database, "DB_PATH", tmp_path / "test.db"
    )
    seed_data()


def test_search_products():
    assert search_products("Laptop")[0]["id"] == 1


def test_find_alternatives():
    assert len(find_alternatives(1)) > 0


def test_check_stock():
    assert check_stock(1)["stock_status"] == "critical"


def test_critical_stock():
    assert len(get_critical_stock()) == 4


def test_supplier_offers():
    assert len(get_supplier_offers(1)) == 2


def test_validate_order_plan():
    result = validate_order_plan(1, 1, 2, 50000, 5)
    assert result["valid"] is True


def test_invalid_budget():
    result = validate_order_plan(1, 1, 2, 1000, 5)
    assert result["valid"] is False


def test_create_order():
    result = create_order(1, 1, 2, 50000, 5, True)
    assert result["status"] == "pending"


def test_order_status():
    order = create_order(1, 1, 2, 50000, 5, True)
    result = get_order_status(order["order_id"])
    assert result["quantity"] == 2


def test_order_without_confirmation():
    with pytest.raises(ValueError):
        create_order(1, 1, 2, 50000, 5, False)


def test_invalid_product():
    with pytest.raises(ValueError):
        check_stock(999)