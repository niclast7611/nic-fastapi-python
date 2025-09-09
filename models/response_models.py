"""
Response Models

Pydantic models for API response validation and serialization.
These models ensure type safety and consistent response formats.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime


class ShortTermSentiment(BaseModel):
    """Short-term sentiment analysis result."""
    category: Literal["positive", "neutral", "negative"] = Field(
        description="Overall sentiment category"
    )
    score: float = Field(
        ge=-1.0, le=1.0, 
        description="Numerical sentiment score from -1 (extremely negative) to 1 (extremely positive)"
    )
    rationale: str = Field(
        description="Detailed explanation of the sentiment analysis and key factors"
    )


class SentimentResponse(BaseModel):
    """Complete sentiment analysis response."""
    shortTermSentiment: ShortTermSentiment


class NewsArticle(BaseModel):
    """News article structure."""
    title: Optional[str] = None
    description: Optional[str] = None
    url: Optional[str] = None
    publishedAt: Optional[str] = None
    source: Optional[Dict[str, Any]] = None


class NewsSentimentAnalysis(BaseModel):
    """News sentiment analysis response."""
    ticker: str
    total_articles: int
    articles: List[NewsArticle]
    sentiment_response: SentimentResponse
    analyzed_at: datetime


class TradingRecommendation(BaseModel):
    """Trading recommendation from AI analysis."""
    technical_recommendation: Literal["Buy Call", "Buy Put", "Sell Call", "Sell Put", "Hold"] = Field(
        description="Primary options trading recommendation"
    )
    option_type: Literal["Call", "Put", "Both"] = Field(
        description="Type of options recommendation"
    )
    strike_price: float = Field(
        description="Recommended strike price for the option"
    )
    expiration_date: str = Field(
        description="Recommended expiration date (YYYY-MM-DD format)"
    )
    option_price: float = Field(
        description="Expected option price at entry"
    )
    delta: Optional[float] = Field(
        ge=-1.0, le=1.0,
        description="Expected delta of the option"
    )
    implied_volatility: Optional[float] = Field(
        ge=0.0,
        description="Expected implied volatility"
    )
    entry_price: float = Field(
        description="Current stock price for reference"
    )
    stop_loss: float = Field(
        description="Stop loss price for the underlying stock"
    )
    target_price: float = Field(
        description="Target price for the underlying stock"
    )
    confidence_score: float = Field(
        ge=0.0, le=1.0,
        description="Confidence level in the recommendation (0-1)"
    )
    reasoning: str = Field(
        description="Brief explanation of the recommendation rationale"
    )
    key_factors: List[str] = Field(
        min_items=1, max_items=5,
        description="Key factors influencing the recommendation"
    )
    risk_assessment: Literal["low", "medium", "high"] = Field(
        description="Risk level assessment for the trade"
    )
    time_horizon: Literal["short-term", "medium-term", "long-term"] = Field(
        description="Recommended time horizon for the trade"
    )
    ticker: str
    generated_at: datetime


class CandlestickData(BaseModel):
    """Individual candlestick data point."""
    datetime: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class MarketDataResponse(BaseModel):
    """Market data response with multiple timeframes."""
    candlestick_data_1min: List[CandlestickData]
    candlestick_data_15min: List[CandlestickData]
    candlestick_data_1hour: List[CandlestickData]


class AnalysisResult(BaseModel):
    """Complete trading analysis result."""
    ticker: str
    trading_recommendation: TradingRecommendation
    status: Literal["success", "error"]
    error: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Main API response wrapper."""
    analysis_result: AnalysisResult


class HealthResponse(BaseModel):
    """Health check response."""
    status: Literal["healthy"]
    message: str


class RootResponse(BaseModel):
    """Root endpoint response."""
    message: str
    version: str
    status: Literal["running"]
    endpoints: Dict[str, str]


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    status_code: int
