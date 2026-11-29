
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone

# Sources de données Yahoo Finance


MARKETS = {
    "bitcoin": "BTC-USD",
    "ethereum": "ETH-USD",
    "solana": "SOL-USD",
"chainlink": "LINK-USD",
"bittensor": "TAO22974-USD",
    "sp500": "^GSPC",
    "nasdaq": "^IXIC",
    "cac40": "^FCHI",
    "gold": "GC=F",
    "silver": "SI=F",
    "oil": "CL=F",
    "eurusd": "EURUSD=X"
}



def get_market_data(symbol):
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        + urllib.parse.quote(symbol, safe="")
        + "?range=1d&interval=5m"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    result = data["chart"]["result"][0]
    meta = result["meta"]

    # Dernier cours disponible
    price = meta.get("regularMarketPrice")

    if price is None:
        prices = result["indicators"]["quote"][0]["close"]
        valid_prices = [p for p in prices if p is not None]

        if not valid_prices:
            raise ValueError("Aucun cours disponible")

        price = valid_prices[-1]

    price = float(price)

    # Clôture de la séance précédente
    previous_close = (
        meta.get("chartPreviousClose")
        or meta.get("previousClose")
    )

    change = None
    change_percent = None

    if previous_close is not None and float(previous_close) != 0:
        previous_close = float(previous_close)
        change = price - previous_close
        change_percent = (change / previous_close) * 100

    return {
        "value": round(price, 4),
        "previous_close": (
            round(previous_close, 4)
            if previous_close is not None else None
        ),
        "change": (
            round(change, 4) if change is not None else None
        ),
        "change_percent": (
            round(change_percent, 2)
            if change_percent is not None else None
        )
    }



def get_crypto_global_data():
    url = "https://api.coingecko.com/api/v3/global"

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))

    global_data = result["data"]

    # Récupération du Fear & Greed Index
    fear_greed_value = None
    fear_greed_classification = "Indisponible"

    try:
        fear_url = "https://api.alternative.me/fng/?limit=1&format=json"

        fear_request = urllib.request.Request(
            fear_url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(fear_request, timeout=20) as response:
            fear_result = json.loads(response.read().decode("utf-8"))

        fear_data = fear_result["data"][0]

        fear_greed_value = int(fear_data["value"])
        fear_greed_classification = fear_data["value_classification"]

    except Exception as error:
        print("Erreur Fear & Greed :", error)

    return {
        "total_market_cap_usd": round(
            global_data["total_market_cap"]["usd"], 2
        ),
        "btc_dominance": round(
            global_data["market_cap_percentage"]["btc"], 2
        ),
        "total_volume_24h_usd": round(
            global_data["total_volume"]["usd"], 2
        ),
        "change_percent_24h": round(
            global_data["market_cap_change_percentage_24h_usd"], 2
        ),
        "fear_greed_value": fear_greed_value,
        "fear_greed_classification": fear_greed_classification
    }


def main():
    data = {
        "updated": datetime.now(timezone.utc).isoformat(),
        "source": "Yahoo Finance",
        "markets": {}
    }
    
    try:
        data["crypto_global"] = get_crypto_global_data()
        print(
            "Capitalisation crypto :",
            data["crypto_global"]["total_market_cap_usd"]
        )

    except Exception as error:
        data["crypto_global"] = {
            "total_market_cap_usd": None,
            "change_percent_24h": None,
            "status": "error",
            "message": str(error)
        }
        print("Erreur données crypto :", error)


    for name, symbol in MARKETS.items():
        try:
            market = get_market_data(symbol)

            data["markets"][name] = {
                **market,
                "status": "ok",
                "symbol": symbol
            }

            print(
                name,
                ":",
                market["value"],
                "Variation :",
                market["change_percent"]
            )

        except Exception as error:
            data["markets"][name] = {
                "value": None,
                "previous_close": None,
                "change": None,
                "change_percent": None,
                "status": "error",
                "message": str(error)
            }

            print("Erreur", name, ":", error)

    with open("market_data.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print("Fichier market_data.json créé.")


if __name__ == "__main__":
    main()
