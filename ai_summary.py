def generate_summary(restaurant, reviews):

    keywords = set()

    for r in reviews:
        text = r["review_text"].lower()

        if "food" in text:
            keywords.add("good food")
        if "service" in text:
            keywords.add("friendly service")
        if "atmosphere" in text:
            keywords.add("nice atmosphere")
        if "cheap" in text:
            keywords.add("affordable")

    return f"""
This restaurant is considered a hidden gem because:
- Rating is {restaurant['rating']}
- Strong customer satisfaction
- Highlights: {', '.join(keywords) if keywords else 'overall great experience'}
"""