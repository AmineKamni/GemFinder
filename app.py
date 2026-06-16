from flask import Flask, render_template, request, abort

from db import (
    init_db,
    get_all_restaurants,
    get_restaurant_by_id,
    get_restaurants_by_city,
    search_restaurants,
    get_reviews_by_restaurant,
    city_exists
)

from ai_summary import generate_summary
from api_loader import load as load_city

app = Flask(__name__)

init_db()


@app.route("/")
def home():
    q = request.args.get("q", "").strip()
    restaurants = []
    search_type = None 

    if q:
        if not city_exists(q):
            load_city(q)

        city_results = get_restaurants_by_city(q)

        if city_results:
            restaurants = city_results
            search_type = "city"
        else:
            restaurants = search_restaurants(q)
            search_type = "name"
    else:
        restaurants = get_all_restaurants()

    return render_template(
        "index.html",
        restaurants=restaurants,
        search_query=q,
        search_type=search_type
    )


@app.route("/restaurant/<int:rid>")
def restaurant_detail(rid):

    restaurant = get_restaurant_by_id(rid)
    if not restaurant:
        abort(404)

    reviews = get_reviews_by_restaurant(rid)
    summary = generate_summary(restaurant, reviews)

    return render_template(
        "restaurant.html",
        restaurant=restaurant,
        reviews=reviews,
        summary=summary
    )


if __name__ == "__main__":
    app.run(debug=True)
