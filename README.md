# SchoolCamp - China 211/985 University Camp & Guaranteed Admission Notice Aggregator

Automatically scrapes summer camp, winter camp, and guaranteed
postgraduate admission (exemption) notices from major Chinese universities.

## Features

- Supports **all 985 Project** and **211 Project** universities
- Scrapes **summer camps**, **winter camps**, and **guaranteed postgraduate admission (exemption)** notices
- Clean web dashboard with full-text search and filtering
- One-click Excel export
- Respects `ssl_verify: false` for universities with problematic certificates

## Quick Start

```bash
pip install -r requirements.txt
python run_web.py
```

Then open **http://localhost:5000** in your browser.

## Command-Line Usage

```bash
# Scrape all notice types
python run_scraper.py

# Scrape only summer camps
python run_scraper.py --type summer

# Scrape only winter camps
python run_scraper.py --type winter

# Scrape only guaranteed postgraduate admission notices
python run_scraper.py --type exempt
```

## Export Already-Scraped Data

```bash
# Export to Excel without re-scraping
python run_scraper.py --export-only
```

## Web Dashboard

The dashboard supports:
- Full-text keyword search across title, school, and department
- Filter by notice type (Summer / Winter / Guaranteed Admission)
- Filter by 985 / 211 tier
- Date range picker (publish date)
- One-click Excel export
- View original notice link

## Excel Export Format

| Column | Description |
|---|---|
| No. | Sequential number |
| School | University name |
| Tier | 985 / 211 / 985+211 |
| Department | College / department (if identifiable) |
| Title | Original notice title |
| Type | Summer Camp / Winter Camp / Guaranteed Admission / Other |
| Publish Date | Date the notice was published |
| Deadline | Application deadline (if parseable) |
| URL | Direct link to original notice |

### Cell Colour Legend

Row colours: orange = Summer Camp, light blue = Winter Camp,
light green = Guaranteed Admission, white = Other.

---

## Project Structure

```
SchoolCamp/
├── scraper/
│   ├── models.py          # Data models and school registry
│   ├── base_scraper.py    # Base scraper with common logic
│   ├── xxxx_scraper.py    # Per-school scrapers (auto-generated)
│   ├── scheduler.py       # Concurrent scraping scheduler
│   └── exporter.py        # Excel export utility
├── web/
│   ├── app.py             # Flask web application
│   ├── templates/
│   │   └── index.html     ├── static/
│   │   ├── style.css      # UI styles
│   │   └── app.js         # Frontend logic
├── data/                  # Exported Excel files (gitignored)
├── run_web.py             # Launch web dashboard
└── run_scraper.py         # CLI scraper entry point
```

## Adding a New School

1. Add the school entry to `SCHOOL_REGISTRY` in `scraper/models.py`
2. Create a scraper class in `scraper/` (or use the base scraper)
3. Register the scraper in `scraper/scheduler.py`

## Notes

- Some universities requires campus network access (e.g. via VPN)
- SSL certificates are forcefully ignored for certain schools (`ssl_verify: false`)
- The scraper is for **personal research purposes only**; please respect each university's server load
