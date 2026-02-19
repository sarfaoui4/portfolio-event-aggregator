"""Main orchestration pipeline."""
from typing import List, Dict
from datetime import datetime
from .scrapers.sortiraparis import SortiraParisScraper
from .scrapers.billetweb import BilletWebScraper
from .scrapers.placedespectacles import PlaceDesSpectaclesScraper
from .cleaners import EventCleaner
from .export import EventExporter
from .models import Event, ScraperConfig


class EventPipeline:
    """Orchestrates the entire scraping -> cleaning -> export workflow."""

    def __init__(self):
        self.config = ScraperConfig()
        self.scrapers = [
            SortiraParisScraper(self.config),
            BilletWebScraper(self.config),
            PlaceDesSpectaclesScraper(self.config),
        ]
        self.cleaner = EventCleaner()
        self.exporter = EventExporter()

    def run(self, sources: List[str] = None) -> Dict:
        """
        Run the full pipeline.
        sources: list of scraper names to run, or None for all.
        Returns: dict with stats and output paths.
        """
        all_events = []
        raw_counts = {}

        # Phase 1: Scraping
        print("[Pipeline] Starting scrapers...")
        for scraper in self.scrapers:
            if sources and scraper.__class__.__name__ not in sources:
                continue
            print(f"[Pipeline] Scraping {scraper.__class__.__name__}...")
            try:
                events = scraper.scrape()
                raw_counts[scraper.__class__.__name__] = len(events)
                all_events.extend(events)
                print(f"[Pipeline]   → {len(events)} events collected")
            except Exception as e:
                print(f"[Pipeline]   ✗ Failed: {e}")
            finally:
                scraper.close()

        print(f"[Pipeline] Total raw events: {len(all_events)}")

        # Phase 2: Cleaning
        print("[Pipeline] Cleaning and deduplicating...")
        cleaned_events = self.cleaner.clean_events(all_events)
        stats = self.cleaner.get_summary_stats(len(all_events), len(cleaned_events))
        print(f"[Pipeline] Cleaned events: {len(cleaned_events)}")
        print(f"[Pipeline]   Removed {stats['removed']} duplicates ({stats['removed_pct']}%)")

        # Phase 3: Export
        print("[Pipeline] Exporting...")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        csv_path = f"data/cleaned/events_{timestamp}.csv"
        json_path = f"data/cleaned/events_{timestamp}.json"
        ics_path = f"data/cleaned/calendar_{timestamp}.ics"

        self.exporter.to_csv(cleaned_events, csv_path)
        self.exporter.to_json(cleaned_events, json_path)
        self.exporter.to_ics(cleaned_events, ics_path)
        self.exporter.print_summary(cleaned_events)

        print(f"[Pipeline] Exported:")
        print(f"[Pipeline]   CSV:  {csv_path}")
        print(f"[Pipeline]   JSON: {json_path}")
        print(f"[Pipeline]   ICS:  {ics_path}")

        return {
            'raw_total': len(all_events),
            'cleaned_total': len(cleaned_events),
            'stats': stats,
            'outputs': {
                'csv': csv_path,
                'json': json_path,
                'ics': ics_path,
            },
            'raw_counts': raw_counts,
        }
