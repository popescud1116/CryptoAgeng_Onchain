from typing import List
from openai import OpenAI
from pycoingecko import CoinGeckoAPI
from CryptoAgent import LightweightCryptoAgent
from analysis import analyze_multiple_tokens
from prompts import prompt_engineer
from dotenv import load_dotenv
import os

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("BASE_URL")
MODEL = os.getenv("MODEL")
MY_API_KEY = os.getenv("MY_API_KEY")


current_coins = []
current_coins_info: List[dict] = []
# Known coin tokens for reference


# Load a finance-trained NER model from Hugging Face

def coin_list_handle() -> List[str]:
    cg = CoinGeckoAPI(demo_api_key=MY_API_KEY)
    coins = cg.get_coins_list()
    coins_namelist = [x for c in coins for x in (c["name"], c["symbol"].upper())]
    return coins_namelist

def coin_info_handle(coin_tokens: List[str]) -> dict:
    cg = CoinGeckoAPI(demo_api_key=MY_API_KEY)
    coin_info = cg.get_coins_markets(vs_currency='usd', ids=coin_tokens, order='market_cap_desc', per_page=100, page=1, sparkline=False)
    return coin_info

def ask_openai_via_primary(messages):
    try:
        client = OpenAI(api_key=OPENAI_API_KEY, base_url=BASE_URL)
        response = client.chat.completions.create(
                    model=MODEL,
                    messages=messages)

        answer = response.choices[0].message.content
        return answer
    except Exception as e:
        print("LLM call failed:", e)
        return None


def analyze_crypto(user_input: str):
    agent = LightweightCryptoAgent(use_embeddings=True)
    result = agent.process_query(user_input)
    coin_tokens = result['resolved_query'].get('tokens', [])
    metrics = result["resolved_query"].get('metrics', [])
    analysis = analyze_multiple_tokens(coin_tokens, metrics)
    completed_prompt = prompt_engineer(user_input, analysis)
    
    return {"role": "user", "content": completed_prompt}
    



