"""Scraper for SortiraParis.com - French events website."""
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Optional
from .base import BaseScraper
from ...models import Event


class SortiraParisScraper(BaseScraper):
    """Scrapes events from SortiraParis.com."""

    base_url = "https://www.sortiraparis.com"

    def scrape(self) -> List[Event]:
        """Scrape latest events from SortiraParis."""
        events = []
        try:
            # Fetch main events page
            url = f"{self.base_url}/quoi-de-neuf-a-paris/evenements"
            resp = self._get(url)
            soup = BeautifulSoup(resp.text, 'lxml')

            # Find event cards (adjust selectors based on actual site structure)
            cards = soup.select('.event-card, .item-event, [data-event]')
            # Limit for sample
            cards = cards[:min(20, len(cards))]

            for card in cards:
                try:
                    event = self._parse_event_card(card)
                    if event:
                        events.append(event)
                except Exception as e:
                    print(f"[SortiraParis] Error parsing card: {e}")
                    continue

        except Exception as e:
            print(f"[SortiraParis] Scrape failed: {e}")

        return events

    def _parse_event_card(self, card) -> Optional[Event]:
        """Parse a single event card into Event model."""
        try:
            # Title
            title_elem = card.select_one('.title, h2, h3')
            title = title_elem.get_text(strip=True) if title_elem else "Unknown Event"

            # Link
            link_elem = card.select_one('a[href]')
            source_url = link_elem['href'] if link_elem else ""
            if source_url and not source_url.startswith('http'):
                source_url = self.base_url + source_url

            # Date - could be in various formats
            date_elem = card.select_one('.date, .event-date, time')
            date_text = date_elem.get_text(strip=True) if date_elem else ""
            start_date = self._parse_french_date(date_text) or datetime.now()

            # Venue
            venue_elem = card.select_one('.venue, .lieu, .location')
            venue = venue_elem.get_text(strip=True) if venue_elem else "Paris"

            # Price
            price_elem = card.select_one('.price, .tarif')
            price = price_elem.get_text(strip=True) if price_elem else None

            # Category
            cat_elem = card.select_one('.category, .type, .tag')
            category = cat_elem.get_text(strip=True) if cat_elem else None

            # Description preview
            desc_elem = card.select_one('.desc, .excerpt, p')
            description = desc_elem.get_text(strip=True)[:200] if desc_elem else None

            event = Event(
                title=title,
                start_date=start_date,
                venue=venue,
                city="Paris",
                price=price,
                category=category,
                description=description,
                source="SortiraParis",
                source_url=source_url,
            )
            event.compute_days_until()
            if event.is_past:
                return None  # Skip past events
            return event

        except Exception as e:
            print(f"[SortiraParis] Parse error: {e}")
            return None

    def _parse_french_date(self, text: str) -> Optional[datetime]:
        """Parse French date strings."""
        import re
        from datetime import datetime

        # Remove extra text, keep date part
        text = text.lower()
        # Common patterns: "15 mars 2025", "01/04/2025", "2025-03-15"
        patterns = [
            r'(\d{1,2})\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+(\d{4})',
            r'(\d{1,2})/(\d{1,2})/(\d{4})',
            r'(\d{4})-(\d{1,2})-(\d{1,2})',
        ]
        months_fr = {
            'janvier': 1, 'février': 2, 'mars': 3, 'avril': 4, 'mai': 5, 'juin': 6,
            'juillet': 7, 'août': 8, 'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12
        }

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                if 'janvier' in pattern:
                    day, month_str, year = groups
                    month = months_fr.get(month_str.lower(), 1)
                    return datetime(int(year), month, int(day))
                elif '/' in pattern:
                    day, month, year = groups
                    return datetime(int(year), int(month), int(day))
                else:
                    year, month, day = groups
                    return datetime(int(year), int(month), int(day))
        return None
