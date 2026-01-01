from __future__ import annotations

import math

import pandas as pd


def sigmoid(x: float) -> float:
    # 防止溢出
    if x >= 0:
        z = math.exp(-x)
        return 1 / (1 + z)
    z = math.exp(x)
    return z / (1 + z)


def simple_up_probability_from_return(
    df_15m: pd.DataFrame,
    *,
    scale: float = 0.0025,
) -> float | None:
    """
    一个“教学用”的超简单模型：
    - 用最近一根 15m K 线的对数收益作为信号
    - 用 sigmoid 映射到 (0,1) 作为“上涨概率”

    scale 越小，对波动越敏感；越大越“保守”接近 0.5。
    """
    if df_15m is None or df_15m.empty or len(df_15m) < 2:
        return None
    close = float(df_15m["close"].iloc[-1])
    prev = float(df_15m["close"].iloc[-2])
    if close <= 0 or prev <= 0:
        return None
    r = math.log(close / prev)
    if scale <= 0:
        return None
    return float(sigmoid(r / scale))


def implied_probability_from_yes_price(yes_price: float | None) -> float | None:
    if yes_price is None:
        return None
    try:
        p = float(yes_price)
        if not (0 <= p <= 1):
            return None
        return p
    except Exception:
        return None
