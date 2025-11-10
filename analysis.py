from typing import Any, Dict, List, Optional, Tuple
import math
import numpy
from pycoingecko import CoinGeckoAPI

cg = CoinGeckoAPI()

COIN_MAPPING = {
    'bitcoin': {'id': 'bitcoin', 'name': 'Bitcoin', 'symbol': 'btc'},
    'ethereum': {'id': 'ethereum', 'name': 'Ethereum', 'symbol': 'eth'},
    'solana': {'id': 'solana', 'name': 'Solana', 'symbol': 'sol'},
    'cardano': {'id': 'cardano', 'name': 'Cardano', 'symbol': 'ada'},
    'binance coin': {'id': 'binancecoin', 'name': 'Binance Coin', 'symbol': 'bnb'},
    'bnb': {'id': 'binancecoin', 'name': 'Binance Coin', 'symbol': 'bnb'},
    'ripple': {'id': 'ripple', 'name': 'Ripple', 'symbol': 'xrp'},
    'xrp': {'id': 'ripple', 'name': 'Ripple', 'symbol': 'xrp'},
    'polkadot': {'id': 'polkadot', 'name': 'Polkadot', 'symbol': 'dot'},
    'dogecoin': {'id': 'dogecoin', 'name': 'Dogecoin', 'symbol': 'doge'},
    'chainlink': {'id': 'chainlink', 'name': 'Chainlink', 'symbol': 'link'},
    'litecoin': {'id': 'litecoin', 'name': 'Litecoin', 'symbol': 'ltc'},
    'bitcoin cash': {'id': 'bitcoin-cash', 'name': 'Bitcoin Cash', 'symbol': 'bch'},
    'stellar': {'id': 'stellar', 'name': 'Stellar', 'symbol': 'xlm'},
    'monero': {'id': 'monero', 'name': 'Monero', 'symbol': 'xmr'},
    'ethereum classic': {'id': 'ethereum-classic', 'name': 'Ethereum Classic', 'symbol': 'etc'}
}

def pct(a: float, b: float) -> float:
    if b == 0:
        return 0.0
    return (a - b) / b * 100.0

def stddev(xs: List[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = sum(xs) / len(xs)
    var = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return math.sqrt(var)

def fmt_usd(x: Optional[float]) -> str:
    if x is None:
        return "N/A"
    if x >= 1_000_000_000:
        return f"${x/1_000_000_000:.2f}B"
    if x >= 1_000_000:
        return f"${x/1_000_000:.2f}M"
    if x >= 1_000:
        return f"${x/1_000:.2f}K"
    return f"${x:.2f}"

def fetch_coin_details(coin_id: str) -> Dict[str, Any]:
    try:
        return cg.get_coin_by_id(coin_id)
    except Exception as e:
        print(f"Error fetching details for {coin_id}: {e}")
        return {}

def fetch_market_chart(coin_id: str, days: int = 30) -> Dict[str, Any]:
    try:
        return cg.get_coin_market_chart_by_id(coin_id, vs_currency='usd', days=days)
    except Exception as e:
        print(f"Error fetching market chart for {coin_id}: {e}")
        return {"prices": [], "market_caps": [], "total_volumes": []}

def http_get(url: str) -> Any:
    import requests
    try:
        response = requests.get(url, timeout=10)
        return response.json()
    except Exception as e:
        print(f"HTTP GET error for {url}: {e}")
        return None

def calculate_moving_averages(prices: List[float], periods: List[int] = [7, 20, 50]) -> Dict[int, float]:
    ma_results = {}
    for period in periods:
        if len(prices) >= period:
            ma_results[period] = sum(prices[-period:]) / period
        else:
            ma_results[period] = sum(prices) / len(prices) if prices else 0.0
    return ma_results

def calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
    if len(prices) < period + 1:
        return None
    
    gains = []
    losses = []
    
    for i in range(1, len(prices)):
        change = prices[i] - prices[i-1]
        if change > 0:
            gains.append(change)
            losses.append(0.0)
        else:
            gains.append(0.0)
            losses.append(abs(change))
    
    if len(gains) < period:
        return None
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0:
        return 100.0
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def calculate_support_resistance(prices: List[float]) -> Tuple[float, float]:
    if not prices:
        return 0.0, 0.0
    
    support = min(prices[-20:]) if len(prices) >= 20 else min(prices)
    resistance = max(prices[-20:]) if len(prices) >= 20 else max(prices)
    
    return support, resistance

def normalize_coin_input(coin_input: Any) -> Dict[str, Any]:
    if isinstance(coin_input, dict):
        return coin_input
    elif isinstance(coin_input, str):
        # Look up coin by name/symbol
        coin_input_lower = coin_input.lower()
        for coin_name, coin_data in COIN_MAPPING.items():
            if coin_input_lower == coin_name.lower() or coin_input_lower == coin_data['symbol'].lower():
                return coin_data
        # If not found in mapping, create a basic coin object
        return {'id': coin_input_lower, 'name': coin_input.title(), 'symbol': coin_input_lower[:4]}
    else:
        return {'id': 'unknown', 'name': 'Unknown', 'symbol': 'UNKN'}

def build_market_cap_analysis(details: Dict[str, Any]) -> str:
    md = details.get("market_data", {})
    mcap = md.get("market_cap", {}).get("usd")
    rank = details.get("market_cap_rank")
    fdv = md.get("fully_diluted_valuation", {}).get("usd")
    circ_supply = md.get("circulating_supply")
    total_supply = md.get("total_supply")
    
    parts = ["## Market Cap Analysis"]
    
    if mcap:
        parts.append(f"- Current Market Cap: {fmt_usd(mcap)}")
        parts.append(f"- Market Cap Rank: #{rank if rank else 'N/A'}")
        
        if mcap > 10_000_000_000:
            cap_category = "Large Cap"
        elif mcap > 1_000_000_000:
            cap_category = "Mid Cap"
        else:
            cap_category = "Small Cap"
        parts.append(f"- Category: {cap_category}")
    
    if fdv and mcap:
        fdv_ratio = fdv / mcap if mcap > 0 else 0
        parts.append(f"- Fully Diluted Valuation: {fmt_usd(fdv)}")
        parts.append(f"- FDV/MCap Ratio: {fdv_ratio:.2f}x")
        if fdv_ratio > 2:
            parts.append("  ⚠️ High dilution potential")
    
    if circ_supply and total_supply:
        circulating_ratio = circ_supply / total_supply if total_supply > 0 else 1.0
        parts.append(f"- Circulating Supply: {circ_supply:,.0f}")
        parts.append(f"- Total Supply: {total_supply:,.0f}")
        parts.append(f"- Circulating Ratio: {circulating_ratio:.1%}")
    
    return "\n".join(parts)

def build_historical_price_analysis(chart: Dict[str, Any]) -> str:
    prices: List[List[float]] = chart.get("prices", [])
    if not prices:
        return "## Historical Price Analysis\n- No price data available"
    
    closes = [p[1] for p in prices]
    
    parts = ["## Historical Price Analysis"]
    
    # Time period analysis
    if len(closes) >= 2:
        current_price = closes[-1]
        
        # Calculate returns for different periods
        periods = [
            ("1d", 1), ("7d", 7), ("30d", 30), 
            ("90d", 90)
        ]
        
        for period_name, days in periods:
            if len(closes) >= days:
                period_return = pct(current_price, closes[-days])
                parts.append(f"- {period_name} Return: {period_return:+.2f}%")
        
        # Volatility analysis
        daily_returns = []
        for i in range(1, len(closes)):
            if closes[i-1] != 0:
                daily_return = (closes[i] - closes[i-1]) / closes[i-1] * 100
                daily_returns.append(daily_return)
        
        if daily_returns:
            volatility_30d = stddev(daily_returns[-30:]) if len(daily_returns) >= 30 else stddev(daily_returns)
            volatility_90d = stddev(daily_returns[-90:]) if len(daily_returns) >= 90 else stddev(daily_returns)
            
            parts.append(f"- 30d Volatility: {volatility_30d:.2f}%")
            parts.append(f"- 90d Volatility: {volatility_90d:.2f}%")
            
            if volatility_30d > 10:
                volatility_assessment = "High"
            elif volatility_30d > 5:
                volatility_assessment = "Medium"
            else:
                volatility_assessment = "Low"
            parts.append(f"- Volatility Assessment: {volatility_assessment}")
        
        support, resistance = calculate_support_resistance(closes)
        parts.append(f"- Support Level: {fmt_usd(support)}")
        parts.append(f"- Resistance Level: {fmt_usd(resistance)}")
        
        range_height = resistance - support
        if range_height > 0:
            position_pct = (current_price - support) / range_height * 100
            parts.append(f"- Position in Range: {position_pct:.1f}% (from support)")
    
    return "\n".join(parts)

def build_technical_analysis(chart: Dict[str, Any]) -> str:
    """Technical analysis with moving averages and RSI"""
    prices: List[List[float]] = chart.get("prices", [])
    if not prices:
        return "## Technical Analysis\n- No price data available"
    
    closes = [p[1] for p in prices]
    current_price = closes[-1] if closes else 0
    
    parts = ["## Technical Analysis"]
    
    ma_periods = [7, 20, 50, 200]
    moving_averages = calculate_moving_averages(closes, ma_periods)
    
    for period, ma_value in moving_averages.items():
        if ma_value > 0:
            price_vs_ma = (current_price - ma_value) / ma_value * 100
            position = "above" if price_vs_ma > 0 else "below"
            parts.append(f"- {period}D MA: {fmt_usd(ma_value)} (price {position} by {abs(price_vs_ma):.1f}%)")
    
    rsi = calculate_rsi(closes)
    if rsi:
        parts.append(f"- RSI (14): {rsi:.1f}")
        if rsi > 70:
            parts.append("  ⚠️ Overbought territory")
        elif rsi < 30:
            parts.append("  ⚠️ Oversold territory")
        else:
            parts.append("  Neutral territory")
    
    if len(closes) >= 50:
        ma_20 = moving_averages[20]
        ma_50 = moving_averages[50]
        if ma_20 > ma_50 and current_price > ma_20:
            parts.append("- Trend: Bullish (Golden Cross pattern)")
        elif ma_20 < ma_50 and current_price < ma_20:
            parts.append("- Trend: Bearish (Death Cross pattern)")
        else:
            parts.append("- Trend: Neutral/Consolidating")
    
    return "\n".join(parts)

def build_social_sentiment_analysis(details: Dict[str, Any]) -> str:
    """Comprehensive social media and market sentiment analysis"""
    parts = ["## Social Media & Sentiment Analysis"]
    
    up = details.get("sentiment_votes_up_percentage")
    down = details.get("sentiment_votes_down_percentage")
    community_score = details.get("community_score")
    developer_score = details.get("developer_score")
    
    if up is not None and down is not None:
        parts.append(f"- CoinGecko Sentiment: {up:.1f}% 👍 / {down:.1f}% 👎")
        if up > 60:
            parts.append("  📈 Bullish community sentiment")
        elif down > 60:
            parts.append("  📉 Bearish community sentiment")
        else:
            parts.append("  ↔️ Neutral community sentiment")
    
    if community_score is not None:
        parts.append(f"- Community Score: {community_score:.1f}/100")
    
    if developer_score is not None:
        parts.append(f"- Developer Score: {developer_score:.1f}/100")
        if developer_score > 80:
            parts.append("  🛠️ Strong development activity")
    
    links = details.get("links", {})
    if links:
        twitter_followers = links.get("twitter_screen_name")
        if twitter_followers:
            parts.append(f"- Twitter: @{twitter_followers}")
    
    subreddit = details.get("subreddit")
    if subreddit:
        parts.append(f"- Reddit: r/{subreddit}")
    
    try:
        fng = http_get("https://api.alternative.me/fng/")
        if isinstance(fng, dict) and fng.get("data"):
            last = fng["data"][0]
            val = last.get("value")
            cls = last.get("value_classification")
            if val and cls:
                parts.append(f"- Crypto Fear & Greed: {val}/100 ({cls})")
    except Exception:
        parts.append("- Fear & Greed: Data unavailable")
    
    if len(parts) == 1:
        parts.append("- No sentiment metrics available")
    
    return "\n".join(parts)

def build_fundamental_section(details: Dict[str, Any]) -> str:
    md = details.get("market_data", {})
    mcap = md.get("market_cap", {}).get("usd")
    vol24 = md.get("total_volume", {}).get("usd")
    circ = md.get("circulating_supply")
    total = md.get("total_supply")
    fdv = md.get("fully_diluted_valuation", {}).get("usd")
    rank = details.get("market_cap_rank")
    
    parts = [
        "## Fundamental Metrics",
        f"- Market Cap: {fmt_usd(mcap)} (rank #{rank if rank else 'N/A'})",
        f"- 24h Volume: {fmt_usd(vol24)}",
    ]
    
    if mcap and vol24 and mcap > 0:
        volume_ratio = (vol24 / mcap) * 100
        parts.append(f"- Volume/MCap Ratio: {volume_ratio:.2f}%")
        if volume_ratio > 10:
            parts.append("  🔥 High trading activity")
    
    parts.extend([
        f"- Circulating Supply: {circ if circ is not None else 'N/A':,}",
        f"- Total Supply: {total if total is not None else 'N/A':,}",
        f"- Fully Diluted Valuation: {fmt_usd(fdv)}",
    ])
    
    return "\n".join(parts)

def analyze_token(coin: Any, analysis_types: List[str]) -> Dict[str, Any]:
    coin_dict = normalize_coin_input(coin)
    
    coin_id = coin_dict.get("id")
    if not coin_id:
        return {"error": "No coin ID provided", "text": f"Error: Could not identify coin {coin}"}
    
    print(f"🔍 Analyzing token: {coin_dict.get('name', 'Unknown')} (ID: {coin_id})")
    print(f"📊 Analysis types requested: {analysis_types}")
    
    details = fetch_coin_details(coin_id)
    chart = fetch_market_chart(coin_id, days=90)
    
    sections: Dict[str, str] = {}
    
    analysis_mapping = {
        "market_cap": build_market_cap_analysis,
        "price": build_historical_price_analysis,
        "technical": build_technical_analysis,
        "sentiment": build_social_sentiment_analysis,
        "fundamental": build_fundamental_section,
        "price_analysis": build_historical_price_analysis,
        "fundamental_analysis": build_fundamental_section,
        "technical_analysis": build_technical_analysis,
        "sentiment_analysis": build_social_sentiment_analysis,
    }
    
    for analysis_type in analysis_types:
        if analysis_type in analysis_mapping:
            if analysis_type in ["price", "technical", "price_analysis", "technical_analysis"]:
                sections[analysis_type] = analysis_mapping[analysis_type](chart)
            else:
                sections[analysis_type] = analysis_mapping[analysis_type](details)
    
    header = f"# {coin_dict.get('name', 'Unknown')} ({coin_dict.get('symbol', 'N/A').upper()}) - Comprehensive Analysis\n\n"
    
    ordered_sections = []
    section_order = ["market_cap", "fundamental", "fundamental_analysis", "price", "price_analysis", "technical", "technical_analysis", "sentiment", "sentiment_analysis"]
    
    for section_type in section_order:
        if section_type in sections:
            ordered_sections.append(sections[section_type])
    
    body = "\n\n".join(ordered_sections)
    full_text = header + body
    
    return {
        "coin": coin_dict,
        "sections": sections,
        "text": full_text,
        "analysis_types": analysis_types
    }

def analyze_multiple_tokens(coins: List[Any], analysis_types: List[str]) -> List[Dict[str, Any]]:
    """Analyze multiple tokens and return comparison"""
    results = []
    for coin in coins:
        result = analyze_token(coin, analysis_types)
        results.append(result)
    return results

def compare_tokens(analysis_results: List[Dict[str, Any]]) -> str:
    if len(analysis_results) < 2:
        return "Need at least 2 tokens for comparison"
    
    coin_names = [result['coin'].get('name', 'Unknown') for result in analysis_results]
    
    comparison = [
        f"# Comparison: {' vs '.join(coin_names)}",
        "",
        "## Key Differences:",
    ]
    
    # Add comparison points based on available data
    comparison.extend([
        "- Review the individual analysis sections above for detailed metrics.",
        "- Compare market cap ranks to understand relative size and maturity.",
        "- Analyze volatility differences for risk assessment.",
        "- Check RSI levels for overbought/oversold conditions.",
        "- Consider sentiment scores for community strength.",
        "- Look at volume/MCap ratios for trading activity comparison.",
    ])
    
    return "\n".join(comparison)