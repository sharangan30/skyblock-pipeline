import sqlite3
import requests
import collector

def test_crossed():
    assert collector.is_crossed(10,5) 
    assert not collector.is_crossed(5,10) 
    assert not collector.is_crossed(None, 10) 
    assert not collector.is_crossed(10, None) 
    assert not collector.is_crossed(None, None) 

def test_count_crossed():
    rows1 = [
    ("t1", "A", 5.0, 10.0, 1, 1, 1, 1),
    ("t1", "B", 1.0, 2.0, 1, 1, 1, 1),
    ("t1", "C", 100.0, 101.0, 1, 1, 1, 1)
    ]
    rows2 = [
    ("t1", "A", 10.0, 5.0, 1, 1, 1, 1),     # crossed
    ("t1", "B", 1.0, 2.0, 1, 1, 1, 1),      # fine
    ("t1", "C", 101.0, 100.0, 1, 1, 1, 1),  # crossed
    ]
    assert collector.count_crossed(rows1) == 0
    assert collector.count_crossed(rows2) == 2

def test_has_enough_products():
    test_dict1 = {}
    for i in range(2200):
        key = i
        value = i
        test_dict1[key] = value
    test_dict2 = {}
    for i in range(1000):
        key = i
        value = i
        test_dict2[key] = value
    test_dict3 = {}
    for i in range(2000):
        key = i
        value = i
        test_dict3[key] = value
    test_dict4 = {}
    for i in range(2001):
            key = i
            value = i
            test_dict4[key] = value
    assert collector.has_enough_products(test_dict1)
    assert not collector.has_enough_products(test_dict2)
    assert not collector.has_enough_products(test_dict3)
    assert collector.has_enough_products(test_dict4)


# fetch_bazaar failure tests: each one swaps out requests.get with a fake,
# so no test ever calls the real Hypixel API

class FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self.data = data

    def json(self):
        return self.data

def use_fake_get(monkeypatch, fake_get):
    monkeypatch.setattr(collector.requests, "get", fake_get)

def test_fetch_timeout(monkeypatch):
    def fake_get(url, timeout):
        raise requests.exceptions.Timeout()
    use_fake_get(monkeypatch, fake_get)
    assert collector.fetch_bazaar() is None

def test_fetch_connection_error(monkeypatch):
    def fake_get(url, timeout):
        raise requests.exceptions.ConnectionError()
    use_fake_get(monkeypatch, fake_get)
    assert collector.fetch_bazaar() is None

def test_fetch_bad_status(monkeypatch):
    def fake_get(url, timeout):
        return FakeResponse(503, {"success": True, "products": {"A": {}}})
    use_fake_get(monkeypatch, fake_get)
    assert collector.fetch_bazaar() is None

def test_fetch_success_false(monkeypatch):
    def fake_get(url, timeout):
        return FakeResponse(200, {"success": False, "products": {"A": {}}})
    use_fake_get(monkeypatch, fake_get)
    assert collector.fetch_bazaar() is None

def test_fetch_no_products(monkeypatch):
    def fake_get(url, timeout):
        return FakeResponse(200, {"success": True, "products": {}})
    use_fake_get(monkeypatch, fake_get)
    assert collector.fetch_bazaar() is None

def test_fetch_good_response(monkeypatch):
    products = {"A": {"sell_summary": [], "buy_summary": []}}
    def fake_get(url, timeout):
        return FakeResponse(200, {"success": True, "products": products})
    use_fake_get(monkeypatch, fake_get)
    assert collector.fetch_bazaar() == products


# SQL checks: run collect_once on fake data in a temporary folder,
# then query the database for things that must never happen

def fake_products(count):
    products = {}
    for i in range(count):
        products[f"ITEM_{i}"] = {
            "sell_summary": [{"pricePerUnit": 10.0}],
            "buy_summary": [{"pricePerUnit": 11.0}],
            "quick_status": {"sellMovingWeek": 1, "buyMovingWeek": 1,
                             "sellOrders": 1, "buyOrders": 1},
        }
    return products

def test_database_after_collect(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(collector, "fetch_bazaar", lambda: fake_products(2001))
    collector.collect_once()

    con = sqlite3.connect("bazaar.db")
    cur = con.cursor()
    total = cur.execute("SELECT COUNT(*) FROM bazaar").fetchone()[0]
    duplicates = cur.execute(
        "SELECT COUNT(*) FROM (SELECT fetched_at, product FROM bazaar "
        "GROUP BY fetched_at, product HAVING COUNT(*) > 1)").fetchone()[0]
    missing = cur.execute(
        "SELECT COUNT(*) FROM bazaar WHERE product IS NULL OR fetched_at IS NULL").fetchone()[0]
    con.close()

    assert total == 2001
    assert duplicates == 0
    assert missing == 0
