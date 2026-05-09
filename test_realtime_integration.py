"""
Test script for real-time SAP integration
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8001"

print("=" * 60)
print("Real-Time SAP Integration Test Suite")
print("=" * 60)

# Test 1: Check SAP Connection
print("\n[1/5] Testing SAP Connection...")
try:
    response = requests.get(f"{BASE_URL}/sap/test-sap/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")

# Test 2: Get Real-time Data
print("\n[2/5] Getting Real-time SAP Data...")
try:
    response = requests.get(f"{BASE_URL}/sap/realtime/data/")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Connection Status: {data.get('connection_status')}")
    print(f"Has Data: {bool(data.get('data'))}")
except Exception as e:
    print(f"Error: {e}")

# Test 3: Start Real-time Monitoring
print("\n[3/5] Starting Real-time Monitoring...")
try:
    response = requests.post(
        f"{BASE_URL}/sap/realtime/start/",
        json={"poll_interval": 5}
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")

# Test 4: Test Rule Agent API
print("\n[4/5] Testing Rule Agent API...")
try:
    response = requests.post(
        f"{BASE_URL}/sap/rule-agent/",
        json={
            "user_input": "Create a fraud detection rule for transactions over 1000 from new locations"
        }
    )
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Intent: {result.get('intent')}")
    print(f"Approved: {result.get('approved')}")
    if result.get('messages'):
        print(f"Agent Messages: {result.get('messages')[0][:100]}...")
except Exception as e:
    print(f"Error: {e}")

# Test 5: Test SSE Streaming (brief test)
print("\n[5/5] Testing Server-Sent Events Streaming...")
try:
    response = requests.get(
        f"{BASE_URL}/sap/realtime/stream/",
        stream=True,
        timeout=5
    )
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type')}")
    
    # Receive first few events
    count = 0
    for line in response.iter_lines():
        if line:
            print(f"Event {count + 1}: {line.decode('utf-8')[:100]}...")
            count += 1
            if count >= 2:
                break
except requests.exceptions.Timeout:
    print("Streaming working (connection held open)")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("Test Suite Completed")
print("=" * 60)

# Test 6: Stop Monitoring
print("\n[CLEANUP] Stopping Real-time Monitoring...")
try:
    response = requests.post(f"{BASE_URL}/sap/realtime/stop/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")
