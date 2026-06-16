import sqlite3

DB_NAME = "restaurants.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        city TEXT,
        rating REAL,
        review_count INTEGER,
        sentiment_score REAL,
        hidden_gem_score REAL,
        lat REAL,
        lon REAL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER,
        review_text TEXT,
        sentiment REAL
    )
    """)

    conn.commit()
    conn.close()


def insert_restaurant(name, city, rating, review_count, sentiment_score, hidden_gem_score, lat, lon):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO restaurants (
        name, city, rating, review_count,
        sentiment_score, hidden_gem_score,
        lat, lon
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, city, rating, review_count,
          sentiment_score, hidden_gem_score,
          lat, lon))

    conn.commit()
    conn.close()


def city_exists(city):
    """Check if a city has been loaded by matching the city column exactly."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM restaurants WHERE LOWER(city) = LOWER(?) LIMIT 1", (city,))
    row = cur.fetchone()
    conn.close()
    return row is not None


def get_all_restaurants():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM restaurants ORDER BY hidden_gem_score DESC")
    rows = cur.fetchall()

    conn.close()
    return rows


def get_restaurants_by_city(city):
    """Return all restaurants whose city matches exactly (case-insensitive)."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM restaurants
    WHERE LOWER(city) = LOWER(?)
    ORDER BY hidden_gem_score DESC
    """, (city,))

    rows = cur.fetchall()
    conn.close()
    return rows


def search_restaurants(query):
    """Search restaurants by name only."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM restaurants
    WHERE LOWER(name) LIKE LOWER(?)
    ORDER BY hidden_gem_score DESC
    """, (f"%{query}%",))

    rows = cur.fetchall()
    conn.close()
    return rows


def get_restaurant_by_id(rid):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM restaurants WHERE id = ?", (rid,))
    row = cur.fetchone()

    conn.close()
    return row


def get_reviews_by_restaurant(rid):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM reviews WHERE restaurant_id = ?", (rid,))
    rows = cur.fetchall()

    conn.close()
    return rows


def insert_review(rid, text, sentiment):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO reviews (restaurant_id, review_text, sentiment)
    VALUES (?, ?, ?)
    """, (rid, text, sentiment))

    conn.commit()
    conn.close()
