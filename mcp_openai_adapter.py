#!/usr/bin/env python3
"""Adapter to expose MCP tools as OpenAI-compatible function calling"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
import httpx
import json

app = FastAPI()

MCP_SERVER_URL = "https://browser-use-mcp-265019494686.us-central1.run.app"

# OpenAI-compatible function definitions
FUNCTIONS = [
    {
        "name": "screenshot",
        "description": "Take a screenshot of a webpage",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL to screenshot"},
                "full_page": {"type": "boolean", "description": "Capture full page", "default": False}
            },
            "required": ["url"]
        }
    },
    {
        "name": "navigate",
        "description": "Navigate to a URL",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL to navigate to"}
            },
            "required": ["url"]
        }
    },
    {
        "name": "click",
        "description": "Click an element on the page",
        "parameters": {
            "type": "object",
            "properties": {
                "selector": {"type": "string", "description": "CSS selector of element to click"}
            },
            "required": ["selector"]
        }
    },
    {
        "name": "fill",
        "description": "Fill a form field",
        "parameters": {
            "type": "object",
            "properties": {
                "selector": {"type": "string", "description": "CSS selector of input field"},
                "value": {"type": "string", "description": "Value to fill"}
            },
            "required": ["selector", "value"]
        }
    },
    {
        "name": "read",
        "description": "Read text from the page",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL to read from"},
                "selector": {"type": "string", "description": "CSS selector to read text from", "default": "body"}
            },
            "required": ["url"]
        }
    }
]

class FunctionCall(BaseModel):
    name: str
    arguments: Dict[str, Any]

@app.get("/functions")
async def get_functions():
    """Return available functions in OpenAI format"""
    return {"functions": FUNCTIONS}

@app.post("/functions/{function_name}/invoke")
async def invoke_function(function_name: str, call: FunctionCall):
    """Execute a function and return results"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{MCP_SERVER_URL}/mcp/tools/{function_name}",
                json=call.arguments,
                headers={"Content-Type": "application/json"},
                timeout=30.0
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8090)