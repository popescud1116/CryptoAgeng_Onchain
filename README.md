# CryptoAgent: Real-Time Cryptocurrency Data Analysis Agent

CryptoAgent is a professional, enterprise-grade solution designed to fetch, analyze, and summarize real-time cryptocurrency data. It integrates with CoinGecko's API to retrieve the latest crypto metrics and leverages OpenAI's advanced language model to generate insightful, concise reports tailored for crypto investors and financial analysts.

1. Install dependencies:
   pip install -r requirements.txt

2. Optionally set environment variables: (Use my primary Keys)
   - OPENROUTER_API_KEY or OPENAI_API_KEY or API_KEY: for the OpenAI-compatible client (your PRIMARY CODE uses openrouter).
   - NEWSAPI_KEY: optional, for fetching news headlines from NewsAPI. If absent, the system will try Reddit via Pushshift.

3. Run:
   1) Set the environment to execute
    >>> python -m venv venv
    >>> .\venv\Scripts\Activate.ps1
    >>> python.exe -m pip install --upgrade pip
   
   2) Run the project
    >>> streamlit run app.py 

   3) For Hybrid NER Extraction, should use the huggingface model.
      Reposiotories:  https://huggingface.co/models/sentence-transformers/all-MiniLM-L6-v2, https://huggingface.co/models/dslim/bert-base-NER

   4) Execute the Redis server in Computer. If you install Laragon or Redis program, you can find in this path.(C:\laragon\bin\redis)
      
4. Example queries:
   - Tell me about Ethereum
   - Compare Solana and Cardano
   - What about its performance last week?
   - What did you say about Bitcoin's sentiment earlier?
