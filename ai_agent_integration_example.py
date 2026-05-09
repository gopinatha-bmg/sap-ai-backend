"""
AI Agent Integration Example

This script demonstrates how an AI Agent can integrate with the Django SAP API.
Copy this code to your AI Agent repository and modify the DJANGO_BASE_URL accordingly.
"""

import requests
import json


class DjangoSAPClient:
    def __init__(self, django_base_url="http://localhost:8000"):
        """
        Initialize the client with your Django server URL

        Args:
            django_base_url: The base URL where your Django app is running
        """
        self.base_url = django_base_url.rstrip('/')

    def call_sap_api(self, endpoint, params=None, method="GET"):
        """
        Call SAP API through Django

        Args:
            endpoint: SAP endpoint to call
            params: Parameters to pass to the SAP API
            method: HTTP method (GET or POST)

        Returns:
            dict: Response from Django API
        """
        url = f"{self.base_url}/sap/api/"

        payload = {
            "endpoint": endpoint,
            "params": params or {}
        }

        try:
            if method.upper() == "GET":
                # For GET requests, pass endpoint and params as query parameters
                response = requests.get(url, params={
                    "endpoint": endpoint,
                    **(params or {})
                })
            else:
                # For POST requests, send as JSON body
                response = requests.post(url, json=payload)

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "message": f"Request failed: {str(e)}"
            }

    def test_connection(self):
        """
        Test the connection to Django API
        """
        try:
            response = requests.get(f"{self.base_url}/sap/test-sap/")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "message": f"Connection test failed: {str(e)}"
            }


# Example usage in your AI Agent code:

def example_ai_agent_integration():
    # Initialize the client
    sap_client = DjangoSAPClient(django_base_url="http://localhost:8000")

    # Test connection
    print("Testing connection...")
    test_result = sap_client.test_connection()
    print(f"Connection test: {test_result}")

    if test_result.get("status") == "success":
        # Example: Get badge number
        badge_result = sap_client.call_sap_api(
            "/sap/opu/odata4/iwngw/notification/default/iwngw/notification_srv/0001/GetBadgeNumber()"
        )
        print(f"Badge number result: {badge_result}")

        # Example: Call another SAP endpoint (replace with actual endpoint)
        # other_result = sap_client.call_sap_api(
        #     "/sap/opu/odata4/some/other/endpoint",
        #     params={"param1": "value1"},
        #     method="POST"
        # )
        # print(f"Other API result: {other_result}")


if __name__ == "__main__":
    example_ai_agent_integration()