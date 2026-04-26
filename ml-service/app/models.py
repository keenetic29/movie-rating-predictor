from pydantic import BaseModel
from typing import Optional
from datetime import date

class MovieData(BaseModel):
    title: str
    description: Optional[str] = ""
    directors: str
    writers: Optional[str] = ""
    stars: str
    genres: str
    budget: int
    runtime_raw: str
    release_date: Optional[str] = None
    countries_origin: Optional[str] = ""
    languages: Optional[str] = "English"
    mpa_rating: Optional[str] = ""
    production_company: Optional[str] = ""

class PredictResponse(BaseModel):
    rating: float