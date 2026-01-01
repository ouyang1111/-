from __future__ import annotations

import time
from typing import Any

import requests


DEFAULT_HEADERS = {
    # Polymarket gamma API 在一些环境会对无 UA 的请求返回 403
    "User-Agent": "Mozilla/5.0 (compatible; btc15m-dashboard/1.0)",
}


class HttpError(RuntimeError):
    pass


def get_json(
    url: str,
    *,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout_s: int = 20,
    retries: int = 2,
    backoff_s: float = 0.6,
) -> Any:
    h = dict(DEFAULT_HEADERS)
    if headers:
        h.update(headers)

    last_err: Exception | None = None
    for attempt in range(retries + 1):
        try:
            r = requests.get(url, params=params, headers=h, timeout=timeout_s)
            if r.status_code >= 400:
                raise HttpError(f"HTTP {r.status_code}: {r.text[:200]}")
            return r.json()
        except Exception as e:  # noqa: BLE001 - 这里希望把网络错误统一重试
            last_err = e
            if attempt < retries:
                time.sleep(backoff_s * (2**attempt))
                continue
            raise

    raise RuntimeError(last_err)
