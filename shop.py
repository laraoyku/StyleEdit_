import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

with Path(__file__).with_name("products.csv").open(encoding="utf8") as file:
    products = list(csv.DictReader(file))

fields = ["style", "colour", "category"]
for i, item in enumerate(products):
    item["id"] = i
    item["cost"] = round(int(item["price"]) * (100 - int(item["sale"])) / 100)
    item["tags"] = " ".join(item[key] for key in fields)

vectorizer = TfidfVectorizer()
matrix = vectorizer.fit_transform([p["tags"] for p in products])


def total(cart):
    return sum(products[i]["cost"] for i in cart)


def recommend(style, colour, budget, cart=(), likes=(), views=(), category="", deals=False):
    profile = [style, colour] * 4
    for i in likes:
        profile.extend([products[i]["tags"]] * 2)
    for i in views[-3:]:
        profile.append(products[i]["tags"])

    query = vectorizer.transform([" ".join(profile)])
    scores = cosine_similarity(query, matrix)[0]
    remaining = budget - total(cart)
    options = []
    for p in products:
        if p["id"] in cart or p["cost"] > remaining:
            continue
        if category and p["category"] != category:
            continue
        if deals and p["sale"] == "0":
            continue
        options.append(dict(p, match=round(100 * scores[p["id"]]) if query.nnz else None))
    return sorted(options, key=lambda p: (-scores[p["id"]], p["cost"]))
