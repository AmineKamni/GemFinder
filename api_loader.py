import requests
import re
from textblob import TextBlob

from db import init_db, insert_restaurant, insert_review, city_exists

init_db()


def clean_name(name):
    name = name.split(",")[0]
    name = re.sub(r"[^a-zA-ZÀ-ÿ0-9'&\- ]", "", name)
    return " ".join(name.split()).strip()


def fetch_city_coords(city):
    """Get the latitude/longitude of a city to use as a search anchor."""
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": city,
        "format": "json",
        "limit": 1,
        "featuretype": "city"
    }
    headers = {"User-Agent": "HiddenGemApp/1.0"}
    results = requests.get(url, params=params, headers=headers).json()
    if results:
        return float(results[0]["lat"]), float(results[0]["lon"])
    return None, None


def fetch_restaurants(city):
    """
    Fetch actual restaurants in a city using Nominatim's amenity search,
    anchored by the city's coordinates with a viewbox radius.
    """
    lat, lon = fetch_city_coords(city)

    if lat is None:
        return []

    delta = 0.15
    viewbox = f"{lon - delta},{lat + delta},{lon + delta},{lat - delta}"

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "amenity": "restaurant",
        "format": "json",
        "limit": 30,
        "viewbox": viewbox,
        "bounded": 1        
    }
    headers = {"User-Agent": "HiddenGemApp/1.0"}
    return requests.get(url, params=params, headers=headers).json()


def sentiment(text):
    return TextBlob(text).sentiment.polarity


def generate_reviews(name):
    return [
        f"Amazing food at {name}",
        f"Great service at {name}",
        f"Nice atmosphere at {name}"
    ]


def hidden_gem_score(rating, sentiment, review_count):
    import math
    return rating * 30 + sentiment * 50 - math.log(review_count + 1) * 10


def load(city="Rabat"):
    if city_exists(city):
        print(f"City '{city}' already loaded, skipping fetch.")
        return

    print(f"Fetching restaurants for: {city}")
    data = fetch_restaurants(city)

    if not data:
        print(f"No results found for city: {city}")
        return

    for r in data:
        name = clean_name(r.get("display_name", "Unknown"))
        if not name:
            continue

        lat = r.get("lat")
        lon = r.get("lon")

        reviews = generate_reviews(name)
        sentiments = [sentiment(x) for x in reviews]

        avg_sentiment = sum(sentiments) / len(sentiments)
        rating = 4.0 + (avg_sentiment * 0.5)
        review_count = len(reviews)

        score = hidden_gem_score(rating, avg_sentiment, review_count)

        restaurant_id = insert_restaurant(
            name,
            city,        
            rating,
            review_count,
            avg_sentiment,
            score,
            lat,
            lon
        )

        for rtext, s in zip(reviews, sentiments):
            insert_review(restaurant_id, rtext, s)

    print(f"Done loading {len(data)} restaurants for {city}")


if __name__ == "__main__":
    load("Rabat")
    print("Done")
