from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from app.routes import router
from models.response_models import RootResponse, HealthResponse

load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title='AI Day Trading API',
    version='1.0.0',
    description="AI-powered day trading analysis API",
    debug=True
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)

@app.get("/", response_model=RootResponse)
async def root():
    """Root endpoint with basic API information"""
    return RootResponse(
        message="AI Day Trading API",
        version="1.0.0",
        status="running",
        endpoints={
            "health": "/health",
            "analyze": "/analyze/{ticker}",
            "docs": "/docs"
        }
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="API is running successfully"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
