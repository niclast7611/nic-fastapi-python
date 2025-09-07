"""
News Service

Fetches news articles and analyzes sentiment using AI.
"""

import os
from typing import Dict, Any, List
from datetime import datetime, timedelta
import logging
from newsapi import NewsApiClient
from .ai_service import AIService
from models.response_models import NewsSentimentAnalysis, NewsArticle


class NewsService:
    """Service for fetching news articles and analyzing sentiment."""
    
    def __init__(self):
        """Initialize the news service."""
        self.api_key = os.getenv("NEWS_API_KEY")
        if not self.api_key:
            raise ValueError("News API key is required")
        
        self.news_api = NewsApiClient(api_key=self.api_key)
        self.logger = logging.getLogger(__name__)
        
        try:
            self.ai_service = AIService()
        except Exception as e:
            self.logger.warning(f"Failed to initialize AI service: {e}")
            self.ai_service = None
        
    async def get_news_articles(self, ticker: str) -> NewsSentimentAnalysis:
        """
        Fetch news articles for the past 24 hours and analyze sentiment.
        
        Args:
            ticker: Stock symbol to fetch news for
            
        Returns:
            Dictionary containing news articles and sentiment analysis
        """
        try:
            # Calculate date range for last 24 hours
            end_date = datetime.now()
            start_date = end_date - timedelta(hours=24)
            
            # Format dates for News API
            from_date = start_date.strftime('%Y-%m-%d')
            to_date = end_date.strftime('%Y-%m-%d')
            
            self.logger.info(f"Fetching news for {ticker} from {from_date} to {to_date}")
            
            # Search for articles
            response = self.news_api.get_everything(
                q=f"{ticker} stock",
                from_param=from_date,
                to=to_date,
                language='en',
                sort_by='publishedAt',
                page_size=50
            )
            
            if response['status'] != 'ok':
                self.logger.warning(f"News API error: {response.get('message', 'Unknown error')}")
                return self._create_empty_response(ticker)
            
            articles = response.get('articles', [])
            self.logger.info(f"Found {len(articles)} articles for {ticker}")
            
            # Analyze sentiment if AI service is available
            if self.ai_service and articles:
                return await self.ai_service.analyze_news_sentiment(articles, ticker)
            else:
                return self._create_empty_response(ticker)
                
        except Exception as e:
            self.logger.error(f"Error fetching news for {ticker}: {e}")
            return self._create_empty_response(ticker)


    def _create_empty_response(self, ticker: str) -> NewsSentimentAnalysis:
        """Create empty response when no data is available."""
        from models.response_models import SentimentResponse, ShortTermSentiment
        
        return NewsSentimentAnalysis(
            ticker=ticker,
            total_articles=0,
            articles=[],
            sentiment_response=SentimentResponse(
                shortTermSentiment=ShortTermSentiment(
                    category="neutral",
                    score=0.0,
                    rationale="No news articles found for analysis"
                )
            ),
            analyzed_at=datetime.now()
        )
    
