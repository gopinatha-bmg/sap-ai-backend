"""
Direct SAP Credential Verification
Test SAP authentication without Django middleware
"""

import requests
import json
from requests.auth import HTTPBasicAuth
import urllib3

# Disable SSL warnings for testing
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# SAP credentials from .env
SAP_BASE_URL = "http://183.82.106.151:8077/"
SAP_USERNAME = "s4hana1"
SAP_PASSWORD = "welcome@34"

print("=" * 70)
print("DIRECT SAP CREDENTIAL VERIFICATION")
print("=" * 70)

print(f"\nConfiguration:")
print(f"  SAP URL: {SAP_BASE_URL}")
print(f"  Username: {SAP_USERNAME}")
print(f"  Password: {'*' * len(SAP_PASSWORD)}")

# Test endpoint
endpoint = "sap/opu/odata/sap/Z_SIMLR_INVC_CHCK_CDS"
url = f"{SAP_BASE_URL}{endpoint}"

print(f"\nTesting URL:")
print(f"  {url}")

print("\n" + "=" * 70)
print("ATTEMPT 1: Basic Authentication")
print("=" * 70)

try:
    response = requests.get(
        url,
        auth=HTTPBasicAuth(SAP_USERNAME, SAP_PASSWORD),
        verify=False,
        timeout=10
    )
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        print(f"✓ Authentication Successful!")
        print(f"Response: {response.json()}")
    elif response.status_code == 401:
        print(f"✗ 401 Unauthorized")
        print(f"Response: {response.text[:200]}")
    elif response.status_code == 403:
        print(f"✗ 403 Forbidden - User not authorized for this resource")
        print(f"Response: {response.text[:200]}")
    else:
        print(f"Response: {response.text[:300]}")

except Exception as e:
    print(f"✗ Error: {str(e)}")

# Try with tuple auth (alternative)
print("\n" + "=" * 70)
print("ATTEMPT 2: Tuple Authentication")
print("=" * 70)

try:
    response = requests.get(
        url,
        auth=(SAP_USERNAME, SAP_PASSWORD),
        verify=False,
        timeout=10
    )
    
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        print(f"✓ Authentication Successful!")
    elif response.status_code == 401:
        print(f"✗ 401 Unauthorized - Check credentials")
    else:
        print(f"Status: {response.status_code}")

except Exception as e:
    print(f"✗ Error: {str(e)}")

# Try without authentication (public endpoint?)
print("\n" + "=" * 70)
print("ATTEMPT 3: No Authentication")
print("=" * 70)

try:
    response = requests.get(
        url,
        verify=False,
        timeout=10
    )
    
    print(f"\nStatus Code: {response.status_code}")
    if response.status_code == 401:
        print(f"✗ Authentication Required - Must provide credentials")
    elif response.status_code == 200:
        print(f"✓ Public endpoint accessible")
    else:
        print(f"Status: {response.status_code}")

except Exception as e:
    print(f"✗ Error: {str(e)}")

print("\n" + "=" * 70)
print("DIAGNOSIS")
print("=" * 70)

print("""
Possible causes of 401 error:
1. ✗ Username is incorrect - Check SAP User ID
2. ✗ Password is incorrect - Check SAP Password
3. ✗ Password has expired - Reset in SAP
4. ✗ User account is locked - Contact SAP Admin
5. ✗ User lacks permissions - Needs OData access rights

Next steps:
- Verify credentials directly in SAP system
- Check with SAP Administrator
- Reset password if expired
- Enable OData authentication for the user
""")
