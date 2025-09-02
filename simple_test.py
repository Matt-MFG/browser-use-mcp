#!/usr/bin/env python3
"""Simple HTTP test for MCP server - no MCP dependencies"""

import requests
import json

# Try different possible URLs
urls_to_try = [
    "https://browser-use-mcp-265019494686.us-central1.run.app",
    "http://localhost:8080",
    "http://localhost:8081",
    "http://127.0.0.1:8085"
]

for base_url in urls_to_try:
    print(f"\n{'='*50}")
    print(f"Testing {base_url}")
    print('='*50)
    
    try:
        # Test health
        resp = requests.get(f"{base_url}/health", timeout=5)
        print(f"Health endpoint: {resp.status_code}")
        if resp.status_code == 200:
            print(f"Response: {resp.text}")
            
            # Test screenshot
            print("\nTesting screenshot...")
            resp = requests.post(
                f"{base_url}/mcp/tools/screenshot",
                json={"url": "https://example.com", "full_page": False},
                headers={"Content-Type": "application/json"}
            )
            print(f"Screenshot: {resp.status_code}")
            if resp.status_code == 200:
                print("Screenshot captured successfully!")
            
    except requests.exceptions.RequestException as e:
        print(f"Failed: {e}")
        
print("\n\nTo test locally, you may need to:")
print("1. Run the MCP server locally: cd /Users/matthewmarshall/browser-use-mcp && python3 app.py")
print("2. Or set up Cloud Run proxy if using internal ingress")
print("3. Or check if the Cloud Run service is still deployed")