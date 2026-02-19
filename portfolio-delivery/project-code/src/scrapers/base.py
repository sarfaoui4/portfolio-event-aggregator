"""Abstract base class for all scrapers."""
from abc import ABC, abstractmethod
from typing import List, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from ..models import Event, ScraperConfig


class BaseScraper(ABC):
    """All scrapers must inherit from this."""

    def __init__(self, config: Optional[ScraperConfig] = None):
        self.config = config or ScraperConfig()
        self.session = self._create_session()
        self.base_url = ""

    def _create_session(self):
        """Create requests session with retry logic and custom headers."""
        session = requests.Session()
        retry_strategy = Retry(
            total=self.config.retry_attempts,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update({
            'User-Agent': self.config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        return session

    @abstractmethod
    def scrape(self) -> List[Event]:
        """Main scraping method - must return list of Event objects."""
        pass

    def _get(self, url: str, **kwargs) -> requests.Response:
        """Wrapper with error handling."""
        try:
            resp = self.session.get(url, timeout=self.config.timeout, **kwargs)
            resp.raise_for_status()
            return resp
        except requests.RequestException as e:
            print(f"[{self.__class__.__name__}] Error fetching {url}: {e}")
            raise

    def close(self):
        """Cleanup resources."""
        self.session.close()
