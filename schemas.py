# schemas.py
from pydantic import BaseModel
from typing import List, Optional
import datetime

class MoodCreate(BaseModel):
    name: str
    keywords: List[str]

class MoodOut(BaseModel):
    id: int
    name: str
    keywords: List[str]
    created_at: datetime.datetime
    class Config:
        orm_mode = True

class QuoteOut(BaseModel):
    id: int
    quote: str
    author: Optional[str]
    mood_id: Optional[int]
    source: Optional[str]
    created_at: datetime.datetime
    class Config:
        orm_mode = True
