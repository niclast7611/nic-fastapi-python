from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from services.orchestrator import TradingOrchestrator
from models.response_models import AnalysisResponse, ErrorResponse

# Create router for trading endpoints
router = APIRouter(prefix="/api/v1", tags=["trading"])

@router.get("/analyze/{ticker}", response_model=AnalysisResponse)
async def analyze_ticker(
    ticker: str):
    """
    Analyze a stock ticker and provide AI-powered trading recommendations.
    
    Args:
        ticker: Stock symbol to analyze (e.g., AAPL, TSLA)
    
    Returns:
        Trading analysis with buy/sell/hold recommendation
    """
    try:
        # Validate ticker format
        if not ticker or len(ticker) < 1:
            raise HTTPException(status_code=400, detail="Invalid ticker symbol")
        
        # Convert ticker to uppercase
        ticker = ticker.upper()
        
        # Orchestrate the analysis process
        orchestrator = TradingOrchestrator()

        analysis_result = await orchestrator.analyze_ticker(
            ticker=ticker,
        )
        
        return AnalysisResponse(analysis_result=analysis_result)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
