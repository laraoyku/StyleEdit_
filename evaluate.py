from shop import products, recommend

for budget in [40, 80, 120]:
    hits = cheap_hits = count = 0
    for style in sorted({p["style"] for p in products}):
        for colour in sorted({p["colour"] for p in products}):
            ranked = recommend(style, colour, budget)
            cheap = sorted(ranked, key=lambda p: (p["cost"], p["id"]))
            hits += sum(p["style"] == style for p in ranked[:3])
            cheap_hits += sum(p["style"] == style for p in cheap[:3])
            count += 3
    print(budget, hits, cheap_hits, count)
