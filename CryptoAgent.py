from typing import Dict, List
from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class HybridCryptoNER:
    def __init__(self):
        self.crypto_mapping = {
            'bitcoin': ['bitcoin', 'btc'],
            'ethereum': ['ethereum', 'eth'],
            'solana': ['solana', 'sol'],
            'cardano': ['cardano', 'ada'],
            'binance coin': ['bnb', 'binance coin'],
            'ripple': ['ripple', 'xrp'],
            'polkadot': ['polkadot', 'dot']
        }
        
        self.metric_keywords = {
            'price': ['price', 'value', 'cost'],
            'market_cap': ['market cap', 'market capitalization', 'mcap'],
            'volume': ['volume', 'trading volume', 'liquidity'],
            'rsi': ['rsi', 'relative strength index'],
            'sentiment': ['sentiment', 'mood', 'emotion', 'feeling'],
            'supply': ['supply', 'circulating supply', 'total supply']
        }
        
        self.timeframes = {
            'current': ['now', 'current', 'today', 'live'],
            '1d': ['yesterday', '24 hours', '1 day'],
            '7d': ['last week', '7 days', 'past week'],
            '30d': ['last month', '30 days', 'past month']
        }
    
    def extract_tokens(self, text: str) -> List[str]:
        text_lower = text.lower()
        found_tokens = []
        
        for canonical_name, aliases in self.crypto_mapping.items():
            for alias in aliases:
                if alias in text_lower:
                    found_tokens.append(canonical_name)
                    break
        
        return list(set(found_tokens))
    
    def extract_metrics(self, text: str) -> List[str]:
        text_lower = text.lower()
        found_metrics = []
        
        for metric, keywords in self.metric_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_metrics.append(metric)
                    break
        
        return found_metrics
    
    def extract_timeframe(self, text: str) -> str:
        text_lower = text.lower()
        
        for timeframe, keywords in self.timeframes.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return timeframe
        
        return 'current'
    
    def parse_query(self, text: str) -> Dict:
        return {
            'tokens': self.extract_tokens(text),
            'metrics': self.extract_metrics(text),
            'timeframe': self.extract_timeframe(text),
            'is_comparison': any(word in text.lower() for word in ['compare', 'vs', 'versus', 'against']),
            'raw_query': text
        }


class LocalEmbeddingModel:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Popular lightweight models:
        - "all-MiniLM-L6-v2" (384-dim, very fast, good quality)
        - "all-mpnet-base-v2" (768-dim, better quality, still fast)
        - "multi-qa-MiniLM-L6-cos-v1" (optimized for Q&A)
        - "paraphrase-albert-small-v2" (very small, very fast)
        """
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
    
    def encode(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts, convert_to_tensor=False)
    
    def encode_single(self, text: str) -> np.ndarray:
        return self.model.encode([text], convert_to_tensor=False)[0]


class HybridQueryUnderstandingLocal:
    def __init__(self):
        self.ner = HybridCryptoNER()
        self.embedding_model = LocalEmbeddingModel("all-MiniLM-L6-v2")
        self.analysis_embeddings = self._precompute_analysis_embeddings()
    
    def _precompute_analysis_embeddings(self) -> Dict[str, np.ndarray]:
        analysis_descriptions = {
            'price_analysis': "current price historical trends volatility support resistance levels price prediction patterns moving average",
            'fundamental_analysis': "market cap trading volume circulating supply tokenomics liquidity metrics fundamentals valuation supply demand",
            'technical_analysis': "RSI MACD moving averages technical indicators chart patterns momentum oscillators Bollinger bands stochastic",
            'sentiment_analysis': "social media sentiment news sentiment community engagement fear greed index market mood social buzz hype",
            'comparative_analysis': "compare comparison versus vs against difference between relative performance side by side contrast",
            'risk_analysis': "risks dangers warnings volatility concerns security issues regulatory problems potential downsides"
        }
        
        descriptions_list = list(analysis_descriptions.values())
        embeddings = self.embedding_model.encode(descriptions_list)
        
        return {
            analysis_type: embeddings[i] 
            for i, analysis_type in enumerate(analysis_descriptions.keys())
        }
    
    def _ner_based_analysis_selection(self, ner_results: Dict) -> List[str]:
        metric_mapping = {
            'price': 'price_analysis',
            'market_cap': 'fundamental_analysis', 
            'volume': 'fundamental_analysis',
            'supply': 'fundamental_analysis',
            'rsi': 'technical_analysis', 
            'macd': 'technical_analysis',
            'sentiment': 'sentiment_analysis'
        }
        
        analyses = set()
        for metric in ner_results['metrics']:
            if metric in metric_mapping:
                analyses.add(metric_mapping[metric])
        
        if ner_results.get('is_comparison', False):
            analyses.add('comparative_analysis')
        
        if not analyses:
            analyses = {'price_analysis', 'fundamental_analysis'}
        
        return list(analyses)
    
    def semantic_analysis_selection(self, query: str, ner_results: Dict) -> List[str]:
        query_embedding = self.embedding_model.encode_single(query)
        
        if hasattr(query_embedding, 'numpy'):
            query_embedding = query_embedding.numpy()
        
        similarities = {}
        for analysis_type, analysis_embedding in self.analysis_embeddings.items():
            if hasattr(analysis_embedding, 'numpy'):
                analysis_embedding = analysis_embedding.numpy()
                
            similarity = cosine_similarity(
                query_embedding.reshape(1, -1), 
                analysis_embedding.reshape(1, -1)
            )[0][0]
            similarities[analysis_type] = similarity
        
        for analysis_type, similarity in sorted(similarities.items(), key=lambda x: x[1], reverse=True):
            print(f"   {analysis_type}: {similarity:.3f}")
        
        threshold = 0.3
        selected_analyses = [
            analysis_type for analysis_type, similarity in similarities.items()
            if similarity > threshold
        ]
        
        if not selected_analyses:
            selected_analyses = self._ner_based_analysis_selection(ner_results)
        
        return selected_analyses


class LightweightCryptoAgent:
    def __init__(self, use_embeddings: bool = True):
        self.ner = HybridCryptoNER()
        self.use_embeddings = use_embeddings
        
        if use_embeddings:
            self.embedding_system = HybridQueryUnderstandingLocal()
        else:
            self.embedding_system = None
        
        self.conversation_memory = []
    
    def _needs_clarification(self, resolved_query: Dict) -> bool:
        if resolved_query.get('is_comparison', False) and len(resolved_query.get('tokens', [])) > 2:
            return True
        
        if not resolved_query.get('tokens', []) and resolved_query.get('metrics', []):
            return True
            
        return False
    
    def process_query(self, user_input: str) -> Dict:
        ner_results = self.ner.parse_query(user_input)
        
        if self.use_embeddings and self.embedding_system:
            analysis_types = self.embedding_system.semantic_analysis_selection(user_input, ner_results)
        else:
            analysis_types = self._ner_based_analysis_selection(ner_results)
        
        resolved_query = self._resolve_context(ner_results, self.conversation_memory)
        
        self.conversation_memory.append(resolved_query)
        if len(self.conversation_memory) > 5: 
            self.conversation_memory.pop(0)
        
        return {
            'ner_results': ner_results,
            'analysis_types': analysis_types,
            'resolved_query': resolved_query,
            'requires_clarification': self._needs_clarification(resolved_query)
        }
        
    def _resolve_context(self, current_ner: Dict, context: List) -> Dict:
        """Resolve ambiguous references using conversation context"""
        if not context:
            return current_ner
        
        last_query = context[-1] if context else None
        
        if not current_ner['tokens'] and last_query and last_query.get('tokens'):
            current_ner['tokens'] = last_query['tokens']
        
        if current_ner['is_comparison'] and len(current_ner['tokens']) == 1:
            if last_query and last_query.get('tokens'):
                for token in last_query['tokens']:
                    if token not in current_ner['tokens']:
                        current_ner['tokens'].append(token)
        
        return current_ner
    
    def _ner_based_analysis_selection(self, ner_results: Dict) -> List[str]:
        """Fallback analysis selection using only NER"""
        metric_mapping = {
            'price': 'price_analysis',
            'market_cap': 'fundamental_analysis', 
            'volume': 'fundamental_analysis',
            'supply': 'fundamental_analysis',
            'rsi': 'technical_analysis', 
            'macd': 'technical_analysis',
            'sentiment': 'sentiment_analysis'
        }
        
        analyses = set()
        for metric in ner_results['metrics']:
            if metric in metric_mapping:
                analyses.add(metric_mapping[metric])
        
        if ner_results.get('is_comparison', False):
            analyses.add('comparative_analysis')
        
        if not analyses:
            analyses = {'price_analysis', 'fundamental_analysis'}
        
        return list(analyses)