from datetime import datetime, timezone
from typing import Any, Dict, List

import httpx

from app.config import get_settings


class GitHubService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _headers(self) -> Dict[str, str]:
        headers = {"Accept": "application/vnd.github+json"}
        if self.settings.github_token:
            headers["Authorization"] = "Bearer {0}".format(self.settings.github_token)
        return headers

    def fetch_stale_issues(self, owner: str, repo: str, stale_days: int) -> List[Dict[str, Any]]:
        url = "https://api.github.com/repos/{0}/{1}/issues".format(owner, repo)
        with httpx.Client(timeout=30.0) as client:
            response = client.get(
                url,
                headers=self._headers(),
                params={"state": "open", "per_page": 100, "sort": "updated", "direction": "asc"},
            )
            response.raise_for_status()
            raw_issues = response.json()

        now = datetime.now(timezone.utc)
        normalized = []
        for item in raw_issues:
            if "pull_request" in item:
                continue
            created_at = datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
            age_days = (now - created_at).days
            if age_days < stale_days:
                continue
            normalized.append(
                {
                    "github_issue_number": item["number"],
                    "repo": "{0}/{1}".format(owner, repo),
                    "title": item["title"],
                    "body": item.get("body") or "",
                    "state": item.get("state", "open"),
                    "labels": [label["name"] for label in item.get("labels", [])],
                    "author": item.get("user", {}).get("login", ""),
                    "url": item.get("html_url", ""),
                    "created_at": item.get("created_at", ""),
                    "updated_at": item.get("updated_at", ""),
                    "age_days": age_days,
                    "comments_count": item.get("comments", 0),
                }
            )
        return normalized

    def demo_issues(self) -> List[Dict[str, Any]]:
        return [
            {
                "github_issue_number": 1421,
                "repo": "finserv/monorepo",
                "title": "Billing address update silently fails when apartment number is present",
                "body": "Steps to repro: Edit billing address, add apartment field, click save. Expected saved state. Actual: UI shows success but field does not persist.",
                "state": "open",
                "labels": ["bug", "billing", "frontend"],
                "author": "support-bot",
                "url": "https://github.com/finserv/monorepo/issues/1421",
                "created_at": "2025-11-03T10:00:00Z",
                "updated_at": "2026-01-14T09:00:00Z",
                "age_days": 124,
                "comments_count": 4,
            },
            {
                "github_issue_number": 1447,
                "repo": "finserv/monorepo",
                "title": "Refactor auth and permissions stack before new admin launch",
                "body": "We should rethink current auth architecture, role inheritance, token issuance, and admin controls before the launch.",
                "state": "open",
                "labels": ["enhancement", "auth", "architecture"],
                "author": "vp-eng",
                "url": "https://github.com/finserv/monorepo/issues/1447",
                "created_at": "2025-12-05T11:00:00Z",
                "updated_at": "2026-02-01T08:00:00Z",
                "age_days": 93,
                "comments_count": 9,
            },
            {
                "github_issue_number": 1488,
                "repo": "finserv/monorepo",
                "title": "CSV export breaks for reports with more than 500 rows",
                "body": "Customer success reproduced this on /reports/export. Expected CSV file download. Actual 500 error. Likely related to serializer memory usage.",
                "state": "open",
                "labels": ["bug", "backend", "reporting"],
                "author": "customer-success",
                "url": "https://github.com/finserv/monorepo/issues/1488",
                "created_at": "2025-10-19T15:00:00Z",
                "updated_at": "2026-01-26T15:00:00Z",
                "age_days": 139,
                "comments_count": 2,
            },
            {
                "github_issue_number": 1510,
                "repo": "finserv/monorepo",
                "title": "Fix flaky dashboard test",
                "body": "dashboard.spec.ts intermittently fails on CI. Please make it stable.",
                "state": "open",
                "labels": ["test", "flaky"],
                "author": "qa-engineer",
                "url": "https://github.com/finserv/monorepo/issues/1510",
                "created_at": "2025-11-21T10:00:00Z",
                "updated_at": "2026-02-11T13:00:00Z",
                "age_days": 106,
                "comments_count": 3,
            },
            {
                "github_issue_number": 1533,
                "repo": "finserv/monorepo",
                "title": "Profile save is broken",
                "body": "Customers say profile save is broken.",
                "state": "open",
                "labels": ["bug"],
                "author": "support-bot",
                "url": "https://github.com/finserv/monorepo/issues/1533",
                "created_at": "2025-11-29T09:00:00Z",
                "updated_at": "2026-02-10T11:00:00Z",
                "age_days": 98,
                "comments_count": 1,
            },
        ]
