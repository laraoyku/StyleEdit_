import json
import sqlite3
from pathlib import Path
from datetime import date

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from shop import products, recommend, total

root = Path(__file__).parent
app = FastAPI(title="StyleEdit_")
app.mount("/static", StaticFiles(directory=root / "static"), name="static")
database = root / "shop.db"


def load():
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, data TEXT)")
        row = db.execute("SELECT data FROM profile WHERE id=1").fetchone()
    if row:
        return json.loads(row[0])
    return dict(style="Minimal", colour="", category="", budget=120, deals=False,
                cart=[], likes=[], views=[], reminder="")


def save(state):
    with sqlite3.connect(database) as db:
        db.execute("INSERT OR REPLACE INTO profile VALUES (1, ?)", (json.dumps(state),))


@app.get("/")
def home():
    return FileResponse(root / "static/index.html")


@app.get("/api/recommendations")
def recommendations():
    state = load()
    options = state.copy()
    options.pop("reminder")
    return dict(profile=state, items=recommend(**options), catalogue=products,
                spent=total(state["cart"]), today=date.today().isoformat())


@app.post("/api/preferences")
def preferences(style: str, colour: str, category: str, budget: int, deals: bool):
    state = load()
    if budget < total(state["cart"]):
        raise HTTPException(400, "Remove an item before lowering the budget.")
    state.update(style=style, colour=colour, category=category, budget=budget, deals=deals)
    save(state)
    return {"ok": True}


@app.post("/api/action/{action}")
def change(action: str, i: int = 0, day: date | None = None):
    state = load()
    if not 0 <= i < len(products):
        raise HTTPException(404, "Unknown product")
    cart, likes, views = state["cart"], state["likes"], state["views"]
    if action == "add":
        if i not in cart:
            if total(cart + [i]) > state["budget"]:
                raise HTTPException(400, "This item exceeds the remaining budget.")
            cart.append(i)
    elif action == "remove":
        if i in cart:
            cart.remove(i)
        if not cart:
            state["reminder"] = ""
    elif action == "like":
        if i in likes:
            likes.remove(i)
        else:
            likes.append(i)
    elif action == "view":
        if i in views:
            views.remove(i)
        views.append(i)
        state["views"] = views[-3:]
    elif action == "clear":
        likes.clear()
        views.clear()
    elif action == "schedule":
        if day and (not cart or day < date.today()):
            raise HTTPException(400, "Choose today or a later date for a non-empty bag.")
        state["reminder"] = day.isoformat() if day else ""
    else:
        raise HTTPException(400, "Unknown action")
    save(state)
    return {"ok": True}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
