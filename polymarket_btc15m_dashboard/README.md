# Polymarket × BTC 15分钟涨跌（中文教学版）

这是一个**本地可运行**的可视化示例程序：  
- 拉取 **BTCUSDT 15m K线**（默认用 Binance 公共接口）  
- 拉取 **Polymarket（Gamma API）活跃市场**，按关键词过滤  
- 在网页里展示：K线图、市场 `outcome_prices`、以及“教学用的简单概率对比”

> 免责声明：本项目仅用于学习/研究演示，不构成投资建议；预测市场与加密资产交易风险极高。

---

## 你需要安装什么（按顺序）

### 1) 安装 Python 3（建议 3.11+ 或 3.12）

- 官方下载页：`https://www.python.org/downloads/`

Linux（你现在的环境是 bash + Linux）通常也可以用包管理器安装，例如（Ubuntu/Debian）：

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
```

### 2) 安装 VS Code（可选，但非常推荐）

- 下载页：`https://code.visualstudio.com/Download`

### 3) 安装 Git（可选；**不放 GitHub 也能用**）

- 下载页：`https://git-scm.com/downloads`

Linux（Ubuntu/Debian）：

```bash
sudo apt update
sudo apt install -y git
```

---

## 运行（本地启动可视化网页）

在项目目录里执行：

```bash
cd polymarket_btc15m_dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

然后你会看到终端提示一个本地地址（通常是 `http://localhost:8501`），用浏览器打开即可。

---

## 常见问题

### 1) 可以保存在我的电脑本地吗？一定要保存在 GitHub 吗？

- **可以完全只保存在本地**：这个项目就是“本地文件 + 本地运行”，不需要 GitHub。
- **GitHub 不是必须**：它的主要作用是备份、版本管理、多设备同步、以后好协作。

### 2) 如果我想放到 GitHub，要怎么“设置文件夹/仓库”？

你可以这样理解：
- **文件夹**：你电脑上的目录，比如 `polymarket_btc15m_dashboard/`
- **Git 仓库（repo）**：在这个文件夹里加上一个隐藏目录 `.git/`，它会记录每次改动历史
- **GitHub 仓库**：把这个 Git 仓库“同步”到 GitHub 网站上

在本地把当前文件夹变成 Git 仓库：

```bash
cd polymarket_btc15m_dashboard
git init
git add .
git commit -m "init: polymarket btc 15m dashboard (edu)"
```

然后到 GitHub 网页新建一个仓库（例如叫 `polymarket-btc15m-dashboard`），再把本地仓库关联并推送（把下面的地址换成你自己的）：

```bash
git remote add origin https://github.com/<你的用户名>/polymarket-btc15m-dashboard.git
git branch -M main
git push -u origin main
```

> 安全提醒：**不要把私钥、助记词、交易所/钱包密钥**写进代码或提交到 GitHub。  

---

## 这个示例程序做了什么（非常简化）

- **BTC 15m**：用“最近一根K线收益”做一个 sigmoid 映射，得到教学用概率（不代表真实胜率）
- **Polymarket**：用 Gamma API 拉取活跃市场并过滤关键词，展示 `outcome_prices` 并尝试解析 Yes 概率
- **对比**：计算 `edge = 模型概率 - 盘口概率`，仅做演示提示

如果你下一步希望我把它升级成：
- 更准确的“BTC 15m 涨/跌”市场自动识别
- 记录/回测、生成报告
- 连接 Polymarket CLOB 盘口（更实时/更贴近交易）
- 或者做“模拟下单”

我可以继续一步一步带你做。
