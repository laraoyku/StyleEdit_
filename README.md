# StyleEdit_

A local shopping planner for one person. Rank 20 pieces by style and colour, open photos for details, save favourites, track a bag and schedule an in-app review.

## Start

Open the folder containing app.py in PyCharm. Use a Python 3.12 or 3.13 virtual environment. Stop any previous server with Ctrl+C. In the terminal run

```sh
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8000 and refresh. Photos require internet. The recommendation engine runs locally without credentials.

## Demo

Start with an empty bag and cleared history. Choose Minimal, Black, Any category and €120. Update picks. The black V-neck tee scores 87%. Click its picture and add them to the bag. Check that €100 remains. Open Bag and set a reminder. Restart the server to check that your choices are still there. Reminders show inside the app on refresh. No real orders or messages are sent.

## Implementation

- shop.py fits TF-IDF to style, colour and category. Profile terms occur four times for explicit choices, twice per saved item and once per recent view (last three distinct items). Match is rounded cosine similarity multiplied by 100. With no preferences, ties favour lower prices. Sale percentages are applied before filtering and rounded to whole euros.
- app.py serves the static folder and stores one shared profile in shop.db. Keep the server on localhost. To reset, stop it and rename shop.db. Keep CSV row order stable because row indexes identify products.
- GET /api/recommendations returns the ranked items, profile, catalogue, date and bag total. POST /api/preferences and POST /api/action/{action} update the profile. See http://127.0.0.1:8000/docs for parameters.
- products.csv includes original listing and photo URLs from Everlane, Alo Yoga and Red Dress public product feeds. Each listing links to its source. Images are hosted by third parties and can change. Rights remain with their owners. Use authorised assets for commercial deployment. Prices, discounts and classification labels are demo data.
- Run python -m unittest -v for ten checks. Run python evaluate.py for style hits among the first three results for 30 profiles per budget. Columns are budget, ranked hits, cheapest-first hits and total slots.
