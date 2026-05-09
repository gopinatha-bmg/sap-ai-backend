"""
Test script for the Rule Agent API integration
"""

import requests
import json

# Test the API
def test_rule_agent_api():
    url = "http://localhost:8001/sap/rule-agent/"
    payload = {
        "user_input": "Create a fraud rule for suspicious transactions over $1000"
    }

    try:
        print(f"Calling: {url}")
        response = requests.post(url, json=payload, timeout=30)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_rule_agent_api()