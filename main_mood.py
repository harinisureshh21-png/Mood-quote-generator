# main_mood.py
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import SessionLocal, engine, Base
from schemas import MoodCreate, MoodOut, QuoteOut
import crud, models
import typing

# Quick demo: create tables if not using Alembic
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mood Quotes (DB-backed)")

# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create default moods (call once)
DEFAULT_MOODS = {
    "happy": ["joy","smile","happiness","fun","love"],
    "sad": ["hope","overcome","strength","tears","loss"],
    "motivated": ["success","goal","hard work","dream","courage"],
    "relaxed": ["peace","calm","nature","quiet","rest"]
}

@app.post("/moods/init", response_model=typing.List[MoodOut])
def init_moods(db: Session = Depends(get_db)):
    created = []
    for name, keywords in DEFAULT_MOODS.items():
        existing = crud.get_mood_by_name(db, name)
        if not existing:
            m = crud.create_mood(db, name, keywords)
            created.append(m)
        else:
            created.append(existing)
    return created

@app.get("/mood/{mood_name}", response_model=QuoteOut)
def get_mood_quote(mood_name: str, db: Session = Depends(get_db)):
    mood_name = mood_name.lower()
    # 1) try random stored
    q = crud.random_stored_quote_for_mood(db, mood_name)
    if q:
        return q
    # 2) try fetching & storing matches from external API
    matches = crud.fetch_and_store_matching_quotes(db, mood_name, max_store=5)
    if matches:
        return matches[0]  # return first stored match
    raise HTTPException(status_code=404, detail=f"No quotes found for mood '{mood_name}'. Try POST /quote/fetch?mood={mood_name}")

@app.post("/quote/fetch", response_model=typing.List[QuoteOut])
def fetch_and_store(mood: str = Query(..., description="Mood name to fetch for"), db: Session = Depends(get_db)):
    mood = mood.lower()
    m = crud.get_mood_by_name(db, mood)
    if not m:
        raise HTTPException(status_code=404, detail=f"Mood '{m}' not found. Call /moods/init or POST /moods to create.")
    matches = crud.fetch_and_store_matching_quotes(db, mood, max_store=10)
    if not matches:
        raise HTTPException(status_code=502, detail="No matches found from external service or external API failed.")
    return matches

@app.get("/quotes/random", response_model=QuoteOut)
def random_any_quote(db: Session = Depends(get_db)):
    q = db.query(models.Quote).order_by(func.random()).first()
    if not q:
        raise HTTPException(status_code=404, detail="No quotes stored yet.")
    return q

@app.get("/quotes", response_model=typing.List[QuoteOut])
def list_quotes(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(models.Quote).offset(skip).limit(limit).all()
