from sqlalchemy import Column, Integer, String, DateTime, func
from .database import Base


class URLMap(Base):
    __tablename__ = "url_maps"

    id = Column(Integer, primary_key=True, index=True)
    long_url = Column(String, unique=True, index=True, nullable=False)
    short_code = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
