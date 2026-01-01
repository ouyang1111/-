from __future__ import annotations

import textwrap

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.btc import fetch_btcusdt_15m
from src.model import implied_probability_from_yes_price, simple_up_probability_from_return
from src.polymarket import find_markets_by_keyword, get_yes_price


st.set_page_config(page_title="Polymarket × BTC 15m（教学版）", layout="wide")

st.title("Polymarket × BTC 15分钟涨跌（教学版可视化）")
st.caption(
    "提示：这是教学/研究用示例，不构成投资建议；预测市场与加密资产交易存在高风险。"
)


@st.cache_data(ttl=30)
def cached_btc(limit: int) -> pd.DataFrame:
    return fetch_btcusdt_15m(limit=limit)


@st.cache_data(ttl=60)
def cached_markets(keyword: str, max_pages: int, page_size: int) -> pd.DataFrame:
    return find_markets_by_keyword(keyword, max_pages=max_pages, page_size=page_size)


with st.sidebar:
    st.header("参数")
    st.subheader("BTC 数据")
    btc_limit = st.slider("K线数量（15m）", min_value=50, max_value=500, value=200, step=50)

    st.subheader("Polymarket 市场搜索")
    keyword = st.text_input("关键词（包含即匹配）", value="BTC")
    max_pages = st.slider("扫描页数（每页100）", min_value=1, max_value=15, value=5)
    page_size = 100

    st.subheader("简单模型（教学用）")
    scale = st.number_input("敏感度 scale（越小越敏感）", min_value=0.0005, max_value=0.02, value=0.0025, step=0.0005, format="%.4f")
    edge_threshold = st.number_input("提示阈值（模型-盘口）", min_value=0.00, max_value=0.50, value=0.05, step=0.01, format="%.2f")


col1, col2 = st.columns([1.1, 0.9], gap="large")

with col1:
    st.subheader("BTC 15m 走势")
    try:
        df_btc = cached_btc(btc_limit)
    except Exception as e:
        st.error(f"拉取 BTC 数据失败：{e}")
        st.stop()

    fig = go.Figure(
        data=[
            go.Candlestick(
                x=df_btc["time"],
                open=df_btc["open"],
                high=df_btc["high"],
                low=df_btc["low"],
                close=df_btc["close"],
                name="BTCUSDT 15m",
            )
        ]
    )
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

    p_model = simple_up_probability_from_return(df_btc, scale=scale)
    if p_model is not None:
        st.write(f"**简单模型：下一根15m上涨概率（教学用）**：`{p_model:.3f}`")
    else:
        st.write("**简单模型：**数据不足，无法计算。")


with col2:
    st.subheader("Polymarket：相关市场（活跃）")
    st.caption("做法：从Gamma分页拉取活跃市场，然后按关键词在本地过滤。")

    try:
        df_mkts = cached_markets(keyword, max_pages=max_pages, page_size=page_size)
    except Exception as e:
        st.error(f"拉取 Polymarket 市场失败：{e}")
        st.stop()

    if df_mkts.empty:
        st.warning("没找到匹配市场。可以尝试换关键词，比如：BTC、Bitcoin、15、15m。")
        st.stop()

    show_cols = ["id", "question", "end_date", "volume_num", "liquidity_num", "outcomes", "outcome_prices"]
    st.dataframe(df_mkts[show_cols], use_container_width=True, height=340)

    options = df_mkts["id"].astype(str).tolist()
    selected_id = st.selectbox("选择 market id", options=options, index=0)
    row = df_mkts[df_mkts["id"].astype(str) == str(selected_id)].iloc[0].to_dict()

    yes_price = get_yes_price(row)
    p_mkt = implied_probability_from_yes_price(yes_price)

    st.markdown("#### 盘口信息（基于 outcome_prices）")
    st.write(f"**问题**：{row.get('question')}")
    st.write(f"**outcomes**：{row.get('outcomes')}")
    st.write(f"**outcome_prices**：{row.get('outcome_prices')}")
    if p_mkt is not None:
        st.write(f"**隐含概率（Yes 价格）**：`{p_mkt:.3f}`")
    else:
        st.write("**隐含概率**：无法从该市场解析 Yes 价格（可能不是 Yes/No 市场）。")

    st.markdown("#### 教学用“优势值”对比")
    if p_model is not None and p_mkt is not None:
        edge = float(p_model - p_mkt)
        st.write(f"**edge = 模型 - 盘口**：`{edge:+.3f}`")
        if edge >= edge_threshold:
            st.success("提示：模型概率显著高于盘口（仅教学演示，不代表可套利/可盈利）。")
        elif edge <= -edge_threshold:
            st.info("提示：模型概率显著低于盘口（仅教学演示）。")
        else:
            st.write("提示：差异不大。")
    else:
        st.write("需要同时有：模型概率 & 盘口 Yes 概率 才能对比。")


st.divider()
st.subheader("下一步你可以做什么？")
st.markdown(
    textwrap.dedent(
        """
        - **更贴近“BTC 15分钟涨跌”的市场**：把关键词改成更精确的（比如某个具体市场标题的一部分），或者把常用 market id 记下来。
        - **把“教学模型”换成你认可的方法**：例如加入近1小时动量、波动率、成交量等特征，或做回测再决定是否使用。
        - **先做模拟/记录**：建议先只记录信号与结果，不要直接自动下单。
        """
    )
)

