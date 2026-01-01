from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import pandas as pd

from .utils import get_json


GAMMA_BASE = "https://gamma-api.polymarket.com"


@dataclass(frozen=True)
class MarketRow:
    id: str
    question: str
    slug: str
    end_date: str | None
    volume_num: float | None
    liquidity_num: float | None
    outcomes: list[str]
    outcome_prices: list[float]


def _to_float(x: Any) -> float:
    try:
        return float(x)
    except Exception:
        return float("nan")


def fetch_active_markets_page(limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
    url = f"{GAMMA_BASE}/markets"
    return get_json(url, params={"active": "true", "limit": int(limit), "offset": int(offset)})


def find_markets_by_keyword(
    keyword: str,
    *,
    max_pages: int = 5,
    page_size: int = 100,
) -> pd.DataFrame:
    """
    Polymarket Gamma API 没有稳定的服务端搜索参数时，采用“分页拉取 + 客户端过滤”。
    """
    kw = (keyword or "").strip().lower()
    matches: list[MarketRow] = []

    for page in range(max_pages):
        offset = page * page_size
        items = fetch_active_markets_page(limit=page_size, offset=offset)
        if not items:
            break

        for m in items:
            q = (m.get("question") or "").strip()
            slug = (m.get("slug") or "").strip()
            hay = (q + " " + slug).lower()
            if kw and kw not in hay:
                continue

            outcomes = m.get("outcomes") or []
            prices = m.get("outcomePrices") or m.get("outcome_prices") or []
            outcome_prices = [_to_float(p) for p in prices]

            matches.append(
                MarketRow(
                    id=str(m.get("id", "")),
                    question=q,
                    slug=slug,
                    end_date=m.get("endDateIso") or m.get("endDate"),
                    volume_num=_to_float(m.get("volumeNum")) if m.get("volumeNum") is not None else None,
                    liquidity_num=_to_float(m.get("liquidityNum")) if m.get("liquidityNum") is not None else None,
                    outcomes=list(outcomes),
                    outcome_prices=outcome_prices,
                )
            )

    df = pd.DataFrame([r.__dict__ for r in matches])
    if not df.empty and "volume_num" in df.columns:
        df = df.sort_values(["volume_num"], ascending=False, na_position="last")
    return df.reset_index(drop=True)


def get_yes_price(market_row: dict[str, Any]) -> float | None:
    """
    尽量从 outcome_prices 找到 Yes 的价格（隐含概率）。没有则返回 None。
    """
    outcomes = market_row.get("outcomes") or []
    prices = market_row.get("outcome_prices") or []
    if not outcomes or not prices:
        return None
    try:
        idx = [o.lower() for o in outcomes].index("yes")
        p = float(prices[idx])
        if p != p:  # nan
            return None
        return p
    except Exception:
        return None


def parse_end_date_iso(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        # 2020-11-04T00:00:00Z
        if s.endswith("Z"):
            s = s.replace("Z", "+00:00")
        return datetime.fromisoformat(s)
    except Exception:
        return None
