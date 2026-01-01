from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

import pandas as pd

from .utils import get_json


@dataclass(frozen=True)
class Candle:
    open_time: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


def fetch_btcusdt_15m(limit: int = 200) -> pd.DataFrame:
    """
    拉取 BTC 15m K 线（自动选择可用数据源）。
    返回 DataFrame: time, open, high, low, close, volume

    说明：
    - 一些环境会对 Binance API 返回 451（地域限制）。这里会自动回退到 Coinbase/Kraken。
    """
    limit = int(limit)

    # 1) Binance（优先：BTCUSDT）
    try:
        url = "https://api.binance.com/api/v3/klines"
        data = get_json(url, params={"symbol": "BTCUSDT", "interval": "15m", "limit": limit})
        rows = []
        for k in data:
            # [ openTime, open, high, low, close, volume, closeTime, ... ]
            t = datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc)
            rows.append(
                {
                    "time": t,
                    "open": float(k[1]),
                    "high": float(k[2]),
                    "low": float(k[3]),
                    "close": float(k[4]),
                    "volume": float(k[5]),
                }
            )
        return pd.DataFrame(rows).sort_values("time").reset_index(drop=True)
    except Exception:
        pass

    # 2) Coinbase Exchange（BTC-USD）
    try:
        url = "https://api.exchange.coinbase.com/products/BTC-USD/candles"
        data = get_json(url, params={"granularity": 900})
        # Coinbase: [ time, low, high, open, close, volume ]（按时间倒序）
        rows = []
        for k in data[: max(limit, 1)]:
            t = datetime.fromtimestamp(int(k[0]), tz=timezone.utc)
            rows.append(
                {
                    "time": t,
                    "open": float(k[3]),
                    "high": float(k[2]),
                    "low": float(k[1]),
                    "close": float(k[4]),
                    "volume": float(k[5]),
                }
            )
        return pd.DataFrame(rows).sort_values("time").reset_index(drop=True)
    except Exception:
        pass

    # 3) Kraken（XBTUSD）
    url = "https://api.kraken.com/0/public/OHLC"
    data = get_json(url, params={"pair": "XBTUSD", "interval": 15})
    # Kraken: result 里 key 可能是 XXBTZUSD
    result = data.get("result") or {}
    ohlc = None
    for k, v in result.items():
        if k == "last":
            continue
        ohlc = v
        break
    if not ohlc:
        raise RuntimeError("无法从 Kraken 返回中解析 OHLC 数据")

    rows = []
    for k in ohlc[-limit:]:
        # [ time, open, high, low, close, vwap, volume, count ]
        t = datetime.fromtimestamp(int(k[0]), tz=timezone.utc)
        rows.append(
            {
                "time": t,
                "open": float(k[1]),
                "high": float(k[2]),
                "low": float(k[3]),
                "close": float(k[4]),
                "volume": float(k[6]),
            }
        )
    df = pd.DataFrame(rows).sort_values("time").reset_index(drop=True)
    return df
