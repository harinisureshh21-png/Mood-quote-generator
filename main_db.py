# main_db.py
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
import requests
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import SessionLocal, engine, Base
from models import Quote as QuoteModel

# create DB tables (for demo; in prod use Alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mood Quote Service (DB)")

ZEN_QUOTES_URL = "https://zenquotes.io/api/random"

# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class QuoteOut(BaseModel):
    id: int
    quote: str
    author: str | None
    created_at: str

    class Config:
        orm_mode = True

@app.post("/quote/fetch", response_model=QuoteOut)
def fetch_and_store_quote(db: Session = Depends(get_db)):
    """
    Fetch a new quote from external API then store it in local DB and return it.
    """
    try:
        resp = requests.get(ZEN_QUOTES_URL, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        item = data[0]
        text = item.get("q", "")
        author = item.get("a", "Unknown")
        q = QuoteModel(quote=text, author=author, source="zenquotes")
        db.add(q)
        db.commit()
        db.refresh(q)
        return q
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail="Failed to fetch quote from external API") from e

@app.get("/quotes/random", response_model=QuoteOut)
def get_random_quote(db: Session = Depends(get_db)):
    """
    Return a random stored quote from the DB. If DB empty, returns 404.
    """
    q = db.query(QuoteModel).order_by(func.random()).first()
    if not q:
        raise HTTPException(status_code=404, detail="No stored quotes. Call POST /quote/fetch first.")
    return q

@app.get("/quotes/{quote_id}", response_model=QuoteOut)
def get_quote_by_id(quote_id: int, db: Session = Depends(get_db)):
    q = db.query(QuoteModel).filter(QuoteModel.id == quote_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Quote not found")
    return q
