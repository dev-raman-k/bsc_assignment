import { useState } from "react";
import "./App.css";

function App() {
  const [crawlUrl, setCrawlUrl] = useState("");
  const [crawlResult, setCrawlResult] = useState(null);
  const [longUrl, setLongUrl] = useState("");
  const [shortUrl, setShortUrl] = useState("");
  const [error, setError] = useState("");

  const apiBase = "http://localhost:8000";

  const handleCrawl = async (event) => {
    event.preventDefault();
    setError("");
    setCrawlResult(null);
    try {
      const res = await fetch(`${apiBase}/crawl-phones`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: crawlUrl }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Crawl failed");
      setCrawlResult(data);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleShorten = async (event) => {
    event.preventDefault();
    setError("");
    setShortUrl("");
    try {
      const res = await fetch(`${apiBase}/shorten`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ long_url: longUrl }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Shorten failed");
      setShortUrl(data.short_url);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="App">
      <header>
        <h1>Assignment</h1>
        <p>Phone crawler + URL shortener</p>
      </header>

      <section>
        <h2>Problem 1: Crawl Phone Numbers</h2>
        <form onSubmit={handleCrawl}>
          <input
            type="url"
            placeholder="Enter website URL"
            value={crawlUrl}
            onChange={(e) => setCrawlUrl(e.target.value)}
            required
          />
          <button type="submit">Crawl</button>
        </form>
        {crawlResult && (
          <div className="result">
            <h3>Found Phones</h3>
            {crawlResult.phones.length ? (
              <ul>
                {crawlResult.phones.map((phone) => (
                  <li key={phone}>{phone}</li>
                ))}
              </ul>
            ) : (
              <p>No phone numbers found.</p>
            )}
          </div>
        )}
      </section>

      <section>
        <h2>Problem 2: URL Shortener</h2>
        <form onSubmit={handleShorten}>
          <input
            type="url"
            placeholder="Enter long URL"
            value={longUrl}
            onChange={(e) => setLongUrl(e.target.value)}
            required
          />
          <button type="submit">Shorten</button>
        </form>
        {shortUrl && (
          <div className="result">
            <p>
              Short URL: <a href={shortUrl}>{shortUrl}</a>
            </p>
          </div>
        )}
      </section>

      {error && <div className="error">{error}</div>}
    </div>
  );
}

export default App;
