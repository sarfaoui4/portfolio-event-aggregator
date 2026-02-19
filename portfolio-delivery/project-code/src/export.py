"""Export module: CSV, JSON, ICS."""
import json
import csv
from datetime import datetime
from typing import List
from ics import Calendar, Event as IcsEvent
from .models import Event


class EventExporter:
    """Export cleaned events to various formats."""

    @staticmethod
    def to_csv(events: List[Event], filepath: str):
        """Export to CSV."""
        if not events:
            return

        fieldnames = ['title', 'start_date', 'end_date', 'venue', 'city', 'price', 'category', 'source', 'source_url']
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for event in events:
                row = event.dict()
                # Convert datetime to string
                row['start_date'] = event.start_date.isoformat()
                if event.end_date:
                    row['end_date'] = event.end_date.isoformat()
                else:
                    row['end_date'] = ''
                writer.writerow(row)

    @staticmethod
    def to_json(events: List[Event], filepath: str, indent: int = 2):
        """Export to JSON."""
        data = {
            'generated_at': datetime.now().isoformat(),
            'total_events': len(events),
            'events': [event.dict() for event in events]
        }
        # Convert datetime objects
        for e in data['events']:
            e['start_date'] = e['start_date'].isoformat()
            if e['end_date']:
                e['end_date'] = e['end_date'].isoformat()

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)

    @staticmethod
    def to_ics(events: List[Event], filepath: str):
        """Export to iCalendar format for Google/Apple Calendar."""
        cal = Calendar()
        for event in events:
            ics_event = IcsEvent()
            ics_event.name = event.title
            ics_event.begin = event.start_date
            if event.end_date:
                ics_event.end = event.end_date
            ics_event.location = f"{event.venue}, {event.city}"
            if event.description:
                ics_event.description = f"{event.description}\n\nSource: {event.source}\n{event.source_url}"
            else:
                ics_event.description = f"Source: {event.source}\n{event.source_url}"
            cal.events.add(ics_event)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(cal.serialize())

    @staticmethod
    def print_summary(events: List[Event]):
        """Print a nice summary table."""
        print("\n" + "="*80)
        print(f"EVENT AGGREGATION RESULTS: {len(events)} upcoming events")
        print("="*80)
        print(f"{'Date':<12} {'Event':<35} {'Lieu':<25} {'Prix':<15} {'Source'}")
        print("-"*80)
        for e in events[:10]:  # show first 10
            date_str = e.start_date.strftime('%Y-%m-%d')
            title_short = (e.title[:32] + '..') if len(e.title) > 34 else e.title
            venue_short = (e.venue[:22] + '..') if len(e.venue) > 25 else e.venue
            print(f"{date_str:<12} {title_short:<35} {venue_short:<25} {str(e.price or '-'):<15} {e.source}")
        if len(events) > 10:
            print(f"... and {len(events) - 10} more")
        print("="*80)
