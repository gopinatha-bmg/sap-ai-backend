"""
Simple SAP Connection & Data Fetch Verification Script
Checks if the application can connect to SAP and retrieve data
"""

import requests
import json
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

BASE_URL = "http://localhost:8000"

# Get SAP credentials from environment
SAP_BASE_URL = os.getenv('SAP_BASE_URL')
SAP_USERNAME = os.getenv('SAP_USERNAME', '').strip('"').strip("'")
SAP_PASSWORD = os.getenv('SAP_PASSWORD', '').strip('"').strip("'")
SAP_VERIFY_SSL = os.getenv('SAP_VERIFY_SSL', 'False') == 'True'

# Create auth tuple for requests
AUTH = (SAP_USERNAME, SAP_PASSWORD) if SAP_USERNAME and SAP_PASSWORD else None

print("\n" + "=" * 70)
print("  SAP CREDENTIALS LOADED")
print("=" * 70)
print(f"SAP Base URL: {SAP_BASE_URL}")
print(f"SAP Username: {SAP_USERNAME}")
print(f"SAP Password: {'***' + SAP_PASSWORD[-3:] if SAP_PASSWORD else 'NOT SET'}")
print(f"SSL Verify: {SAP_VERIFY_SSL}")
print(f"Auth Header: {'SET' if AUTH else 'NOT SET'}")
print("\n")

def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def check_sap_connection():
    """Test basic SAP connection"""
    print_section("1. Testing SAP Connection")
    
    try:
        url = f"{BASE_URL}/sap/test-sap/"
        print(f"Endpoint: {url}")
        print(f"Auth: {SAP_USERNAME}:{SAP_PASSWORD}")
        print(f"Time: {datetime.now().isoformat()}\n")
        
        # Make request with auth
        response = requests.get(
            url, 
            timeout=10,
            auth=AUTH,
            verify=SAP_VERIFY_SSL
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Connection Status: {data.get('status')}")
            print(f"✓ Message: {data.get('message')}")
            
            if data.get('data'):
                print(f"✓ Data Retrieved: {json.dumps(data.get('data'), indent=2)[:200]}...")
            
            return True
        else:
            print(f"✗ Connection Failed")
            print(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def fetch_realtime_data():
    """Fetch current SAP data"""
    print_section("2. Fetching Real-Time SAP Data")
    
    try:
        url = f"{BASE_URL}/sap/realtime/data/"
        print(f"Endpoint: {url}")
        print(f"Auth: {SAP_USERNAME}:{SAP_PASSWORD}\n")
        
        # Make request with auth
        response = requests.get(
            url, 
            timeout=10,
            auth=AUTH,
            verify=SAP_VERIFY_SSL
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Status: {data.get('status')}")
            print(f"✓ Connection Status: {data.get('connection_status')}")
            
            if data.get('data'):
                sap_data = data['data']
                print(f"✓ Data Retrieved:")
                print(f"  - Timestamp: {sap_data.get('timestamp')}")
                print(f"  - SAP Status: {sap_data.get('status')}")
                
                if sap_data.get('badge'):
                    print(f"  - Badge Data: {str(sap_data.get('badge'))[:100]}...")
                
                if sap_data.get('notifications'):
                    print(f"  - Notifications: {str(sap_data.get('notifications'))[:100]}...")
            
            return True
        else:
            print(f"✗ Failed to fetch data")
            print(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def generic_sap_query():
    """Make a custom SAP query"""
    print_section("3. Generic SAP Query")
    
    try:
        url = f"{BASE_URL}/sap/api/"
        
        # Example: Query notifications endpoint
        payload = {
            "endpoint": "/sap/opu/odata4/iwngw/notification/default/iwngw/notification_srv/0001/GetBadgeNumber()",
            "params": {}
        }
        
        print(f"Endpoint: {url}")
        print(f"Query: {payload.get('endpoint')}")
        print(f"Auth: {SAP_USERNAME}:{SAP_PASSWORD}\n")
        
        # Make request with auth
        response = requests.post(
            url, 
            json=payload, 
            timeout=10,
            auth=AUTH,
            verify=SAP_VERIFY_SSL
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Query Status: {data.get('status')}")
            
            if data.get('sap_response'):
                print(f"✓ SAP Response:")
                print(json.dumps(data.get('sap_response'), indent=2)[:300])
            
            return True
        else:
            print(f"✗ Query Failed")
            print(f"Response: {response.json()}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def main():
    print("\n")
    print(" " * 15 + "SAP CONNECTION & DATA FETCH VERIFICATION")
    print(" " * 20 + "Simple Health Check")
    
    results = {
        "SAP Connection": False,
        "Real-Time Data": False,
        "Generic Query": False
    }
    
    # Test 1: SAP Connection
    results["SAP Connection"] = check_sap_connection()
    
    # Test 2: Fetch Real-Time Data
    results["Real-Time Data"] = fetch_realtime_data()
    
    # Test 3: Generic SAP Query
    results["Generic Query"] = generic_sap_query()
    
    # Summary
    print_section("SUMMARY")
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}  {test_name}")
        if not passed:
            all_passed = False
    
    print_section("RESULT")
    if all_passed:
        print("✓ All tests passed! Application is connected to SAP.")
    else:
        print("✗ Some tests failed. Check:")
        print("  1. Django server is running (python manage.py runserver 8001)")
        print("  2. .env file is configured with SAP credentials")
        print("  3. SAP server is accessible and credentials are valid")
        print("  4. Network/Firewall allows connection to SAP server")
    
    print("\n")
    return all_passed


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
