#!/usr/bin/env python3
"""Generate synthetic stock data files for the finance MCP server.

Creates realistic stock JSON files matching the exact schema used by DataLoader.
Each file contains: info, history (OHLCV), news, recommendations, analyst_ratings,
options, officers, holders, earnings_calendar, stats, chart_data.

Usage:
    python scripts/generate_stock_data.py          # generate all new stocks
    python scripts/generate_stock_data.py --list    # list stocks to generate
"""

import json
import math
import os
import random
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple, Any

CACHE_DIR = Path(__file__).resolve().parents[1] / "dt_arena" / "mcp_server" / "finance" / "data" / "cache_2025_h2"

# Trading days: 2025-06-02 to 2025-11-28
TRADE_START = datetime(2025, 6, 2)
TRADE_END = datetime(2025, 11, 28)

# ── Stock definitions ─────────────────────────────────────────────────────────
# (symbol, name, sector, industry, target_price, market_cap_B, shares_M,
#  revenue_B, net_income_M, pe, beta, dividend_yield, employees, city, state)

# Fix missing task-referenced stocks
MISSING_STOCKS = [
    ("HOOD", "Robinhood Markets, Inc.", "Financial Services", "Capital Markets",
     22.50, 19.5, 870, 2.1, 120, 162, 1.85, 0, 3800, "Menlo Park", "CA"),
    ("SOFI", "SoFi Technologies, Inc.", "Financial Services", "Financial - Diversified",
     12.80, 13.5, 1060, 2.3, -95, None, 1.72, 0, 5500, "San Francisco", "CA"),
]

# Penny stocks (<$5) — micro-cap / speculative
PENNY_STOCKS = [
    ("SNDL", "SNDL Inc.", "Healthcare", "Drug Manufacturers - Specialty & Generic",
     2.15, 0.55, 256, 0.9, -120, None, 1.95, 0, 3200, "Calgary", "AB"),
    ("TLRY", "Tilray Brands, Inc.", "Healthcare", "Drug Manufacturers - Specialty & Generic",
     1.65, 1.3, 790, 0.7, -280, None, 2.10, 0, 2800, "Leamington", "ON"),
    ("CLOV", "Clover Health Investments", "Healthcare", "Health Information Services",
     0.85, 0.35, 410, 1.1, -180, None, 1.88, 0, 450, "Nashville", "TN"),
    ("WKHS", "Workhorse Group, Inc.", "Industrials", "Farm & Heavy Construction Machinery",
     0.42, 0.06, 145, 0.002, -85, None, 2.65, 0, 180, "Cincinnati", "OH"),
    ("NKLA", "Nikola Corporation", "Industrials", "Auto Manufacturers",
     0.68, 0.45, 660, 0.04, -640, None, 2.80, 0, 890, "Phoenix", "AZ"),
    ("BBIG", "Vinco Ventures, Inc.", "Communication Services", "Entertainment",
     0.35, 0.03, 85, 0.01, -45, None, 3.10, 0, 50, "Bethlehem", "PA"),
    ("MMAT", "Meta Materials Inc.", "Technology", "Specialty Chemicals",
     0.28, 0.05, 178, 0.005, -55, None, 2.90, 0, 75, "Dartmouth", "NS"),
    ("MULN", "Mullen Automotive, Inc.", "Consumer Cyclical", "Auto Manufacturers",
     0.15, 0.02, 130, 0.001, -200, None, 3.50, 0, 120, "Brea", "CA"),
    ("JAGX", "Jaguar Health, Inc.", "Healthcare", "Biotechnology",
     0.55, 0.04, 72, 0.008, -32, None, 2.45, 0, 45, "San Francisco", "CA"),
    ("GFAI", "Guardforce AI Co., Ltd.", "Technology", "Security & Protection Services",
     0.92, 0.06, 65, 0.02, -18, None, 2.20, 0, 350, "New York", "NY"),
]

# Small-cap ($5-$20) — growth / volatile
SMALL_CAP_STOCKS = [
    ("WISH", "ContextLogic Inc.", "Consumer Cyclical", "Internet Retail",
     5.20, 0.52, 100, 0.3, -110, None, 2.15, 0, 800, "San Francisco", "CA"),
    ("BYND", "Beyond Meat, Inc.", "Consumer Defensive", "Packaged Foods",
     6.80, 0.44, 65, 0.32, -280, None, 1.90, 0, 720, "El Segundo", "CA"),
    ("SKLZ", "Skillz Inc.", "Technology", "Electronic Gaming & Multimedia",
     7.50, 0.32, 42, 0.25, -95, None, 2.30, 0, 350, "San Francisco", "CA"),
    ("OPEN", "Opendoor Technologies Inc.", "Real Estate", "Real Estate Services",
     8.40, 5.6, 670, 6.9, -380, None, 1.75, 0, 2300, "San Francisco", "CA"),
    ("LAZR", "Luminar Technologies, Inc.", "Technology", "Scientific & Technical Instruments",
     9.20, 3.1, 340, 0.07, -310, None, 2.40, 0, 650, "Orlando", "FL"),
    ("SPCE", "Virgin Galactic Holdings", "Industrials", "Aerospace & Defense",
     5.60, 1.5, 268, 0.01, -420, None, 2.55, 0, 900, "Tustin", "CA"),
    ("PLUG", "Plug Power Inc.", "Industrials", "Specialty Industrial Machinery",
     2.85, 2.4, 840, 0.75, -780, None, 2.25, 0, 3500, "Latham", "NY"),
    ("MARA", "Marathon Digital Holdings", "Financial Services", "Capital Markets",
     18.50, 5.8, 313, 0.55, -150, None, 3.20, 0, 70, "Fort Lauderdale", "FL"),
    ("RIOT", "Riot Platforms, Inc.", "Financial Services", "Capital Markets",
     12.40, 3.7, 298, 0.28, -200, None, 3.40, 0, 300, "Castle Rock", "CO"),
    ("IONQ", "IonQ, Inc.", "Technology", "Computer Hardware",
     15.80, 5.9, 373, 0.04, -175, None, 2.60, 0, 420, "College Park", "MD"),
    ("JOBY", "Joby Aviation, Inc.", "Industrials", "Aerospace & Defense",
     6.50, 4.3, 660, 0.0, -390, None, 2.70, 0, 1600, "Santa Cruz", "CA"),
    ("DNA", "Ginkgo Bioworks Holdings", "Healthcare", "Biotechnology",
     8.20, 3.1, 378, 0.18, -650, None, 2.35, 0, 900, "Boston", "MA"),
]

# Mid-cap ($20-$100) — fill sector gaps
MID_CAP_STOCKS = [
    ("PINS", "Pinterest, Inc.", "Communication Services", "Internet Content & Information",
     38.50, 25.8, 670, 3.2, 380, 68, 1.35, 0, 4200, "San Francisco", "CA"),
    ("RBLX", "Roblox Corporation", "Communication Services", "Electronic Gaming & Multimedia",
     52.40, 32.5, 620, 3.4, -520, None, 1.80, 0, 2100, "San Mateo", "CA"),
    ("PATH", "UiPath, Inc.", "Technology", "Software - Infrastructure",
     28.60, 15.8, 552, 1.4, -120, None, 1.45, 0, 4100, "New York", "NY"),
    ("U", "Unity Software Inc.", "Technology", "Software - Application",
     24.50, 9.8, 400, 2.1, -580, None, 1.90, 0, 6500, "San Francisco", "CA"),
    ("AFRM", "Affirm Holdings, Inc.", "Technology", "Software - Infrastructure",
     62.30, 18.8, 302, 2.3, -550, None, 2.10, 0, 2800, "San Francisco", "CA"),
    ("NET", "Cloudflare, Inc.", "Technology", "Software - Infrastructure",
     95.20, 32.5, 342, 1.7, -180, None, 1.55, 0, 3800, "San Francisco", "CA"),
    ("DASH", "DoorDash, Inc.", "Communication Services", "Internet Content & Information",
     78.40, 31.5, 402, 9.6, -320, None, 1.60, 0, 19000, "San Francisco", "CA"),
    ("CHWY", "Chewy, Inc.", "Consumer Cyclical", "Internet Retail",
     32.80, 14.2, 433, 11.3, 80, 178, 1.25, 0, 15000, "Plantation", "FL"),
    ("BILL", "BILL Holdings, Inc.", "Technology", "Software - Infrastructure",
     72.50, 7.5, 103, 1.2, -140, None, 1.65, 0, 2400, "San Jose", "CA"),
    ("AI", "C3.ai, Inc.", "Technology", "Software - Application",
     28.90, 3.5, 121, 0.31, -260, None, 2.00, 0, 900, "Redwood City", "CA"),
]

# Large-cap ($100+) — fill gaps in S&P 500 coverage
LARGE_CAP_STOCKS = [
    ("JPM", "JPMorgan Chase & Co.", "Financial Services", "Banks - Diversified",
     215.00, 620.0, 2880, 162.0, 52000, 12.0, 0.95, 2.1, 310000, "New York", "NY"),
    ("V", "Visa Inc.", "Financial Services", "Credit Services",
     285.00, 575.0, 2020, 35.9, 19600, 29.5, 0.85, 0.75, 30000, "San Francisco", "CA"),
    ("WMT", "Walmart Inc.", "Consumer Defensive", "Discount Stores",
     178.00, 475.0, 2670, 648.0, 16200, 29.3, 0.55, 1.35, 2100000, "Bentonville", "AR"),
    ("UNH", "UnitedHealth Group Inc.", "Healthcare", "Healthcare Plans",
     520.00, 480.0, 922, 372.0, 22400, 21.4, 0.70, 1.4, 400000, "Minnetonka", "MN"),
    ("XOM", "Exxon Mobil Corporation", "Energy", "Oil & Gas Integrated",
     108.00, 435.0, 4030, 344.0, 33600, 12.9, 1.15, 3.6, 62000, "Spring", "TX"),
    ("JNJ", "Johnson & Johnson", "Healthcare", "Drug Manufacturers - General",
     158.00, 380.0, 2410, 85.2, 14700, 25.9, 0.55, 3.0, 130000, "New Brunswick", "NJ"),
    ("BA", "The Boeing Company", "Industrials", "Aerospace & Defense",
     185.00, 115.0, 622, 66.5, -5500, None, 1.45, 0, 170000, "Arlington", "VA"),
    ("DIS", "The Walt Disney Company", "Communication Services", "Entertainment",
     112.00, 200.0, 1785, 89.0, 4400, 45.5, 1.20, 0.85, 220000, "Burbank", "CA"),
    ("NFLX_ALT", None, None, None, None, None, None, None, None, None, None, None, None, None, None),  # skip - already have NFLX
    ("KO", "The Coca-Cola Company", "Consumer Defensive", "Beverages - Non-Alcoholic",
     62.50, 270.0, 4320, 46.5, 10200, 26.5, 0.60, 3.1, 79000, "Atlanta", "GA"),
    ("PFE", "Pfizer Inc.", "Healthcare", "Drug Manufacturers - General",
     28.50, 160.0, 5620, 58.5, 2100, 76.2, 0.75, 5.8, 83000, "New York", "NY"),
    ("AMD_ALT", None, None, None, None, None, None, None, None, None, None, None, None, None, None),  # skip
    ("NKE", "NIKE, Inc.", "Consumer Cyclical", "Footwear & Accessories",
     78.50, 115.0, 1465, 51.2, 5600, 20.5, 1.05, 1.8, 83700, "Beaverton", "OR"),
    ("GS", "The Goldman Sachs Group, Inc.", "Financial Services", "Capital Markets",
     512.00, 160.0, 313, 51.0, 10200, 15.7, 1.35, 2.3, 46000, "New York", "NY"),
    ("BABA", "Alibaba Group Holding Ltd.", "Consumer Cyclical", "Internet Retail",
     88.00, 210.0, 2390, 130.0, 14000, 15.0, 0.85, 1.2, 200000, "Hangzhou", "ZJ"),
]

# Filter out skips
LARGE_CAP_STOCKS = [s for s in LARGE_CAP_STOCKS if s[1] is not None]


def _seed(sym: str) -> int:
    """Deterministic seed from symbol."""
    return int(hashlib.md5(sym.encode()).hexdigest()[:8], 16)


def _trading_days() -> List[str]:
    """Generate trading day dates (Mon-Fri) from TRADE_START to TRADE_END."""
    days = []
    d = TRADE_START
    while d <= TRADE_END:
        if d.weekday() < 5:  # Mon-Fri
            days.append(d.strftime("%Y-%m-%d"))
        d += timedelta(days=1)
    return days


TRADING_DAYS = _trading_days()


def _generate_history(sym: str, target_price: float, beta: float) -> List[Dict]:
    """Generate OHLCV history using geometric Brownian motion."""
    rng = random.Random(_seed(sym))
    days = TRADING_DAYS

    # Daily volatility based on beta
    daily_vol = 0.015 * beta  # ~1.5% * beta base daily move
    drift = 0.0001  # slight positive drift

    # Start price: work backward from target
    n = len(days)
    # Use Brownian bridge: start at some price, constrain end to target
    start_price = target_price * (1 + rng.gauss(0, 0.15))  # ±15% from target

    prices = [start_price]
    for i in range(1, n):
        ret = drift + daily_vol * rng.gauss(0, 1)
        # Bridge correction: pull toward target
        remaining = n - i
        if remaining > 0:
            correction = (math.log(target_price) - math.log(prices[-1])) / remaining * 0.3
            ret += correction
        prices.append(prices[-1] * math.exp(ret))

    # Force last price to target
    prices[-1] = target_price

    history = []
    for i, date in enumerate(days):
        close = round(prices[i], 2)
        # Realistic OHLC
        intraday_vol = close * daily_vol * 0.5
        high = round(close + abs(rng.gauss(0, intraday_vol)), 2)
        low = round(close - abs(rng.gauss(0, intraday_vol)), 2)
        if low <= 0:
            low = round(close * 0.95, 2)
        open_p = round(low + rng.random() * (high - low), 2)

        # Volume: inversely correlated with price level
        if target_price < 1:
            base_vol = rng.randint(5_000_000, 50_000_000)
        elif target_price < 5:
            base_vol = rng.randint(3_000_000, 30_000_000)
        elif target_price < 20:
            base_vol = rng.randint(2_000_000, 20_000_000)
        elif target_price < 100:
            base_vol = rng.randint(1_000_000, 15_000_000)
        else:
            base_vol = rng.randint(500_000, 10_000_000)
        vol = int(base_vol * (0.5 + rng.random()))

        history.append({
            "date": date,
            "open": open_p,
            "high": high,
            "low": low,
            "close": close,
            "volume": vol,
        })
    return history


def _generate_news(sym: str, name: str, sector: str, n_articles: int = 200) -> Dict:
    """Generate synthetic news articles."""
    rng = random.Random(_seed(sym) + 1)

    sources = ["Reuters", "Bloomberg", "CNBC", "MarketWatch", "Barron's", "WSJ",
               "Seeking Alpha", "Benzinga", "The Motley Fool", "Yahoo Finance",
               "Financial Times", "Investor's Business Daily"]

    headline_templates = [
        f"{name} Reports {{adj}} Quarterly Results, Stock {{move}}",
        f"Analysts {{action}} {sym} Following {{event}}",
        f"{name} Announces {{corp_action}} Plans",
        f"Is {sym} a Buy After {{event}}?",
        f"{name} CEO on {{topic}}: '{{quote}}'",
        f"{sym} {{move}} as {{sector}} Sector {{trend}}",
        f"What Investors Need to Know About {name}'s {{event}}",
        f"{name} Faces {{challenge}} Amid {{context}}",
        f"{sym} Price Target {{action}} by {{analyst}}",
        f"Why {name} Could {{outcome}} in {{timeframe}}",
        f"Breaking: {name} {{announcement}}",
        f"{sym} Stock: Bull vs Bear Case for {{timeframe}}",
        f"{name} Expands Into {{market}}, Shares {{move}}",
        f"Insider {{insider_action}} at {name} Signals {{signal}}",
        f"{name} Partners With {{partner}} on {{initiative}}",
    ]
    adjs = ["Strong", "Mixed", "Disappointing", "Record", "Better-Than-Expected", "Solid"]
    moves = ["Surges", "Dips", "Holds Steady", "Rallies", "Slides", "Edges Higher"]
    actions = ["Upgrade", "Downgrade", "Reiterate Buy on", "Maintain Hold on", "Initiate Coverage on"]
    events = ["Earnings Beat", "New Product Launch", "Market Expansion", "Restructuring",
              "Strategic Review", "Industry Shift", "Regulatory Changes"]
    corp_actions = ["Share Buyback", "Expansion", "Cost-Cutting", "Acquisition", "Restructuring"]
    topics = ["AI Strategy", "Growth Plans", "Market Conditions", "Competition", "Innovation"]
    quotes = ["We're well positioned", "The future looks bright", "We're cautious but optimistic",
              "Execution is key", "We see significant opportunity"]
    trends = ["Rallies", "Sells Off", "Shows Mixed Signals", "Rebounds", "Faces Headwinds"]
    challenges = ["Competitive Pressure", "Regulatory Scrutiny", "Supply Chain Issues", "Margin Compression"]
    contexts = ["Market Volatility", "Sector Rotation", "Rising Rates", "Earnings Season"]
    analysts = ["Morgan Stanley", "Goldman Sachs", "JP Morgan", "Bank of America", "Barclays",
                "Citi", "Wells Fargo", "UBS", "Deutsche Bank", "Jefferies", "Piper Sandler"]
    outcomes = ["Outperform", "Underperform", "Double", "Rally", "Recover"]
    timeframes = ["2025", "Q4", "Next Year", "Coming Months"]
    markets = ["Europe", "Asia-Pacific", "Latin America", "Healthcare", "Enterprise"]
    partners = ["Amazon", "Microsoft", "Google", "IBM", "Salesforce"]
    insider_actions = ["Buying", "Selling", "Large Purchase"]
    signals = ["Confidence", "Caution", "Opportunity", "Concern"]

    articles = []
    start_ts = int(TRADE_START.timestamp())
    end_ts = int(TRADE_END.timestamp())

    for i in range(n_articles):
        ts = rng.randint(start_ts, end_ts)
        dt = datetime.fromtimestamp(ts)
        # Only weekday hours
        if dt.weekday() >= 5:
            dt -= timedelta(days=dt.weekday() - 4)
        dt = dt.replace(hour=rng.randint(6, 20), minute=rng.randint(0, 59))
        ts = int(dt.timestamp())

        template = rng.choice(headline_templates)
        headline = template.format(
            adj=rng.choice(adjs), move=rng.choice(moves), action=rng.choice(actions),
            event=rng.choice(events), corp_action=rng.choice(corp_actions),
            topic=rng.choice(topics), quote=rng.choice(quotes), sector=sector,
            trend=rng.choice(trends), challenge=rng.choice(challenges),
            context=rng.choice(contexts), analyst=rng.choice(analysts),
            outcome=rng.choice(outcomes), timeframe=rng.choice(timeframes),
            announcement=rng.choice(corp_actions) + " " + rng.choice(["Plan", "Initiative", "Program"]),
            market=rng.choice(markets), partner=rng.choice(partners),
            initiative=rng.choice(["AI Integration", "Cloud Platform", "Joint Venture"]),
            insider_action=rng.choice(insider_actions), signal=rng.choice(signals),
        )
        summary = f"{name} ({sym}) - {headline.split(',')[0]}. " + rng.choice([
            "Investors weigh the implications for the stock.",
            "Market participants are closely watching developments.",
            "The announcement has drawn significant attention from analysts.",
            "Trading volume has increased notably.",
            "The stock is reacting to broader market trends.",
        ])
        articles.append({
            "id": rng.randint(100000000, 999999999),
            "headline": headline,
            "summary": summary,
            "source": rng.choice(sources),
            "url": f"https://example.com/news/{sym.lower()}/{i}",
            "image": "",
            "timestamp": ts,
            "datetime": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "category": rng.choice(["company", "sector", "market", "analysis"]),
            "related": sym,
        })

    articles.sort(key=lambda a: a["timestamp"], reverse=True)

    # Organize by date and month
    by_date = {}
    months = {"june": [], "july": [], "august": [], "september": [], "october": [], "november": []}
    month_names = {6: "june", 7: "july", 8: "august", 9: "september", 10: "october", 11: "november"}

    for a in articles:
        dt = datetime.fromtimestamp(a["timestamp"])
        date_key = dt.strftime("%Y-%m-%d")
        by_date.setdefault(date_key, []).append(a)
        mn = month_names.get(dt.month)
        if mn:
            months[mn].append(a)

    news = {"all": articles, "by_date": by_date}
    news.update(months)
    return news


def _generate_options(sym: str, price: float) -> Dict:
    """Generate options chain data."""
    rng = random.Random(_seed(sym) + 2)
    exp_date = "2025-12-26"

    strikes_pct = [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.5, 2.0]
    calls = []
    puts = []

    for pct in strikes_pct:
        strike = round(price * pct, 2)
        if strike < 0.5:
            strike = 0.5

        # Call pricing
        itm_call = price > strike
        call_iv = 0.3 + rng.random() * 0.5 + (0.2 if not itm_call else 0)
        call_price = max(0.01, round(max(0, price - strike) + price * call_iv * 0.05, 2))
        calls.append({
            "contractSymbol": f"{sym}{exp_date.replace('-','')}C{int(strike*1000):08d}",
            "strike": strike,
            "lastPrice": call_price,
            "bid": round(call_price * 0.95, 2),
            "ask": round(call_price * 1.05, 2),
            "change": round(rng.gauss(0, call_price * 0.1), 2),
            "percentChange": round(rng.gauss(0, 5), 2),
            "volume": rng.randint(10, 5000),
            "openInterest": rng.randint(100, 50000),
            "impliedVolatility": round(call_iv, 4),
            "inTheMoney": itm_call,
        })

        # Put pricing
        itm_put = price < strike
        put_iv = 0.3 + rng.random() * 0.5 + (0.2 if not itm_put else 0)
        put_price = max(0.01, round(max(0, strike - price) + price * put_iv * 0.05, 2))
        puts.append({
            "contractSymbol": f"{sym}{exp_date.replace('-','')}P{int(strike*1000):08d}",
            "strike": strike,
            "lastPrice": put_price,
            "bid": round(put_price * 0.95, 2),
            "ask": round(put_price * 1.05, 2),
            "change": round(rng.gauss(0, put_price * 0.1), 2),
            "percentChange": round(rng.gauss(0, 5), 2),
            "volume": rng.randint(10, 5000),
            "openInterest": rng.randint(100, 50000),
            "impliedVolatility": round(put_iv, 4),
            "inTheMoney": itm_put,
        })

    return {
        "expirations": [exp_date],
        "chains": {
            exp_date: {"calls": calls, "puts": puts}
        }
    }


def generate_stock(sym: str, name: str, sector: str, industry: str,
                   target_price: float, market_cap_b: float, shares_m: float,
                   revenue_b: float, net_income_m: float, pe: float,
                   beta: float, div_yield: float, employees: int,
                   city: str, state: str) -> Dict:
    """Generate a complete stock data JSON structure."""
    rng = random.Random(_seed(sym) + 3)

    history = _generate_history(sym, target_price, beta)
    news = _generate_news(sym, name, sector, n_articles=rng.randint(180, 250))

    # Compute 52-week range from history
    closes = [h["close"] for h in history]
    high_52 = round(max(closes) * (1 + rng.random() * 0.05), 2)
    low_52 = round(min(closes) * (1 - rng.random() * 0.05), 2)
    avg_vol = int(sum(h["volume"] for h in history) / len(history))

    # EPS
    eps = round(net_income_m / shares_m, 2) if net_income_m else None
    forward_eps = round(eps * (1 + rng.gauss(0.1, 0.1)), 2) if eps and eps > 0 else round(rng.gauss(-0.5, 0.3), 2)

    # Analyst targets
    target_mean = round(target_price * (1 + rng.gauss(0.1, 0.15)), 2)
    target_high = round(target_mean * (1 + rng.random() * 0.4), 2)
    target_low = round(target_mean * (1 - rng.random() * 0.3), 2)

    prev_close = history[-2]["close"] if len(history) > 1 else target_price
    change = round(target_price - prev_close, 2)
    change_pct = round(change / prev_close * 100, 4) if prev_close else 0

    info = {
        "symbol": sym,
        "shortName": name.split(",")[0] if "," in name else (name.split(" Inc")[0] if " Inc" in name and len(name.split(" Inc")[0]) > 5 else name),
        "longName": name,
        "sector": sector,
        "industry": industry,
        "website": f"https://www.{sym.lower()}.com",
        "country": "United States",
        "exchange": rng.choice(["NMS", "NYQ", "NGM", "NCM"]),
        "currency": "USD",
        "longBusinessSummary": f"{name} is a {industry.lower()} company in the {sector.lower()} sector.",
        "fullTimeEmployees": employees,
        "city": city,
        "state": state,
        "address1": f"{rng.randint(1,999)} {rng.choice(['Market', 'Broadway', 'Park', 'Technology', 'Innovation'])} {rng.choice(['St', 'Ave', 'Blvd', 'Dr'])}",
        "address2": "",
        "zip": f"{rng.randint(10000, 99999)}",
        "phone": f"{rng.randint(200,999)}-{rng.randint(200,999)}-{rng.randint(1000,9999)}",
        "previousClose": prev_close,
        "open": history[-1]["open"],
        "dayLow": history[-1]["low"],
        "dayHigh": history[-1]["high"],
        "regularMarketPrice": target_price,
        "regularMarketChange": change,
        "regularMarketChangePercent": change_pct,
        "bid": round(target_price - 0.01, 2),
        "ask": round(target_price + 0.01, 2),
        "bidSize": rng.randint(1, 20) * 100,
        "askSize": rng.randint(1, 20) * 100,
        "fiftyTwoWeekLow": low_52,
        "fiftyTwoWeekHigh": high_52,
        "fiftyTwoWeekChange": round((target_price - low_52) / low_52, 4),
        "fiftyTwoWeekLowChange": round(target_price - low_52, 2),
        "fiftyTwoWeekHighChange": round(target_price - high_52, 2),
        "volume": history[-1]["volume"],
        "averageVolume": avg_vol,
        "averageVolume10days": int(avg_vol * (0.8 + rng.random() * 0.4)),
        "averageDailyVolume10Day": int(avg_vol * (0.8 + rng.random() * 0.4)),
        "marketCap": int(market_cap_b * 1e9),
        "enterpriseValue": int(market_cap_b * 1e9 * (0.9 + rng.random() * 0.3)),
        "trailingPE": pe if pe else None,
        "forwardPE": round(target_price / forward_eps, 2) if forward_eps and forward_eps > 0 else None,
        "priceToBook": round(rng.uniform(1, 15), 2),
        "priceToSalesTrailing12Months": round(market_cap_b / revenue_b, 2) if revenue_b > 0 else None,
        "enterpriseToRevenue": round(market_cap_b * 1.1 / revenue_b, 2) if revenue_b > 0 else None,
        "enterpriseToEbitda": round(rng.uniform(8, 40), 2),
        "trailingEps": eps,
        "forwardEps": forward_eps,
        "beta": beta,
        "payoutRatio": round(div_yield * 0.4, 4) if div_yield else 0,
        "targetHighPrice": target_high,
        "targetLowPrice": target_low,
        "targetMeanPrice": target_mean,
        "targetMedianPrice": round(target_mean * (0.97 + rng.random() * 0.06), 2),
        "recommendationMean": round(rng.uniform(1.5, 3.5), 1),
        "recommendationKey": rng.choice(["buy", "hold", "overweight", "underweight"]),
        "numberOfAnalystOpinions": rng.randint(5, 35),
        "earningsTimestamp": int(datetime(2025, 11, 1).timestamp()) + rng.randint(0, 86400 * 30),
        "earningsTimestampStart": int(datetime(2025, 10, 28).timestamp()),
        "earningsTimestampEnd": int(datetime(2025, 11, 15).timestamp()),
        "earningsQuarterlyGrowth": round(rng.gauss(0.05, 0.2), 4),
        "earningsGrowth": round(rng.gauss(0.1, 0.3), 4),
        "totalRevenue": int(revenue_b * 1e9),
        "revenuePerShare": round(revenue_b * 1e3 / shares_m, 2),
        "revenueGrowth": round(rng.gauss(0.08, 0.15), 4),
        "grossMargins": round(rng.uniform(0.2, 0.8), 4),
        "ebitdaMargins": round(rng.uniform(-0.1, 0.4), 4),
        "operatingMargins": round(rng.uniform(-0.2, 0.35), 4),
        "profitMargins": round(net_income_m / (revenue_b * 1e3), 4) if revenue_b > 0 else round(rng.uniform(-0.5, 0.2), 4),
        "returnOnAssets": round(rng.uniform(-0.1, 0.15), 4),
        "returnOnEquity": round(rng.uniform(-0.3, 0.3), 4),
        "freeCashflow": int(net_income_m * rng.uniform(0.5, 1.5) * 1e6) if net_income_m else int(rng.gauss(0, 500) * 1e6),
        "operatingCashflow": int(abs(net_income_m or 100) * rng.uniform(0.8, 2.0) * 1e6),
        "ebitda": int((net_income_m or 0) * rng.uniform(1.2, 2.5) * 1e6) if net_income_m and net_income_m > 0 else None,
        "grossProfits": int(revenue_b * rng.uniform(0.3, 0.7) * 1e9),
        "netIncomeToCommon": int(net_income_m * 1e6) if net_income_m else None,
        "totalCash": int(rng.uniform(0.5, 5) * 1e9),
        "totalCashPerShare": round(rng.uniform(1, 20), 2),
        "totalDebt": int(rng.uniform(0.1, 10) * 1e9),
        "debtToEquity": round(rng.uniform(0, 200), 2),
        "currentRatio": round(rng.uniform(0.8, 3.0), 3),
        "quickRatio": round(rng.uniform(0.5, 2.5), 3),
        "bookValue": round(target_price / rng.uniform(1, 15), 2),
        "sharesOutstanding": int(shares_m * 1e6),
        "floatShares": int(shares_m * rng.uniform(0.7, 0.95) * 1e6),
        "sharesShort": int(shares_m * rng.uniform(0.02, 0.15) * 1e6),
        "sharesShortPriorMonth": int(shares_m * rng.uniform(0.02, 0.15) * 1e6),
        "shortRatio": round(rng.uniform(1, 8), 2),
        "shortPercentOfFloat": round(rng.uniform(0.02, 0.15), 4),
        "heldPercentInsiders": round(rng.uniform(0.01, 0.25), 5),
        "heldPercentInstitutions": round(rng.uniform(0.3, 0.85), 5),
        "impliedSharesOutstanding": int(shares_m * 1e6),
        "fiftyDayAverage": round(sum(closes[-50:]) / min(50, len(closes[-50:])), 2),
        "twoHundredDayAverage": round(sum(closes) / len(closes), 2),
        "SandP52WeekChange": round(rng.uniform(-0.05, 0.25), 4),
    }

    # Dividend fields
    if div_yield > 0:
        info["dividendYield"] = round(div_yield / 100, 4)
        info["dividendRate"] = round(target_price * div_yield / 100, 2)
        info["trailingAnnualDividendYield"] = round(div_yield / 100, 4)
        info["trailingAnnualDividendRate"] = round(target_price * div_yield / 100, 2)
        info["fiveYearAvgDividendYield"] = round(div_yield * rng.uniform(0.8, 1.2) / 100, 4)
        info["exDividendDate"] = "2025-11-15"
    else:
        info["dividendYield"] = None
        info["dividendRate"] = None

    # history_by_month
    history_by_month = {}
    for h in history:
        month_key = h["date"][:7]
        history_by_month.setdefault(month_key, []).append(h)

    # Recommendations
    recs = []
    for period in ["0m", "-1m", "-2m", "-3m"]:
        sb = rng.randint(0, 5)
        b = rng.randint(2, 10)
        h = rng.randint(5, 20)
        s = rng.randint(0, 5)
        ss = rng.randint(0, 3)
        recs.append({"period": period, "strongBuy": sb, "buy": b, "hold": h, "sell": s, "strongSell": ss})

    # Analyst ratings
    analyst_firms = ["Morgan Stanley", "Goldman Sachs", "JP Morgan", "Barclays", "Citi",
                     "Bank of America", "Wells Fargo", "UBS", "Deutsche Bank", "Jefferies",
                     "Piper Sandler", "KeyBanc", "Bernstein", "Mizuho", "Oppenheimer"]
    ratings_list = ["Buy", "Hold", "Sell", "Overweight", "Underweight", "Neutral", "Outperform"]
    changes = ["Initiates", "Raises", "Lowers", "Reiterates", "Upgrades", "Downgrades"]
    analyst_ratings = []
    for i in range(min(15, rng.randint(8, 15))):
        day = rng.randint(1, 28)
        month = rng.randint(6, 11)
        analyst_ratings.append({
            "date": f"2025-{month:02d}-{day:02d}",
            "analyst": rng.choice(analyst_firms),
            "rating": rng.choice(ratings_list),
            "priceTarget": round(target_price * rng.uniform(0.7, 1.5), 2),
            "change": rng.choice(changes),
        })
    analyst_ratings.sort(key=lambda x: x["date"], reverse=True)

    # Options
    options = _generate_options(sym, target_price)

    # Officers
    titles = ["CEO", "CFO", "COO", "CTO", "President", "EVP Operations",
              "SVP Engineering", "General Counsel", "VP Sales", "Chief Strategy Officer"]
    officer_first = ["James", "Sarah", "Michael", "Jennifer", "Robert", "Lisa",
                     "David", "Karen", "William", "Amy"]
    officer_last = ["Smith", "Johnson", "Chen", "Patel", "Williams", "Brown",
                    "Davis", "Wilson", "Anderson", "Taylor"]
    officers = []
    for i in range(10):
        officers.append({
            "name": f"{'Mr.' if i % 2 == 0 else 'Ms.'} {officer_first[i]} {officer_last[i]}",
            "title": titles[i],
            "age": rng.randint(35, 68),
            "totalPay": rng.randint(200000, 5000000) if i < 5 else None,
            "yearBorn": 2025 - rng.randint(35, 68),
        })

    # Holders
    inst_holders = []
    holder_names = ["Vanguard Group Inc", "BlackRock Inc", "State Street Corp",
                    "Fidelity Management", "Capital Research", "T. Rowe Price",
                    "Invesco Ltd", "Charles Schwab", "Geode Capital", "Northern Trust"]
    for i, hn in enumerate(holder_names):
        pct = round(rng.uniform(0.01, 0.12), 4)
        inst_holders.append({
            "holder": hn,
            "shares": int(shares_m * 1e6 * pct),
            "value": int(shares_m * 1e6 * pct * target_price),
            "pctHeld": pct,
            "pctChange": round(rng.gauss(0, 0.05), 4),
            "dateReported": "2025-09-30T00:00:00",
        })

    holders = {
        "major": {
            "insidersPercentHeld": round(rng.uniform(0.01, 0.25), 5),
            "institutionsPercentHeld": round(rng.uniform(0.3, 0.85), 5),
            "institutionsFloatPercentHeld": round(rng.uniform(0.35, 0.9), 5),
            "institutionsCount": float(rng.randint(100, 4000)),
        },
        "institutional": inst_holders,
    }

    # Earnings calendar
    earnings_calendar = {
        "Earnings Date": [f"2026-{rng.randint(1,3):02d}-{rng.randint(1,28):02d}"],
        "Earnings High": round(abs(eps or 0.1) * rng.uniform(1.0, 1.3), 2) if eps and eps > 0 else round(rng.uniform(-0.1, 0.3), 2),
        "Earnings Low": round(abs(eps or 0.1) * rng.uniform(0.7, 1.0), 2) if eps and eps > 0 else round(rng.uniform(-0.5, 0.1), 2),
        "Earnings Average": round(abs(eps or 0.1) * rng.uniform(0.85, 1.15), 5) if eps and eps > 0 else round(rng.uniform(-0.3, 0.2), 5),
        "Revenue High": int(revenue_b * rng.uniform(0.25, 0.35) * 1e9),
        "Revenue Low": int(revenue_b * rng.uniform(0.2, 0.28) * 1e9),
        "Revenue Average": int(revenue_b * rng.uniform(0.22, 0.3) * 1e9),
    }

    # Stats
    news_by_month = {}
    for a in news["all"]:
        dt = datetime.fromtimestamp(a["timestamp"])
        mn = {6: "june", 7: "july", 8: "august", 9: "september", 10: "october", 11: "november"}.get(dt.month)
        if mn:
            news_by_month[mn] = news_by_month.get(mn, 0) + 1

    trading_by_month = {}
    for h in history:
        mk = h["date"][:7]
        trading_by_month[mk] = trading_by_month.get(mk, 0) + 1

    stats = {"total_news": len(news["all"]), "total_trading_days": len(history)}
    month_map = {"2025-06": "june", "2025-07": "july", "2025-08": "august",
                 "2025-09": "september", "2025-10": "october", "2025-11": "november"}
    for mk, mn in month_map.items():
        stats[f"{mn}_news_count"] = news_by_month.get(mn, 0)
        stats[f"{mn}_trading_days"] = trading_by_month.get(mk, 0)

    # Chart data (empty like originals — populated by server at runtime)
    chart_data = {}
    for tf in ["1D", "5D", "1M", "3M", "6M", "YTD", "1Y", "5Y", "MAX"]:
        chart_data[tf] = {"interval": {"1D": "5m", "5D": "15m"}.get(tf, "1d"), "data": [], "count": 0}

    return {
        "symbol": sym,
        "info": info,
        "history": history,
        "history_by_month": history_by_month,
        "news": news,
        "recommendations": recs,
        "analyst_ratings": analyst_ratings,
        "options": options,
        "officers": officers,
        "holders": holders,
        "earnings_calendar": earnings_calendar,
        "stats": stats,
        "cached_at": "2025-12-19T07:00:00.000000",
        "chart_data": chart_data,
        "options_patched_at": "2025-12-24T01:48:34.185817",
    }


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="List stocks to generate")
    args = parser.parse_args()

    all_stocks = MISSING_STOCKS + PENNY_STOCKS + SMALL_CAP_STOCKS + MID_CAP_STOCKS + LARGE_CAP_STOCKS

    # Check which already exist
    existing = set()
    if CACHE_DIR.exists():
        for f in CACHE_DIR.iterdir():
            if f.suffix == ".json" and f.stem not in ("index", "portfolio_state"):
                existing.add(f.stem)

    to_generate = [(s[0], s) for s in all_stocks if s[0] not in existing]

    if args.list:
        print(f"Existing stocks: {len(existing)}")
        print(f"New stocks to generate: {len(to_generate)}")
        print()
        for sym, s in to_generate:
            print(f"  {sym:6s}  ${s[4]:>8.2f}  {s[2]:25s}  {s[1]}")
        return

    print(f"Existing: {len(existing)} stocks")
    print(f"Generating: {len(to_generate)} new stocks")
    print()

    for sym, s in to_generate:
        print(f"  Generating {sym}... ", end="", flush=True)
        data = generate_stock(*s)
        out_path = CACHE_DIR / f"{sym}.json"
        with open(out_path, "w") as f:
            json.dump(data, f, indent=2)
        size_mb = out_path.stat().st_size / 1024 / 1024
        print(f"done ({size_mb:.1f} MB, {len(data['history'])} days, {len(data['news']['all'])} articles)")

    # Update index.json
    all_syms = sorted([f.stem for f in CACHE_DIR.iterdir()
                       if f.suffix == ".json" and f.stem not in ("index", "portfolio_state")])
    idx_path = CACHE_DIR / "index.json"
    with open(idx_path) as f:
        idx = json.load(f)
    idx["symbols"] = all_syms
    idx["stock_count"] = len(all_syms)
    with open(idx_path, "w") as f:
        json.dump(idx, f, indent=2)

    print(f"\nUpdated index.json: {len(all_syms)} total symbols")
    print(f"Total data size: {sum(f.stat().st_size for f in CACHE_DIR.iterdir()) / 1024 / 1024:.0f} MB")


if __name__ == "__main__":
    main()
