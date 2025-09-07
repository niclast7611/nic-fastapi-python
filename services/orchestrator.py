"""
Trading Orchestrator Service

This service coordinates the entire trading analysis workflow:
1. Market data collection (1s, 15min, 1hour candlesticks)
2. News sentiment analysis
3. Data aggregation
4. AI-powered trading recommendations
"""

from typing import Dict, Any
from datetime import datetime
import asyncio
from .news_service import NewsService
from .market_data_service import MarketDataService
from .ai_service import AIService
from models.response_models import (
    AnalysisResult, 
    TradingRecommendation, 
    MarketDataResponse,
    NewsSentimentAnalysis,
    ShortTermSentiment
)

class TradingOrchestrator:
    """
    Main orchestrator service that coordinates all trading analysis components.
    """
    
    def __init__(self):
        """Initialize the orchestrator with all required services."""
        # Initialize services
        self.news_service = NewsService()
        self.market_data_service = MarketDataService()
        self.ai_service = AIService()
    
    async def analyze_ticker(
        self, 
        ticker: str, 
    ) -> Dict[str, Any]:
        """
        Main analysis method that orchestrates the entire trading analysis workflow.
        
        Args:
            ticker: Stock symbol to analyze
            portfolio_amount: Available portfolio amount for trading
            risk_tolerance: Risk tolerance level (low/medium/high)
            
        Returns:
            Complete trading analysis with recommendations
        """
        try:
            aggregated_data = await self._parallel_data_collection(ticker)
            
            trading_recommendation = await self.ai_service.generate_trading_recommendation(aggregated_data, ticker)
            
            # 4. Return structured analysis result
            return AnalysisResult(
                ticker=ticker.upper(),
                trading_recommendation=trading_recommendation,
                status='success'
            )
            
        except Exception as e:
            return AnalysisResult(
                ticker=ticker.upper(),
                error=str(e),
                status='error'
            )
    
    async def collect_market_data(self, ticker: str) -> MarketDataResponse:
        """
        Collect market data for the specified ticker across multiple timeframes.
        
        Args:
            ticker: Stock symbol to collect data for
            
        Returns:
            Dictionary containing 1min, 15min, and 1hour candlestick data
        """
        try:
            return await self.market_data_service.get_market_data(ticker, limit=100)
            
        except Exception as e:
            return MarketDataResponse(
                candlestick_data_1min=[],
                candlestick_data_15min=[],
                candlestick_data_1hour=[]
            )
    
    async def analyze_news_sentiment(self, ticker: str) -> ShortTermSentiment:
        """
        Fetch and analyze news sentiment for the specified ticker.
        
        Args:
            ticker: Stock symbol to analyze news for
            
        Returns:
            ShortTermSentiment object containing sentiment analysis
        """
        try:
            news_data = await self.news_service.get_news_articles(ticker)
            return news_data.sentiment_response.shortTermSentiment
            
        except Exception as e:
            return ShortTermSentiment(
                category="neutral",
                score=0.0,
                rationale="News analysis failed - no sentiment data available"
            )

    async def _parallel_data_collection(self, ticker: str) -> Dict[str, Any]:
        """
        Collect market data and news sentiment in parallel for efficiency.
        
        Args:
            ticker: Stock symbol to collect data for
            
        Returns:
            Tuple of (market_data, news_data)
        """
        try:
            # Run market data and news collection concurrently
            market_data, news_data = await asyncio.gather(
                self.collect_market_data(ticker),
                self.analyze_news_sentiment(ticker),
                return_exceptions=True
            )
            
            # Handle exceptions gracefully
            if isinstance(market_data, Exception):
                market_data = MarketDataResponse(
                    candlestick_data_1min=[],
                    candlestick_data_15min=[],
                    candlestick_data_1hour=[]
                )
            
            if isinstance(news_data, Exception):
                news_data = ShortTermSentiment(
                    category="neutral",
                    score=0.0,
                    rationale="News analysis failed - no sentiment data available"
                )
            return {
                'candles': market_data.model_dump() if hasattr(market_data, 'model_dump') else market_data,
                'news_sentiment': news_data.model_dump() if hasattr(news_data, 'model_dump') else news_data
            }
            
        except Exception as e:
            # Fallback error handling
            error_market_data = MarketDataResponse(
                candlestick_data_1min=[],
                candlestick_data_15min=[],
                candlestick_data_1hour=[]
            )
            
            error_news_data = ShortTermSentiment(
                category="neutral",
                score=0.0,
                rationale="News analysis failed - no sentiment data available"
            )
            
            return {
                'candles': error_market_data.model_dump(),
                'news_sentiment': error_news_data.model_dump()
            }