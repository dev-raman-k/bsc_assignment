import hashlib
from sqlalchemy.orm import Session
from fastapi import Request
from .models import URLMap

BASE62_CHARS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode_base62(number: int, length: int) -> str:
    if number == 0:
        return BASE62_CHARS[0] * length
    result = []
    while number > 0:
        result.append(BASE62_CHARS[number % 62])
        number //= 62
    while len(result) < length:
        result.append(BASE62_CHARS[0])
    return "".join(reversed(result))


def build_short_code(long_url: str, attempt: int = 0) -> str:
    digest = hashlib.sha256(long_url.encode("utf-8")).digest()
    base_int = int.from_bytes(digest[:6], "big")
    code = encode_base62(base_int, 6)
    if attempt > 0:
        suffix = encode_base62(attempt, 2)
        code = f"{code}{suffix}"
    return code


def get_url_by_long_url(db: Session, long_url: str):
    return db.query(URLMap).filter(URLMap.long_url == long_url).first()


def get_url_by_short_code(db: Session, short_code: str):
    return db.query(URLMap).filter(URLMap.short_code == short_code).first()


def create_url_map(db: Session, long_url: str, short_code: str):
    url_map = URLMap(long_url=long_url, short_code=short_code)
    db.add(url_map)
    db.commit()
    db.refresh(url_map)
    return url_map


def get_or_create_short_url(db: Session, long_url: str, request: Request) -> str:
    existing = get_url_by_long_url(db, long_url)
    if existing:
        return str(request.base_url) + existing.short_code

    attempt = 0
    while True:
        short_code = build_short_code(long_url, attempt)
        collision = get_url_by_short_code(db, short_code)
        if collision is None:
            url_map = create_url_map(db, long_url, short_code)
            return str(request.base_url) + url_map.short_code
        if collision.long_url == long_url:
            return str(request.base_url) + collision.short_code
        attempt += 1
