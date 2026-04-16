import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urljoin

BASE_URL = "http://127.0.0.1:8000"
SERVE_PORT = 9001
PAGE_DIR = os.path.join(os.path.dirname(__file__), "test_pages")

os.makedirs(PAGE_DIR, exist_ok=True)
with open(os.path.join(PAGE_DIR, "index.html"), "w", encoding="utf-8") as f:
    f.write("""<html><body>
<h1>Test Page</h1>
<p>Phone: +1 234-567-8901</p>
<a href=\"page2.html\">Next</a>
</body></html>""")
with open(os.path.join(PAGE_DIR, "page2.html"), "w", encoding="utf-8") as f:
    f.write("""<html><body>
<h1>Page 2</h1>
<p>Phone: (555) 123 4567</p>
</body></html>""")

class SilentHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def serve_site():
    old_cwd = os.getcwd()
    os.chdir(PAGE_DIR)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", SERVE_PORT), SilentHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server
    finally:
        os.chdir(old_cwd)


def request_json(method, url, data=None):
    body = None
    headers = {"Content-Type": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
    req = Request(url, data=body, headers=headers, method=method)
    try:
        with urlopen(req, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except HTTPError as e:
        return e.code, e.read().decode("utf-8")


def request_redirect(url):
    req = Request(url, method="GET")
    try:
        with urlopen(req, timeout=15) as resp:
            return resp.status, resp.geturl(), resp.read().decode("utf-8")
    except HTTPError as e:
        return e.code, None, e.read().decode("utf-8")


if __name__ == "__main__":
    server = serve_site()
    print("Started local site server on", SERVE_PORT)
    errors = []

    status, data = request_json("POST", BASE_URL + "/shorten", {"long_url": "http://example.com/test"})
    print("POST /shorten ->", status, data)
    if status != 200:
        errors.append("shorten failed")
    elif "short_url" not in data:
        errors.append("shorten response missing short_url")
    else:
        status2, final_url, body = request_redirect(data["short_url"])
        print("GET short URL ->", status2, final_url)
        if status2 != 200:
            errors.append("redirect failed")

    status3, data3 = request_json("POST", BASE_URL + "/crawl-phones", {"url": f"http://127.0.0.1:{SERVE_PORT}/index.html"})
    print("POST /crawl-phones ->", status3, data3)
    if status3 != 200:
        errors.append("crawl failed")
    else:
        print("phones:", data3.get("phones"))
        if not data3.get("phones"):
            errors.append("crawl found no phones")

    server.shutdown()
    if errors:
        print("ERRORS:", errors)
        raise SystemExit(1)
    print("ALL TESTS PASSED")
