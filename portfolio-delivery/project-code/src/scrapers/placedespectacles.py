"""Scraper for Place des Spectacles - French cultural events."""
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Optional
from .base import BaseScraper
from ...models import Event


class PlaceDesSpectaclesScraper(BaseScraper):
    """Scrapes events from placedespectacles.com."""

    base_url = "https://www.placedespectacles.com"

    def scrape(self) -> List[Event]:
        """Scrape events from Place des Spectacles."""
        events = []
        try:
            url = f"{self.base_url}/concerts"
            resp = self._get(url)
            soup = BeautifulSoup(resp.text, 'lxml')

            # Find concert listings
            cards = soup.select('.event-list-item, .concert-item, .article')
            cards = cards[:min(20, len(cards))]

            for card in cards:
                try:
                    event = self._parse_event_card(card)
                    if event:
                        events.append(event)
                except Exception as e:
                    print(f"[PlaceDesSpectacles] Error parsing: {e}")
                    continue

        except Exception as e:
            print(f"[PlaceDesSpectacles] Scrape failed: {e}")

        return events

    def _parse_event_card(self, card) -> Optional[Event]:
        try:
            # Title
            title_elem = card.select_one('h2, h3, .title, .nom')
            title = title_elem.get_text(strip=True) if title_elem else "Unknown Concert"

            # Link
            link_elem = card.select_one('a[href]')
            source_url = link_elem['href'] if link_elem else ""
            if source_url and not source_url.startswith('http'):
                source_url = self.base_url + source_url

            # Date
            date_elem = card.select_one('.date, .quand, time')
            date_text = date_elem.get_text(strip=True) if date_elem else ""
            start_date = self._parse_french_date(date_text) or datetime.now()

            # Venue + city (often in same element)
            venue_elem = card.select_one('.venue, .lieu, .ou')
            venue = venue_elem.get_text(strip=True) if venue_elem else "Unknown Venue"
            city = self._extract_city(venue) or "Paris"

            # Price
            price_elem = card.select_one('.price, .prix')
            price = price_elem.get_text(strip=True) if price_elem else None

            # Category
            category = "Concert"

            # Description
            desc_elem = card.select_one('.desc, .intro, p')
            description = desc_elem.get_text(strip=True)[:200] if desc_elem else None

            event = Event(
                title=title,
                start_date=start_date,
                venue=venue,
                city=city,
                price=price,
                category=category,
                description=description,
                source="PlaceDesSpectacles",
                source_url=source_url,
            )
            event.compute_days_until()
            if event.is_past:
                return None
            return event

        except Exception as e:
            print(f"[PDS] Parse error: {e}")
            return None

    def _parse_french_date(self, text: str) -> Optional[datetime]:
        """Same date parser as SortiraParis."""
        import re
        from datetime import datetime
        months_fr = {
            'janvier': 1, 'février': 2, 'mars': 3, 'avril': 4, 'mai': 5, 'juin': 6,
            'juillet': 7, 'août': 8, 'septembre': 9, 'octobre': 10, 'novembre': 11, 'décembre': 12
        }
        pattern = r'(\d{1,2})\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+(\d{4})'
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            day, month_str, year = match.groups()
            month = months_fr.get(month_str.lower(), 1)
            return datetime(int(year), month, int(day))
        return None

    def _extract_city(self, venue: str) -> Optional[str]:
        cities = ['Paris', 'Lyon', 'Marseille', 'Toulouse', 'Bordeaux', 'Nantes', 'Lille']
        for city in cities:
            if city.lower() in venue.lower():
                return city
        return None
