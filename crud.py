# crud.py
import requests
import random
from sqlalchemy.orm import Session
from models import Mood, Quote
from typing import List

ZEN_QUOTES_ALL = "https://zenquotes.io/api/quotes"   # returns many quotes

def get_mood_by_name(db: Session, name: str):
    return db.query(Mood).filter(Mood.name == name).first()

def create_mood(db: Session, name: str, keywords: List[str]):
    m = Mood(name=name, keywords=keywords)
    db.add(m); db.commit(); db.refresh(m)
    return m

def store_quote(db: Session, text: str, author: str | None, mood: Mood | None, source="zenquotes"):
    q = Quote(quote=text, author=author, mood=mood, source=source)
    db.add(q); db.commit(); db.refresh(q)
    return q

def random_stored_quote_for_mood(db: Session, mood_name: str):
    m = get_mood_by_name(db, mood_name)
    if not m:
        return None
    qs = db.query(Quote).filter(Quote.mood_id == m.id).all()
    if not qs:
        return None
    return random.choice(qs)

def fetch_and_store_matching_quotes(db: Session, mood_name: str, max_store=10):
    """Fetch many quotes externally, filter by mood keywords, store matches (up to max_store)."""
    m = get_mood_by_name(db, mood_name)
    if not m:
        return []
    try:
        resp = requests.get(ZEN_QUOTES_ALL, timeout=8)
        resp.raise_for_status()
        all_quotes = resp.json()
    except Exception:
        return []
    keywords = [k.lower() for k in (m.keywords or [])]
    matches = []
    for item in all_quotes:
        text = item.get("q", "")
        author = item.get("a", "Unknown")
        low = text.lower()
        if any(kw in low for kw in keywords):
            q = store_quote(db, text, author, m, source="zenquotes")
            matches.append(q)
            if len(matches) >= max_store:
                break
    return matches
