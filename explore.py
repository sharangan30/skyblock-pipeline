import requests

# Getting the data from Hypixel's API
url = "https://api.hypixel.net/skyblock/bazaar"
response = requests.get(url)
print(response.status_code)

data = response.json()
# print(data.keys())

# Dictionaries are a better way to store data since they are memory efficient, faster lookup and built-in operations 
products = data["products"]
# print(type(products))

# prints the number of items in the bazaar
# print(len(products))

# Prints all the items in the bazaar
# print(products.keys())

# print(list(products.keys())[1])

# Checks if NULL_ATOM is in products Note: in checks the keys so no need to check product.keys()
# print("NULL_ATOM" in products)


MIN_WEEKLY_VOLUME = 100
MAX_SPREAD = 50

def qs(product, data = products):
    return data[product]["quick_status"]

def spread_percentage(buy_price, sell_price):
    # sellprice = 0 would give us a 100% spread which is inaccurate just meaning that its an item no one is willing to put a buy order for
    if (sell_price == 0):
        return None
    try:
        return ((buy_price - sell_price)/buy_price)*100
    except ZeroDivisionError:
        return None

def top_of_the_book_spread(product, data = products):
    sell_summary = data[product]["sell_summary"]
    buy_summary = data[product]["buy_summary"]
    if not sell_summary or not buy_summary:
        return None
    best_bid = sell_summary[0]["pricePerUnit"]
    best_ask = buy_summary[0]["pricePerUnit"]
    return spread_percentage(best_ask, best_bid)

spreads = []

for products_ID in products:
    status = qs(products_ID)
    spread = top_of_the_book_spread(products_ID)
    if (spread != None) and (status["sellMovingWeek"] > MIN_WEEKLY_VOLUME) and (status["buyMovingWeek"] > MIN_WEEKLY_VOLUME) and spread < MAX_SPREAD:
        spreads.append((spread, products_ID))

spreads.sort(reverse=True)
print(spreads[:5])


print(qs("ENCHANTMENT_BUG_BLENDER_1"))
print(products["ENCHANTMENT_BUG_BLENDER_1"]["sell_summary"][:5])


# one thing to note we need to know how often are orders coming up

for product_id in products:
    if not products[product_id]["sell_summary"]:
        print(product_id)