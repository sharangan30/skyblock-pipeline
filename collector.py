import requests
from datetime import datetime, timezone
import sqlite3
import sys 

MIN_PRODUCTS = 2000

def fetch_bazaar():
    url = "https://api.hypixel.net/skyblock/bazaar"

    try:
        response = requests.get(url, timeout = 10)
    except requests.exceptions.RequestException as error:
        print(f"Bazaar fetch failed:  {error}")
        return None

    if response.status_code != 200:
        print(f"Bazaar fetch failed: status code {response.status_code}")
        return None

    data = response.json()

    if not data.get("success"):
        print("Bazaar fetch failed: API did not report success")
        return None

    products = data.get("products")

    if not products:
        print("Bazaar fetch failed: response had no products")
        return None

    return products

def best_bid_ask(product, data):
    sell_summary = data[product]["sell_summary"]
    buy_summary = data[product]["buy_summary"]
    best_bid = None
    best_ask = None
    if sell_summary:
        best_bid = sell_summary[0]["pricePerUnit"]
    if buy_summary:
        best_ask = buy_summary[0]["pricePerUnit"]

    return best_bid, best_ask

def is_crossed(bid_price, ask_price):
    if bid_price is None or ask_price is None:
        return False
    else:
        return bid_price > ask_price

def has_enough_products(data):
    return len(data) > MIN_PRODUCTS

def count_crossed(rows):
    # Change these if we ever reorder the columns
    BID = 2
    ASK = 3
    count = 0
    for info in rows:
        if is_crossed(info[BID], info[ASK]):
            count += 1
    return count

def make_row(product, data, fetched_at):
    status = data[product]["quick_status"]
    bid_price, ask_price = best_bid_ask(product, data)
    insta_sell_week = status["sellMovingWeek"]
    insta_buy_week = status["buyMovingWeek"]
    bid_orders = status["sellOrders"]
    ask_orders = status["buyOrders"]
    row = (fetched_at, product, bid_price, ask_price, insta_sell_week, insta_buy_week, bid_orders, ask_orders)
    return row

def collect_once():
    products = fetch_bazaar()
    if products is None:
            sys.exit(1)
    if not has_enough_products(products):
        print(f"Error: collected only {len(products)} expected {MIN_PRODUCTS} exiting...")
        sys.exit(1)
    
    fetched_at = datetime.now(timezone.utc).isoformat()
    
    con = sqlite3.connect("bazaar.db")
    cur = con.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS bazaar(fetched_at TEXT, product TEXT, bid_price REAL, ask_price REAL, insta_sell_week INTEGER, insta_buy_week INTEGER, bid_orders INTEGER, ask_orders INTEGER, PRIMARY KEY (fetched_at, product))")
    rows = []
    for products_ID in products:
        row = make_row(products_ID, products, fetched_at)
        rows.append(row)

    cur.executemany("INSERT INTO bazaar VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    con.commit()
    con.close()

    print(f"crossed: {count_crossed(rows)} of {len(rows)}") 

if __name__ == "__main__":
    collect_once()
    con = sqlite3.connect("bazaar.db")
    cur = con.cursor()
    print(cur.fetchone())
    con.close()