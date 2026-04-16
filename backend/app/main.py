from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from .database import engine, SessionLocal, Base
from . import crud, schemas

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Assignment API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/shorten", response_model=schemas.ShortenedURL)
def shorten_url(item: schemas.LongURL, request: Request, db: Session = Depends(get_db)):
    long_url = str(item.long_url)
    short_url = crud.get_or_create_short_url(db, long_url, request)
    return {"short_url": short_url}


@app.get("/{short_code}")
def redirect_short_url(short_code: str, db: Session = Depends(get_db)):
    url_map = crud.get_url_by_short_code(db, short_code)
    if not url_map:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return RedirectResponse(url=url_map.long_url)


@app.post("/crawl-phones", response_model=schemas.PhoneExtractionResult)
async def crawl_phones(payload: schemas.CrawlRequest):
    url = str(payload.url)
    phones = await __import__("app.crawler", fromlist=["crawl_phones"]).crawl_phones(url)
    return {"url": payload.url, "phones": phones}
