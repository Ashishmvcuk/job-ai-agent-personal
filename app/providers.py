from typing import Protocol

from app.schemas import JobCreate


class JobProvider(Protocol):
    name: str

    def fetch_public_metadata(self, url: str) -> JobCreate | None: ...


class LinkedInProvider:
    name = "linkedin"

    def fetch_public_metadata(self, url: str) -> JobCreate | None:
        # Deliberately no scraping, authentication, or access-control circumvention.
        return None
