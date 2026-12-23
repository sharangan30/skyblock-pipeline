# SkyBlock Bazaar data pipeline

Collects a snapshot of every product on the Hypixel SkyBlock Bazaar (a player-run in-game market) from its public REST API, checks the data, and stores it in SQLite. Tests run in GitHub Actions on every push.

## What it does

1. `fetch_bazaar` calls the API and returns the products, or `None` if anything goes wrong.
2. `collect_once` refuses to save a snapshot with 2000 products or fewer (the Bazaar has more than that, so fewer means a bad response).
3. Each product becomes one row: time fetched, product, best bid, best ask, weekly volumes and order counts.
4. Rows go into `bazaar.db`. The primary key `(fetched_at, product)` stops the same snapshot from being saved twice.
5. It counts "crossed" products, where the best bid is above the best ask. A healthy market shouldn't have any, so this flags bad or odd data.

## What the tests check

Run them with `pytest`. None of the tests call the real API.

| Test | What it proves |
| --- | --- |
| `test_fetch_timeout`, `test_fetch_connection_error` | A network failure returns `None` instead of crashing |
| `test_fetch_bad_status` | A status other than 200 returns `None` |
| `test_fetch_success_false` | A response the API marks as failed returns `None` |
| `test_fetch_no_products` | An empty product list returns `None` |
| `test_fetch_good_response` | A good response returns the products |
| `test_crossed`, `test_count_crossed` | Crossed books are detected, and missing prices are never counted as crossed |
| `test_has_enough_products` | The 2000-product minimum, including the exact boundary (2000 fails, 2001 passes) |
| `test_database_after_collect` | After a run, SQL queries find every row, no duplicate snapshots and no missing keys |

The fetch tests replace `requests.get` with a fake (pytest's `monkeypatch`), so each failure can be triggered on demand. Each test was checked by breaking the matching line in `collector.py` and confirming the test fails.

## Run it

```
pip install -r requirements.txt
python collector.py   # collect one snapshot into bazaar.db
pytest                # run the tests
```
