from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import requests
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Retell AI Data Fetcher",
    description="Comprehensive API to fetch data from Retell AI including calls, agents, and analytics",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

RETELL_API_KEY = os.getenv("RETELL_API_KEY")
RETELL_BASE_URL = "https://api.retellai.com"

class CallFilter(BaseModel):
    agent_id: Optional[List[str]] = None
    call_status: Optional[List[str]] = None
    call_type: Optional[List[str]] = None
    direction: Optional[List[str]] = None
    user_sentiment: Optional[List[str]] = None
    call_successful: Optional[List[bool]] = None
    start_timestamp: Optional[Dict[str, int]] = None

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Retell AI Data Fetcher API",
        "version": "1.0.0",
        "endpoints": {
            "calls": "/calls - List all calls with filtering",
            "call_details": "/calls/{call_id} - Get specific call details",
            "agents": "/agents - List all agents",
            "agent_details": "/agents/{agent_id} - Get specific agent details",
            "phone_numbers": "/phone-numbers - List phone numbers",
            "llms": "/llms - List LLM configurations",
            "docs": "/docs - API documentation"
        },
        "deployed_at": datetime.now().isoformat()
    }

@app.get("/calls")
async def list_calls(
    agent_id: Optional[str] = Query(None, description="Filter by agent ID"),
    call_status: Optional[str] = Query(None, description="Filter by call status"),
    call_type: Optional[str] = Query(None, description="Filter by call type"),
    direction: Optional[str] = Query(None, description="Filter by direction"),
    user_sentiment: Optional[str] = Query(None, description="Filter by user sentiment"),
    call_successful: Optional[bool] = Query(None, description="Filter by call success"),
    start_timestamp_lower: Optional[int] = Query(None, description="Filter calls after timestamp"),
    start_timestamp_upper: Optional[int] = Query(None, description="Filter calls before timestamp"),
    sort_order: str = Query("descending", description="Sort order"),
    limit: int = Query(50, description="Number of results", le=1000),
    pagination_key: Optional[str] = Query(None, description="Pagination key")
):
    """List calls with comprehensive filtering options"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}",
        "Content-Type": "application/json"
    }

    filter_criteria = {}
    if agent_id: filter_criteria["agent_id"] = [agent_id]
    if call_status: filter_criteria["call_status"] = [call_status]
    if call_type: filter_criteria["call_type"] = [call_type]
    if direction: filter_criteria["direction"] = [direction]
    if user_sentiment: filter_criteria["user_sentiment"] = [user_sentiment]
    if call_successful is not None: filter_criteria["call_successful"] = [call_successful]
    
    if start_timestamp_lower or start_timestamp_upper:
        filter_criteria["start_timestamp"] = {}
        if start_timestamp_lower: filter_criteria["start_timestamp"]["lower_threshold"] = start_timestamp_lower
        if start_timestamp_upper: filter_criteria["start_timestamp"]["upper_threshold"] = start_timestamp_upper

    payload = {
        "filter_criteria": filter_criteria,
        "sort_order": sort_order,
        "limit": limit
    }
    if pagination_key: payload["pagination_key"] = pagination_key

    try:
        response = requests.post(f"{RETELL_BASE_URL}/v2/list-calls", headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/calls/{call_id}")
async def get_call(call_id: str):
    """Get detailed information for a specific call"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/get-call/{call_id}", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/agents")
async def list_agents():
    """List all voice agents"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/list-agents", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/agents/{agent_id}")
async def get_agent(agent_id: str):
    """Get detailed information for a specific agent"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/get-agent/{agent_id}", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/phone-numbers")
async def list_phone_numbers():
    """List all phone numbers"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/list-phone-numbers", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/phone-numbers/{phone_number_id}")
async def get_phone_number(phone_number_id: str):
    """Get details for a specific phone number"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/get-phone-number/{phone_number_id}", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/llms")
async def list_llms():
    """List all LLM configurations"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/list-retell-llms", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/llms/{llm_id}")
async def get_llm(llm_id: str):
    """Get details for a specific LLM configuration"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}"
    }

    try:
        response = requests.get(f"{RETELL_BASE_URL}/v2/get-retell-llm/{llm_id}", headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/analytics/summary")
async def get_analytics_summary(
    agent_id: Optional[str] = Query(None, description="Filter by agent ID"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """Get analytics summary with call statistics"""
    if not RETELL_API_KEY:
        raise HTTPException(status_code=500, detail="RETELL_API_KEY not set")

    # Get calls data for analytics
    headers = {
        "Authorization": f"Bearer {RETELL_API_KEY}",
        "Content-Type": "application/json"
    }

    filter_criteria = {}
    if agent_id:
        filter_criteria["agent_id"] = [agent_id]

    payload = {
        "filter_criteria": filter_criteria,
        "sort_order": "descending",
        "limit": 1000
    }

    try:
        response = requests.post(f"{RETELL_BASE_URL}/v2/list-calls", headers=headers, json=payload)
        response.raise_for_status()
        calls_data = response.json()
        
        # Process analytics
        total_calls = len(calls_data)
        successful_calls = sum(1 for call in calls_data if call.get('call_analysis', {}).get('call_successful', False))
        total_duration = sum(call.get('duration_ms', 0) for call in calls_data) / 1000  # Convert to seconds
        
        sentiment_counts = {}
        for call in calls_data:
            sentiment = call.get('call_analysis', {}).get('user_sentiment', 'Unknown')
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        return {
            "total_calls": total_calls,
            "successful_calls": successful_calls,
            "success_rate": (successful_calls / total_calls * 100) if total_calls > 0 else 0,
            "total_duration_seconds": total_duration,
            "average_duration_seconds": total_duration / total_calls if total_calls > 0 else 0,
            "sentiment_breakdown": sentiment_counts,
            "filter_applied": {
                "agent_id": agent_id,
                "start_date": start_date,
                "end_date": end_date
            }
        }
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=response.status_code if response else 500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "api_key_configured": bool(RETELL_API_KEY)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

