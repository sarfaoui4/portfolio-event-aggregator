"""Scraper for BilletWeb.fr - French event ticketing."""
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Optional
from .base import BaseScraper
from ...models import Event


class BilletWebScraper(BaseScraper):
    """Scrapes events from BilletWeb.fr."""

    base_url = "https://www.billetweb.fr"

    def scrape(self) -> List[Event]:
        """Scrape events from BilletWeb."""
        events = []
        try:
            # Sample category - could be parameterized
            url = f"{self.base_url}/evenements/concerts"
            resp = self._get(url)
            soup = BeautifulSoup(resp.text, 'lxml')

            # Find event listings
            cards = soup.select('.event-listing, .event-item, .product')
            cards = cards[:min(20, len(cards))]

            for card in cards:
                try:
                    event = self._parse_event_card(card)
                    if event:
                        events.append(event)
                except Exception as e:
                    print(f"[BilletWeb] Error parsing card: {e}")
                    continue

        except Exception as e:
            print(f"[BilletWeb] Scrape failed: {e}")

        return events

    def _parse_event_card(self, card) -> Optional[Event]:
        """Parse a BilletWeb event card."""
        try:
            # Title
            title_elem = card.select_one('.title, h3, .name')
            title = title_elem.get_text(strip=True) if title_elem else "Unknown Event"

            # Link
            link_elem = card.select_one('a[href]')
            source_url = link_elem['href'] if link_elem else ""
            if source_url and not source_url.startswith('http'):
                source_url = self.base_url + source_url

            # Date range often combined
            date_elem = card.select_one('.date, .when, .event-date')
            date_text = date_elem.get_text(strip=True) if date_elem else ""
            start_date = self._extract_start_date(date_text) or datetime.now()

            # Venue
            venue_elem = card.select_one('.venue, .lieu, .location')
            venue = venue_elem.get_text(strip=True) if venue_elem else "Unknown Venue"

            # City from venue or separate
            city = "Paris"
            if 'Paris' in venue:
                city = "Paris"
            elif 'Lyon' in venue:
                city = "Lyon"
            elif 'Marseille' in venue:
                city = "Marseille"

            # Price
            price_elem = card.select_one('.price, .cost, .tarif')
            price = price_elem.get_text(strip=True) if price_elem else None

            # Category inference from URL or other
            category = "Concert"  # Could be refined

            description = None
            desc_elem = card.select_one('.desc, .excerpt')
            if desc_elem:
                description = desc_elem.get_text(strip=True)[:200]

            event = Event(
                title=title,
                start_date=start_date,
                venue=venue,
                city=city,
                price=price,
                category=category,
                description=description,
                source="BilletWeb",
                source_url=source_url,
            )
            event.compute_days_until()
            if event.is_past:
                return None
            return event

        except Exception as e:
            print(f"[BilletWeb] Parse error: {e}")
            return None

    def _extract_start_date(self, text: str):
        """Extract start date from date range text like '15 mars - 20 avril'."""
        import re
        from datetime import datetime

        months_fr = {
            'janvier': 1, 'février': 2, 'mars': 3, 'avril': 4, 'mai': 5, 'juin': 6,
            'juillet': 7, 'août': 8, 'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12
        }

        # Find first date mention
        pattern = r'(\d{1,2})\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+(\d{4})'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            day, month_str, year = match.groups()
            month = months_fr.get(month_str.lower(), 1)
            return datetime(int(year), month, int(day))
        return None
