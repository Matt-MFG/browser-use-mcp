#!/bin/bash
# Quick REST API tests for the MCP server

SERVER_URL="https://browser-use-mcp-265019494686.us-central1.run.app"

echo "1. Testing health endpoint..."
curl -s "$SERVER_URL/health" | jq .

echo -e "\n2. Testing MCP server info..."
curl -s "$SERVER_URL/mcp/server-info" | jq .

echo -e "\n3. Testing screenshot tool..."
curl -s -X POST "$SERVER_URL/mcp/tools/screenshot" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "full_page": false}' | jq '.screenshot' | cut -c1-100

echo -e "\n4. Testing navigate tool..."
curl -s -X POST "$SERVER_URL/mcp/tools/navigate" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}' | jq .

echo -e "\n5. Testing read tool..."
curl -s -X POST "$SERVER_URL/mcp/tools/read" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "selector": "h1"}' | jq .