from pydantic import BaseModel, HttpUrl
from typing import List


class LongURL(BaseModel):
    long_url: HttpUrl


class ShortenedURL(BaseModel):
    short_url: str


class CrawlRequest(BaseModel):
    url: HttpUrl


class PhoneExtractionResult(BaseModel):
    url: HttpUrl
    phones: List[str]
