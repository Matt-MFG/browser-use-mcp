#!/usr/bin/env python3
"""Example of using the MCP server for complex multi-step automation"""

import asyncio
import aiohttp
import json

MCP_SERVER = "http://localhost:8082"

async def search_and_summarize():
    """Perform a multi-step search and summarize task"""
    
    async with aiohttp.ClientSession() as session:
        # Step 1: Navigate to Google
        print("Step 1: Navigating to Google...")
        async with session.post(
            f"{MCP_SERVER}/mcp/tools/navigate",
            json={"url": "https://google.com"}
        ) as resp:
            result = await resp.json()
            print(f"Navigation result: {result['result']}")
        
        # Step 2: Fill the search box
        print("\nStep 2: Searching for 'browser-use'...")
        async with session.post(
            f"{MCP_SERVER}/mcp/tools/fill",
            json={
                "url": "https://google.com",
                "selector": "textarea[name='q'], input[name='q']",
                "text": "browser-use",
                "return_screenshot": False
            }
        ) as resp:
            result = await resp.json()
            print(f"Fill result: {result}")
        
        # Step 3: Click search button or press Enter
        print("\nStep 3: Clicking search button...")
        async with session.post(
            f"{MCP_SERVER}/mcp/tools/click",
            json={
                "url": "https://google.com",
                "selector": "input[type='submit'][name='btnK'], button[type='submit']",
                "return_screenshot": False
            }
        ) as resp:
            result = await resp.json()
            print(f"Click result: {result}")
        
        # Step 4: Take a screenshot of results
        print("\nStep 4: Taking screenshot of search results...")
        async with session.post(
            f"{MCP_SERVER}/mcp/tools/screenshot",
            json={
                "url": "https://google.com/search?q=browser-use",
                "full_page": False
            }
        ) as resp:
            result = await resp.json()
            print("Screenshot captured!")
        
        # Step 5: Read the first result
        print("\nStep 5: Reading search results...")
        async with session.post(
            f"{MCP_SERVER}/mcp/tools/read",
            json={
                "url": "https://google.com/search?q=browser-use",
                "selector": "#search"
            }
        ) as resp:
            result = await resp.json()
            text = result.get('result', {}).get('text', '')
            print(f"Search results preview: {text[:200]}...")

if __name__ == "__main__":
    print("Complex MCP Automation Example")
    print("==============================")
    print("This example shows how to use multiple MCP tools in sequence")
    print("to perform a complex task like searching and summarizing.\n")
    
    asyncio.run(search_and_summarize())