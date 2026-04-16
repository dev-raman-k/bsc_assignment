# Assignment Project

## Overview
This project implements two tasks:

1. Crawl a website and extract unique phone numbers within the same domain.
2. Provide a simple URL shortener service.

## Backend

### Setup

1. Navigate to `backend`
2. Create a virtual environment:
   - `python -m venv venv`
3. Activate it:
   - Windows: `venv\Scripts\activate`
4. Install dependencies:
   - `pip install -r requirements.txt`

### Run

`uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

### API Endpoints

- `POST /crawl-phones`
  - body: `{ "url": "https://example.com" }`
  - returns: `{ "url": "https://example.com", "phones": ["+1234567890"] }`

- `POST /shorten`
  - body: `{ "long_url": "https://example.com" }`
  - returns: `{ "short_url": "http://localhost:8000/abc123" }`

- `GET /{shortCode}`
  - redirects to the original long URL.

## Frontend

### Setup

1. Navigate to `frontend`
2. Install dependencies:
   - `npm install`
3. Start the app:
   - `npm start`

### Notes

- The frontend expects backend to be running at `http://localhost:8000`.
- The service uses SQLite for storage and can handle up to 1 million URLs with the current schema.
