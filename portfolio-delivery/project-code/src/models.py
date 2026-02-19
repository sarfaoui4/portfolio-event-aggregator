"""Data models for event aggregation pipeline."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, validator, Field


class Event(BaseModel):
    """Canonical event model - normalized representation."""
    title: str = Field(..., min_length=1, max_length=200)
    start_date: datetime
    end_date: Optional[datetime] = None
    venue: str = Field(..., min_length=1, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    price: Optional[str] = None  # "Gratuit", "15€", "10-25€"
    category: Optional[str] = None
    description: Optional[str] = Field(None, max_length=500)
    source: str  # "SortiraParis", "BilletWeb", etc.
    source_url: str
    # Computed fields
    days_until: Optional[int] = None
    is_past: bool = False

    @validator('start_date', pre=True)
    def parse_date(cls, v):
        """Flexible date parsing from various string formats."""
        if isinstance(v, datetime):
            return v
        # Try multiple formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%d/%m/%Y %H:%M',
            '%d %B %Y %H:%M',
            '%Y-%m-%d',
        ]
        for fmt in formats:
            try:
                return datetime.strptime(str(v), fmt)
            except ValueError:
                continue
        raise ValueError(f"Cannot parse date: {v}")

    def compute_days_until(self, reference: datetime = None):
        """Calculate days until event from reference date."""
        if reference is None:
            from datetime import datetime as _dt
            reference = _dt.now()
        delta = self.start_date.replace(tzinfo=None) - reference.replace(tzinfo=None)
        self.days_until = delta.days
        self.is_past = self.days_until < 0
        return self.days_until


class ScraperConfig(BaseModel):
    """Configuration for a scraper run."""
    max_events: int = 100
    timeout: int = 30
    retry_attempts: int = 3
    delay_range: tuple = (1, 3)  # seconds between requests
    user_agent: str = "Mozilla/5.0 (compatible; EventPortfolio/1.0)"
