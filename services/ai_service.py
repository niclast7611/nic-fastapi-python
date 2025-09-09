"""
AI Service

Unified service for AI-powered analysis including:
- News sentiment analysis
- Trading recommendations
"""

import os
import json
import logging
from typing import Dict, Any, List
from datetime import datetime
from openai import AsyncOpenAI
from models.response_models import (
    NewsSentimentAnalysis, 
    TradingRecommendation, 
    SentimentResponse, 
    ShortTermSentiment,
    NewsArticle
)


class AIService:
    """Unified AI service for news analysis and trading recommendations."""
    
    def __init__(self):
        """Initialize the AI service."""
        self.api_key = os.getenv("AI_API_KEY")
        
        if not self.api_key:
            raise ValueError("AI_API_KEY api key is required")
        
        self.logger = logging.getLogger(__name__)
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client."""
        try:
            self.client = AsyncOpenAI(api_key=self.api_key)
            self.logger.info("Initialized OpenAI client")
        except ImportError:
            raise ImportError("OpenAI package not installed. Run: pip install openai")
        except Exception as e:
            self.logger.error(f"Failed to initialize OpenAI client: {e}")
            raise

    async def analyze_news_sentiment(self, articles: List[Dict[str, Any]], ticker: str) -> NewsSentimentAnalysis:
        """
        Analyze sentiment of news articles.
        
        Args:
            articles: List of news articles
            ticker: Stock ticker symbol
            
        Returns:
            Dictionary containing sentiment analysis
        """
        try:

            articles_text = "\n\n".join([
                f"Title: {article.get('title', '')}\nContent: {article.get('description', '')}"
                for article in articles[:10]  
            ])
            
            # Define structured output schema for sentiment analysis
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": "sentiment_analysis",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "shortTermSentiment": {
                                "type": "object",
                                "properties": {
                                    "category": {
                                        "type": "string",
                                        "enum": ["positive", "neutral", "negative"],
                                        "description": "Overall sentiment category"
                                    },
                                    "score": {
                                        "type": "number",
                                        "minimum": -1,
                                        "maximum": 1,
                                        "description": "Numerical sentiment score from -1 (extremely negative) to 1 (extremely positive)"
                                    },
                                    "rationale": {
                                        "type": "string",
                                        "description": "Detailed explanation of the sentiment analysis and key factors"
                                    }
                                },
                                "required": ["category", "score", "rationale"],
                                "additionalProperties": False
                            }
                        },
                        "required": ["shortTermSentiment"],
                        "additionalProperties": False
                    }
                }
            }
            
            # Create messages for the AI call
            messages = [
                {
                    "role": "system", 
                    "content": "You are a highly intelligent and accurate sentiment analyzer specializing in financial markets. Analyze the sentiment of news articles, evaluating immediate market reaction, recent news impact, and technical volatility. Focus on short-term sentiment that would affect trading decisions."
                },
                {
                    "role": "user", 
                    "content": f"Analyze the sentiment of the following financial news articles for ticker {ticker}:\n\n{articles_text}"
                }
            ]
            
            response = await self._call_ai(messages, response_format)
            
            if not response:
                return self._create_empty_sentiment_response(ticker, articles)
    
            # Convert articles to NewsArticle models
            news_articles = [
                NewsArticle(
                    title=article.get('title'),
                    description=article.get('description'),
                    url=article.get('url'),
                    publishedAt=article.get('publishedAt'),
                    source=article.get('source')
                )
                for article in articles
            ]
            
            # Extract the shortTermSentiment from the response
            short_term_sentiment_data = response.get('shortTermSentiment', response)
            
            # Validate that we have the required fields
            if not all(key in short_term_sentiment_data for key in ['category', 'score', 'rationale']):
                self.logger.warning(f"Invalid sentiment response structure: {short_term_sentiment_data}")
                return self._create_empty_sentiment_response(ticker, articles)
            
            return NewsSentimentAnalysis(
                ticker=ticker,
                total_articles=len(articles),
                articles=news_articles,
                sentiment_response=SentimentResponse(
                    shortTermSentiment=ShortTermSentiment(**short_term_sentiment_data)
                ),
                analyzed_at=datetime.now()
            )
            
        except Exception as e:
            self.logger.error(f"News sentiment analysis failed: {e}")
            return self._create_empty_sentiment_response(ticker, articles)

    async def generate_trading_recommendation(self, aggregated_data: Dict[str, Any], ticker: str) -> TradingRecommendation:
        """
        Generate trading recommendation based on aggregated data.
        
        Args:
            aggregated_data: Combined market and news data
            ticker: Stock ticker symbol
            
        Returns:
            Dictionary containing trading recommendation
        """
        try:
            self.logger.info(f"Generating trading recommendation for {ticker}")
            
            news_sentiment = aggregated_data.get('news_sentiment', {})
            candles_data = aggregated_data.get('candles', {})

            # Define structured output schema for options trading recommendation
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": "options_trading_recommendation",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {
                            "technical_recommendation": {
                                "type": "string",
                                "enum": ["Buy Call", "Buy Put", "Sell Call", "Sell Put", "Hold"],
                                "description": "Primary options trading recommendation"
                            },
                            "option_type": {
                                "type": "string",
                                "enum": ["Call", "Put", "Both"],
                                "description": "Type of options recommendation"
                            },
                            "strike_price": {
                                "type": "number",
                                "description": "Recommended strike price for the option"
                            },
                            "expiration_date": {
                                "type": "string",
                                "description": "Recommended expiration date (YYYY-MM-DD format)"
                            },
                            "option_price": {
                                "type": "number",
                                "description": "Expected option price at entry"
                            },
                            "delta": {
                                "type": "number",
                                "minimum": -1,
                                "maximum": 1,
                                "description": "Expected delta of the option"
                            },
                            "implied_volatility": {
                                "type": "number",
                                "minimum": 0,
                                "description": "Expected implied volatility"
                            },
                            "entry_price": {
                                "type": "number",
                                "description": "Current stock price for reference"
                            },
                            "stop_loss": {
                                "type": "number",
                                "description": "Stop loss price for the underlying stock"
                            },
                            "target_price": {
                                "type": "number",
                                "description": "Target price for the underlying stock"
                            },
                            "confidence_score": {
                                "type": "number",
                                "minimum": 0,
                                "maximum": 1,
                                "description": "Confidence level in the recommendation (0-1)"
                            },
                            "reasoning": {
                                "type": "string",
                                "description": "Brief explanation of the recommendation rationale"
                            },
                            "key_factors": {
                                "type": "array",
                                "items": {"type": "string"},
                                "minItems": 1,
                                "maxItems": 5,
                                "description": "Key factors influencing the recommendation"
                            },
                            "risk_assessment": {
                                "type": "string",
                                "enum": ["low", "medium", "high"],
                                "description": "Risk level assessment for the trade"
                            },
                            "time_horizon": {
                                "type": "string",
                                "enum": ["short-term", "medium-term", "long-term"],
                                "description": "Recommended time horizon for the trade"
                            }
                        },
                        "required": [
                            "technical_recommendation", "option_type", "strike_price", "expiration_date", 
                            "option_price", "delta", "implied_volatility", "entry_price", "stop_loss", "target_price", 
                            "confidence_score", "reasoning", "key_factors", "risk_assessment", "time_horizon"
                        ],
                        "additionalProperties": False
                    }
                }
            }
            
            # Create messages for the AI call
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert options trader with extensive experience in options strategies, Greeks analysis, and volatility trading. Analyze the provided data to generate precise options trading recommendations including calls and puts based on price action, technical indicators, market sentiment, and implied volatility. Consider factors like delta, theta decay, implied volatility levels, and time to expiration."
                },
                {
                    "role": "user",
                    "content": f"""Analyze the following data for ticker {ticker} and provide an OPTIONS trading recommendation:

Technical Data (candles): {json.dumps(candles_data)}

Sentiment Analysis: {json.dumps(news_sentiment)}

Options Analysis Steps:
1. Analyze current stock price and volatility patterns
2. Determine if bullish (calls) or bearish (puts) bias based on technicals and sentiment
3. Select appropriate strike price based on support/resistance levels and price targets
4. Choose expiration date considering time decay (theta) and market timing
5. Consider implied volatility levels for optimal entry timing
6. Factor in delta for position sizing and risk management
7. Assess risk/reward ratio for the options trade
8. Group candles by timeframe (1m, 15m, 1h) for entry timing
9. Use 1m and 15m action + indicators (RSI, MACD, trendiness) for optimal entry
10. Confirm trend with 1h data

Provide a comprehensive options trading recommendation including call/put selection, strike price, expiration, expected option pricing, and Greeks analysis."""
                }
            ]
            
            response = await self._call_ai(messages, response_format)

            if not response:
                return self._create_fallback_recommendation(ticker)
            
            return TradingRecommendation(
                technical_recommendation=response['technical_recommendation'],
                option_type=response['option_type'],
                strike_price=response['strike_price'],
                expiration_date=response['expiration_date'],
                option_price=response['option_price'],
                delta=response['delta'],
                implied_volatility=response['implied_volatility'],
                entry_price=response['entry_price'],
                stop_loss=response['stop_loss'],
                target_price=response['target_price'],
                confidence_score=response['confidence_score'],
                reasoning=response['reasoning'],
                key_factors=response['key_factors'],
                risk_assessment=response['risk_assessment'],
                time_horizon=response['time_horizon'],
                ticker=ticker,
                generated_at=datetime.now()
            )
            
        except Exception as e:
            self.logger.error(f"Trading recommendation failed: {e}")
            return self._create_fallback_recommendation(aggregated_data.get('ticker', 'UNKNOWN'))
        
    async def _call_ai(self, messages: List[Dict[str, str]], response_format: Dict[str, Any], model: str = "gpt-4o-mini") -> Dict[str, Any]:
        """Call OpenAI API with structured outputs and return parsed response."""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                response_format=response_format,
                max_tokens=2000,
                temperature=0.3
            )
            
            # Parse JSON response
            content = response.choices[0].message.content
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                self.logger.error(f"Failed to parse JSON response: {content}")
                return {"raw_response": content, "parsed": False}
                
        except Exception as e:
            self.logger.error(f"AI API call failed: {e}")
            raise

    def _create_empty_sentiment_response(self, ticker: str, articles: List[Dict[str, Any]]) -> NewsSentimentAnalysis:
        """Create empty sentiment response when analysis fails."""
        # Convert articles to NewsArticle models
        news_articles = [
            NewsArticle(
                title=article.get('title'),
                description=article.get('description'),
                url=article.get('url'),
                publishedAt=article.get('publishedAt'),
                source=article.get('source')
            )
            for article in articles
        ]
        
        return NewsSentimentAnalysis(
            ticker=ticker,
            total_articles=len(articles),
            articles=news_articles,
            sentiment_response=SentimentResponse(
                shortTermSentiment=ShortTermSentiment(
                    category="neutral",
                    score=0.0,
                    rationale="Analysis failed - no sentiment data available"
                )
            ),
            analyzed_at=datetime.now()
        )

    def _create_fallback_recommendation(self, ticker: str) -> TradingRecommendation:
        """Create fallback recommendation when analysis fails."""
        return TradingRecommendation(
            ticker=ticker,
            technical_recommendation='Hold',
            option_type='Both',
            strike_price=0.0,
            expiration_date='2024-12-31',
            option_price=0.0,
            delta=0.0,
            implied_volatility=0.0,
            entry_price=0.0,
            stop_loss=0.0,
            target_price=0.0,
            confidence_score=0.1,
            reasoning='AI analysis failed - holding position recommended due to uncertainty',
            key_factors=['Analysis error', 'Insufficient data'],
            risk_assessment='high',
            time_horizon='short-term',
            generated_at=datetime.now()
        )
