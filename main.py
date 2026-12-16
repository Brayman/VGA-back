from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json
import os

app = FastAPI()

# Разрешаем запросы с фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "ratings.json"

class Rating(BaseModel):
    id: int
    name: str
    score: float
    released: Optional[str] = None
    background_image: Optional[str] = None

def load_ratings():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_ratings(ratings):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(ratings, f, ensure_ascii=False, indent=2)

@app.get("/ratings")
def get_ratings():
    return load_ratings()

@app.post("/ratings")
def add_rating(rating: Rating):
    ratings = load_ratings()
    # Если уже есть — обновляем
    for i, r in enumerate(ratings):
        if r["id"] == rating.id:
            ratings[i] = rating.dict()
            save_ratings(ratings)
            return rating
    ratings.append(rating.dict())
    save_ratings(ratings)
    return rating

@app.delete("/ratings/{game_id}")
def delete_rating(game_id: int):
    ratings = load_ratings()
    new_ratings = [r for r in ratings if r["id"] != game_id]
    if len(new_ratings) == len(ratings):
        raise HTTPException(status_code=404, detail="Игра не найдена")
    save_ratings(new_ratings)
    return {"ok": True}