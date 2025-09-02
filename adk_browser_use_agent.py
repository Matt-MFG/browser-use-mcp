import asyncio
import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import MCPTool


async def create_browser_use_agent():
    # Configure MCP connection to Cloud Run service
    mcp_config = {
        "server_url": os.getenv("MCP_SERVER_URL", "http://localhost:8080"),
        "transport": "http",
        "auth": {
            "type": "oauth2",
            "token_url": "https://oauth2.googleapis.com/token",
            "scopes": ["https://www.googleapis.com/auth/cloud-platform"]
        }
    }
      
    # Create MCP tool wrapper
    browser_tool = MCPTool(
        name="browser_automation",
        config=mcp_config,
        tool_filter=["navigate", "click", "screenshot", "form_fill"]
    )
      
    # Initialize ADK agent with browser capabilities
    agent = Agent(
        name="browser-automation-agent",
        tools=[browser_tool],
        llm_config={
            "model": "gemini-1.5-pro",
            "temperature": 0.1
        }
    )
      
    return agent
