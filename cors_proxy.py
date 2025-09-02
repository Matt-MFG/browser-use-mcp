#!/usr/bin/env python3
"""CORS proxy for the MCP server"""

from flask import Flask, request, jsonify, Response
import requests
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

MCP_SERVER = "http://localhost:8080"

@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
def proxy(path):
    """Proxy all requests to the MCP server with CORS headers"""
    if request.method == 'OPTIONS':
        # Handle preflight requests
        return '', 204
    
    # Build the URL
    url = f"{MCP_SERVER}/{path}"
    
    # Forward the request
    resp = requests.request(
        method=request.method,
        url=url,
        headers={key: value for (key, value) in request.headers if key != 'Host'},
        data=request.get_data(),
        cookies=request.cookies,
        allow_redirects=False
    )
    
    # Create response
    excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
    headers = [(name, value) for (name, value) in resp.raw.headers.items()
               if name.lower() not in excluded_headers]
    
    response = Response(resp.content, resp.status_code, headers)
    return response

if __name__ == '__main__':
    print("Starting CORS proxy on http://localhost:8085")
    print(f"Proxying requests to {MCP_SERVER}")
    app.run(host='0.0.0.0', port=8085, debug=False)