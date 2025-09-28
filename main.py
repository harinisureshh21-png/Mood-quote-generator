# main.py
from fastapi import FastAPI, HTTPException, Query, Depends
from pydantic import BaseModel
import requests
import random
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from database import get_db
from models import MoodQuote
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse

app = FastAPI(title="Mood Quote Service")

ZEN_QUOTES_URL = "https://zenquotes.io/api/random"
templates = Jinja2Templates(directory="templates")


# Define mood categories (optional static quotes)
MOOD_CATEGORIES = {
    "happy": [
        "Happiness is not something ready made. It comes from your own actions. – Dalai Lama",
        "Count your age by friends, not years. Count your life by smiles, not tears. – John Lennon",
        "The purpose of our lives is to be happy. – Dalai Lama"
    ],
    "sad": [
        "Tears come from the heart and not from the brain. – Leonardo da Vinci",
        "Every human walks around with a certain kind of sadness. – Taraji P. Henson",
        "Heavy hearts, like heavy clouds in the sky, are best relieved by the letting of a little water. – Christopher Morley"
    ],
    "motivated": [
        "The future depends on what you do today. – Mahatma Gandhi",
        "Don’t let yesterday take up too much of today. – Will Rogers",
        "The way to get started is to quit talking and begin doing. – Walt Disney"
    ],
    "relaxed": [
        "Sometimes the most productive thing you can do is relax. – Mark Black",
        "Relaxation means releasing all concern and tension. – J. Donald Walters",
        "It's a good idea always to do something relaxing prior to making an important decision in your life. – Paulo Coelho"
    ]
}

class QuoteIn(BaseModel):
    mood: str
    quote: str
    author: str

class QuoteOut(BaseModel):
    quote: str
    author: str


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/quote", response_model=QuoteOut)
def get_quote():
    """Fetch a random quote from ZenQuotes API."""
    try:
        resp = requests.get(ZEN_QUOTES_URL, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if not data or not isinstance(data, list):
            raise ValueError("Unexpected response format from quotes API")
        item = data[0]
        return QuoteOut(quote=item.get("q", ""), author=item.get("a", "Unknown"))
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Failed to fetch quote from external API")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/quote/mood", response_model=QuoteOut)
async def get_quote_by_mood(
    mood: str = Query(..., description="Choose mood: happy, sad, motivated, relaxed"),
    db: AsyncSession = Depends(get_db)
):
    """Fetch a random quote from the database for a specific mood."""
    mood = mood.lower()
    result = await db.execute(select(MoodQuote).where(MoodQuote.mood == mood))
    quotes = result.scalars().all()
    if not quotes:
        # Fallback to static quotes if DB has none
        if mood in MOOD_CATEGORIES:
            text = random.choice(MOOD_CATEGORIES[mood])
            return QuoteOut(quote=text, author="Unknown")
        raise HTTPException(status_code=404, detail=f"No quotes found for mood '{mood}'")
    chosen = random.choice(quotes)
    return QuoteOut(quote=chosen.quote, author=chosen.author)


# -------------------------------
#   POST, PUT, DELETE Endpoints
# -------------------------------

@app.post("/quote", response_model=QuoteOut)
async def add_quote(quote_in: QuoteIn, db: AsyncSession = Depends(get_db)):
    """Add a new quote to the database."""
    new_quote = MoodQuote(mood=quote_in.mood.lower(), quote=quote_in.quote, author=quote_in.author)
    db.add(new_quote)
    await db.commit()
    await db.refresh(new_quote)
    return QuoteOut(quote=new_quote.quote, author=new_quote.author)


@app.put("/quote/{quote_id}", response_model=QuoteOut)
async def update_quote(quote_id: int, quote_in: QuoteIn, db: AsyncSession = Depends(get_db)):
    """Update an existing quote by ID."""
    result = await db.execute(select(MoodQuote).where(MoodQuote.id == quote_id))
    quote = result.scalar_one_or_none()
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")

    quote.mood = quote_in.mood.lower()
    quote.quote = quote_in.quote
    quote.author = quote_in.author

    db.add(quote)
    await db.commit()
    await db.refresh(quote)
    return QuoteOut(quote=quote.quote, author=quote.author)


@app.delete("/quote/{quote_id}")
async def delete_quote(quote_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a quote by ID."""
    result = await db.execute(select(MoodQuote).where(MoodQuote.id == quote_id))
    quote = result.scalar_one_or_none()
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")

    await db.delete(quote)
    await db.commit()
    return {"detail": f"Quote with ID {quote_id} deleted successfully"}
