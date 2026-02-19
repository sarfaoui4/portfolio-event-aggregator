# Quickstart Guide

## Installation (2 min)

```bash
cd portfolio-event-aggregator
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## Quick Demo (real data not required)

Generate realistic sample events instantly:

```bash
python scripts/run_demo.py
```

Outputs:
- `data/cleaned/events_demo_*.csv`
- `data/cleaned/events_demo_*.json`
- `data/cleaned/calendar_demo_*.ics`

Use these files immediately in your portfolio screenshots!

## Full Pipeline (Scrape Live Data)

```bash
python main.py --sources SortiraParisScraper BilletWebScraper PlaceDesSpectaclesScraper --max-events 30 --output data/cleaned
```

Or all sources:
```bash
python main.py
```

Expected output:
```
EVENT AGGREGATOR PIPELINE
============================================================
Sources: ['SortiraParisScraper', 'BilletWebScraper', 'PlaceDesSpectaclesScraper']
Max per source: 30
Pipeline: Scraping BilletWebScraper... 12 events collected
Pipeline: Cleaning and deduplicating...
Pipeline: Cleaned events: 28 (removed 4 duplicates = 12.5%)
PIPELINE COMPLETE
Final dataset: 28 events
============================================================
```

## Customize

Want to add a new source?

1. Create `src/scrapers/mysource.py` inheriting from `BaseScraper`
2. Implement `scrape()` returning `List[Event]`
3. Add your scraper to `src/pipeline.py` list

See `src/scrapers/sortiraparis.py` for reference implementation.

## FAQ

**Scrapers failing?** Some sites change their HTML. Use `run_demo.py` to showcase pipeline logic with synthetic data. Mention this in your portfolio: "Pipeline built to handle multiple sources; demo data used for showcase when live scraping blocked."

**Need more events?** Increase `--max-events` or add more scrapers.

**Export formats?** CSV, JSON, and iCalendar (.ics) included.
