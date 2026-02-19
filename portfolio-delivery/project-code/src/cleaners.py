"""Data cleaning and deduplication module."""
import pandas as pd
from typing import List, Tuple
from fuzzywuzzy import fuzz
from .models import Event


class EventCleaner:
    """Clean and deduplicate a list of Event objects."""

    def __init__(self, similarity_threshold: int = 85):
        self.similarity_threshold = similarity_threshold

    def clean_events(self, events: List[Event]) -> List[Event]:
        """Main cleaning pipeline."""
        if not events:
            return []

        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame([e.dict() for e in events])

        # Apply cleaning steps
        df = self._normalize_fields(df)
        df = self._filter_past_events(df)
        df = self._deduplicate(df)
        df = self._sort_events(df)

        # Convert back to Event objects
        cleaned_events = []
        for _, row in df.iterrows():
            event = Event(**row.to_dict())
            event.compute_days_until()
            cleaned_events.append(event)

        return cleaned_events

    def _normalize_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize text fields."""
        # Strip whitespace, title case titles
        df['title'] = df['title'].str.strip().str.title()
        df['venue'] = df['venue'].str.strip()
        df['city'] = df['city'].str.title()

        # Normalize price format
        df['price'] = df['price'].apply(self._normalize_price)

        # Ensure city is not empty
        df['city'] = df['city'].fillna('Paris')

        return df

    def _normalize_price(self, price) -> str:
        """Normalize price string."""
        if pd.isna(price):
            return "Gratuit"
        p = str(price).lower()
        if 'gratuit' in p or 'libre' in p:
            return "Gratuit"
        # Extract numbers and €
        import re
        numbers = re.findall(r'(\d+(?:-\d+)?)', p)
        if numbers:
            return f"{numbers[0]}€"
        return str(price).strip()[:50]

    def _filter_past_events(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove events that already happened."""
        from datetime import datetime
        now = datetime.now()
        mask = df['start_date'] > now
        return df[mask]

    def _deduplicate(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate events based on fuzzy matching."""
        unique_indices = []
        n = len(df)

        for i in range(n):
            if i in unique_indices:
                continue
            # Compare title + date + venue
            candidate = df.iloc[i]
            is_duplicate = False
            for j in range(i + 1, n):
                if j in unique_indices:
                    continue
                other = df.iloc[j]
                score = self._similarity_score(candidate, other)
                if score >= self.similarity_threshold:
                    is_duplicate = True
                    break
            if not is_duplicate:
                unique_indices.append(i)

        return df.iloc[unique_indices]

    def _similarity_score(self, e1, e2) -> int:
        """Compute fuzzy similarity between two events."""
        title1 = str(e1['title']).lower()[:100]
        title2 = str(e2['title']).lower()[:100]
        date1 = str(e1['start_date'])[:10]
        date2 = str(e2['start_date'])[:10]
        venue1 = str(e1['venue']).lower()[:50]
        venue2 = str(e2['venue']).lower()[:50]

        # Weighted score: title 50%, date 30%, venue 20%
        title_score = fuzz.ratio(title1, title2)
        date_score = 100 if date1 == date2 else 0
        venue_score = fuzz.ratio(venue1, venue2)

        total = 0.5 * title_score + 0.3 * date_score + 0.2 * venue_score
        return int(total)

    def _sort_events(self, df: pd.DataFrame) -> pd.DataFrame:
        """Sort by date ascending, then by title."""
        df = df.sort_values('start_date')
        return df

    def get_summary_stats(self, original_count: int, cleaned_count: int) -> dict:
        """Return stats about cleaning."""
        duplicates_removed = original_count - cleaned_count
        return {
            'original': original_count,
            'cleaned': cleaned_count,
            'removed': duplicates_removed,
            'removed_pct': round(duplicates_removed / max(original_count, 1) * 100, 1)
        }
