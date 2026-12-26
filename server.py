from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import csv
import json
import mimetypes

ROOT = Path(__file__).resolve().parent
CSV_FILE = ROOT / "donations.csv"
CSV_FIELDS = ["ID", "Timestamp", "Amount", "Name", "Email", "Message", "Status"]

if not CSV_FILE.exists():
    with CSV_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        csv.DictWriter(file, fieldnames=CSV_FIELDS).writeheader()


class DonationHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlparse(self.path).path != "/api/donations":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            amount = float(data.get("amount", 0))
            if amount <= 0:
                raise ValueError("Amount must be greater than zero")

            row = {
                "ID": str(data.get("id", "")),
                "Timestamp": str(data.get("timestamp", "")),
                "Amount": amount,
                "Name": str(data.get("name", "")),
                "Email": str(data.get("email", "")),
                "Message": str(data.get("message", "")),
                "Status": str(data.get("status", "Demo registered")),
            }

            with CSV_FILE.open("a", newline="", encoding="utf-8-sig") as file:
                csv.DictWriter(file, fieldnames=CSV_FIELDS).writerow(row)

            self.send_json(201, {"saved": True, "file": "donations.csv", "id": row["ID"]})
        except (json.JSONDecodeError, ValueError) as error:
            self.send_json(400, {"saved": False, "error": str(error)})

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/api/donations":
            with CSV_FILE.open("r", newline="", encoding="utf-8-sig") as file:
                entries = list(csv.DictReader(file))
            self.send_json(200, {"entries": entries})
            return

        if path == "/donations.csv":
            body = CSV_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=donations.csv")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        requested = (ROOT / path.lstrip("/")).resolve()
        if requested == ROOT:
            requested = ROOT / "index.html"

        if not str(requested).startswith(str(ROOT)) or not requested.is_file():
            self.send_error(404)
            return

        content = requested.read_bytes()
        content_type = mimetypes.guess_type(str(requested))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args))


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), DonationHandler)
    print("Dakshina running at http://127.0.0.1:8000")
    print("Donation spreadsheet: donations.csv")
    server.serve_forever()
