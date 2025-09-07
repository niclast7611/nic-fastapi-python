"""
Market Data Service

Fetches market data from Twelve Data API for multiple timeframes in parallel.
"""

import os
from typing import Dict, Any, List
import asyncio
import logging
from twelvedata import TDClient
from models.response_models import MarketDataResponse, CandlestickData


class MarketDataService:
    """Service for fetching market data from Twelve Data API."""
    
    def __init__(self):
        """Initialize the market data service."""
        self.api_key = os.getenv("TWELVE_DATA_API_KEY")
        if not self.api_key:
            raise ValueError("Twelve Data API key is required")
        
        self.client = TDClient(apikey=self.api_key)
        self.logger = logging.getLogger(__name__)

    async def get_market_data(self, ticker: str, limit: int = 100) -> MarketDataResponse:
        """
        Fetch market data for multiple timeframes in parallel.
        
        Args:
            ticker: Stock symbol
            limit: Number of records to fetch per timeframe
            
        Returns:
            Dictionary containing data for 1min, 15min, and 1hour timeframes
        """
        try:
            # Fetch all timeframes in parallel
            results = await asyncio.gather(
                self._fetch_data(ticker, "1min", limit),
                self._fetch_data(ticker, "15min", limit),
                self._fetch_data(ticker, "1h", limit),
                return_exceptions=True
            )
            
            return MarketDataResponse(
                candlestick_data_1min=results[0] if not isinstance(results[0], Exception) else [],
                candlestick_data_15min=results[1] if not isinstance(results[1], Exception) else [],
                candlestick_data_1hour=results[2] if not isinstance(results[2], Exception) else []
            )
            
        except Exception as e:
            self.logger.error(f"Error fetching market data for {ticker}: {e}")
            return MarketDataResponse(
                candlestick_data_1min=[],
                candlestick_data_15min=[],
                candlestick_data_1hour=[]
            )

    async def _fetch_data(self, ticker: str, timeframe: str, limit: int) -> List[CandlestickData]:
        """Fetch candlestick data for a specific timeframe."""
        try:
            self.logger.info(f"Fetching {timeframe} data for {ticker}")
            
            ts = self.client.time_series(
                symbol=ticker,
                interval=timeframe,
                outputsize=limit,
                timezone="America/New_York"
            )
            
            data = ts.as_json()
            if not data:
                return []
            
            # Convert raw data to CandlestickData models
            return [
                CandlestickData(
                    datetime=candle.get('datetime', ''),
                    open=float(candle.get('open', 0)),
                    high=float(candle.get('high', 0)),
                    low=float(candle.get('low', 0)),
                    close=float(candle.get('close', 0)),
                    volume=int(candle.get('volume', 0))
                )
                for candle in data
            ]
            
        except Exception as e:
            self.logger.error(f"Error fetching {timeframe} data for {ticker}: {e}")
            return []