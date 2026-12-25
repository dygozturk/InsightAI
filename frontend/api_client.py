"""HTTP client for the InsightAI backend API."""

import json
import os
from pathlib import Path

import requests


DEFAULT_API_URL = "http://127.0.0.1:8000"
DEFAULT_TIMEOUT = (3.05, 120)
HEALTH_TIMEOUT = (3.05, 5)


class APIClientError(Exception):
    """Represent an API or communication failure."""

    def __init__(
        self,
        code: str,
        detail: str,
        status_code: int | None = None,
    ):
        self.code = code
        self.detail = detail
        self.status_code = status_code

        super().__init__(detail)


class InsightAPIClient:
    """Communicate with the InsightAI REST API."""

    def __init__(
        self,
        base_url: str | None = None,
    ):
        self.base_url = (
            base_url
            or os.getenv("INSIGHTAI_API_URL")
            or DEFAULT_API_URL
        ).rstrip("/")

    def _request(
        self,
        method: str,
        path: str,
        timeout: tuple[float, float] = DEFAULT_TIMEOUT,
        **kwargs,
    ) -> dict:
        """Send a request and validate the response."""

        try:
            response = requests.request(
                method,
                f"{self.base_url}{path}",
                timeout=timeout,
                allow_redirects=False,
                **kwargs,
            )

        except requests.exceptions.Timeout as exc:
            raise APIClientError(
                "timeout",
                "The API request timed out.",
            ) from exc

        except requests.exceptions.ConnectionError as exc:
            raise APIClientError(
                "connection_error",
                "Unable to connect to the InsightAI API.",
            ) from exc

        except requests.exceptions.RequestException as exc:
            raise APIClientError(
                "request_error",
                "The API request failed.",
            ) from exc

        try:
            payload = response.json()

        except ValueError:
            payload = None

        if not 200 <= response.status_code < 300:
            code = "http_error"
            detail = "The API returned an error."

            if isinstance(payload, dict):
                if isinstance(payload.get("code"), str):
                    code = payload["code"]

                if isinstance(payload.get("detail"), str):
                    detail = payload["detail"]

            raise APIClientError(
                code,
                detail,
                response.status_code,
            )

        if not isinstance(payload, dict):
            raise APIClientError(
                "invalid_response",
                "The API returned an invalid response.",
                response.status_code,
            )

        return payload

    def get_health(self) -> dict:
        """Check the availability of the backend API."""

        return self._request(
            "GET",
            "/health",
            timeout=HEALTH_TIMEOUT,
        )

    @staticmethod
    def _file_part(
        filename: str,
        content: bytes,
    ) -> tuple[str, bytes, str]:
        """Prepare a multipart file attachment."""

        suffix = Path(filename).suffix.lower()

        content_types = {
            ".csv": "text/csv",
            ".xlsx": (
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            ),
        }

        content_type = content_types.get(
            suffix,
            "application/octet-stream",
        )

        return filename, content, content_type

    def analyze_dataset(
        self,
        filename: str,
        content: bytes,
        engine: str = "pandas",
    ) -> dict:
        """Upload a dataset and request an analysis report."""

        return self._request(
            "POST",
            "/analysis/upload",
            params={"engine": engine},
            files={
                "file": self._file_part(
                    filename,
                    content,
                )
            },
        )

    def query_dataset(
        self,
        filename: str,
        content: bytes,
        plan: dict,
    ) -> dict:
        """Execute a structured analytical query."""

        try:
            serialized_plan = json.dumps(
                plan,
                allow_nan=False,
            )

        except (TypeError, ValueError) as exc:
            raise APIClientError(
                "invalid_query_plan",
                "Query plan must be JSON-serializable.",
            ) from exc

        return self._request(
            "POST",
            "/analysis/query",
            files={
                "file": self._file_part(
                    filename,
                    content,
                )
            },
            data={
                "plan": serialized_plan,
            },
        )
