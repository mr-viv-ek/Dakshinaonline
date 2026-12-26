# Dakshina

Static debt-relief donation website.

## Run locally with donation storage

```powershell
python server.py
```

Open `http://127.0.0.1:8000`.

Each successful donation form submission is appended to `donations.csv`. Open the file directly in Microsoft Excel, or use **Download Excel/CSV** on the donation page.

The GitHub Pages version cannot receive or save server-side entries. It stores demo entries in browser local storage and exports them as a CSV file.
