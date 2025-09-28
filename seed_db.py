# seed_db.py
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import Mood, Quote

# Create tables if not exist (optional if Alembic already did this)
Base.metadata.create_all(bind=engine)

# Open session
db: Session = SessionLocal()

# Add moods
moods = [
    {"name": "happy", "keywords": ["joy", "smile", "happiness"]},
    {"name": "sad", "keywords": ["sad", "tear", "heartbreak"]},
    {"name": "motivated", "keywords": ["motivation", "success", "goal"]},
    {"name": "relaxed", "keywords": ["relax", "calm", "peace"]}
]

for m in moods:
    existing = db.query(Mood).filter(Mood.name == m["name"]).first()
    if not existing:
        db.add(Mood(name=m["name"], keywords=m["keywords"]))
db.commit()

# Add quotes
quotes = [
    # Happy quotes
    {"text": "Happiness depends upon ourselves.", "author": "Aristotle", "mood": "happy"},
    {"text": "Count your age by friends, not years.", "author": "John Lennon", "mood": "happy"},
    {"text": "The purpose of our lives is to be happy.", "author": "Dalai Lama", "mood": "happy"},

    # Sad quotes
    {"text": "Tears come from the heart and not from the brain.", "author": "Leonardo da Vinci", "mood": "sad"},
    {"text": "Every human walks around with a certain kind of sadness.", "author": "Taraji P. Henson", "mood": "sad"},
    {"text": "Heavy hearts, like heavy clouds in the sky, are best relieved by the letting of a little water.", "author": "Christopher Morley", "mood": "sad"},

    # Motivated quotes
    {"text": "The future depends on what you do today.", "author": "Mahatma Gandhi", "mood": "motivated"},
    {"text": "Don’t let yesterday take up too much of today.", "author": "Will Rogers", "mood": "motivated"},
    {"text": "The secret of getting ahead is getting started.", "author": "Mark Twain", "mood": "motivated"},

    # Relaxed quotes
    {"text": "Sometimes the most productive thing you can do is relax.", "author": "Mark Black", "mood": "relaxed"},
    {"text": "Relaxation means releasing all concern and tension.", "author": "Donald Curtis", "mood": "relaxed"},
    {"text": "It’s a good idea always to do something relaxing prior to making an important decision.", "author": "Chris Hadfield", "mood": "relaxed"},
]

# Insert quotes
for q in quotes:
    mood_obj = db.query(Mood).filter(Mood.name == q["mood"]).first()
    if mood_obj:
        db.add(Quote(quote=q["text"], author=q["author"], mood_id=mood_obj.id))

db.commit()
db.close()

print("✅ Database seeded with moods and quotes successfully!")
