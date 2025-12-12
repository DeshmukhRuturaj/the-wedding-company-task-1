"""
Example script demonstrating how to use the Organization Management API.
This script shows the complete workflow: create → login → get → update → delete
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
ORG_NAME = "ExampleCorp"
ADMIN_EMAIL = "admin@examplecorp.com"
ADMIN_PASSWORD = "securepassword123"


def print_response(title, response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")
    print(f"{'='*60}\n")


def main():
    print("Organization Management API - Example Usage")
    print("=" * 60)
    
    # 1. Create Organization
    print("\n1. Creating organization...")
    create_data = {
        "organization_name": ORG_NAME,
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }
    response = requests.post(f"{BASE_URL}/org/create", json=create_data)
    print_response("CREATE ORGANIZATION", response)
    
    if response.status_code != 201:
        print("Failed to create organization. Exiting.")
        return
    
    # 2. Admin Login
    print("2. Logging in as admin...")
    login_data = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }
    response = requests.post(f"{BASE_URL}/admin/login", json=login_data)
    print_response("ADMIN LOGIN", response)
    
    if response.status_code != 200:
        print("Failed to login. Exiting.")
        return
    
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Get Organization
    print("3. Getting organization details...")
    response = requests.get(
        f"{BASE_URL}/org/get",
        params={"organization_name": ORG_NAME}
    )
    print_response("GET ORGANIZATION", response)
    
    # 4. Update Organization
    print("4. Updating organization...")
    update_data = {
        "email": "newadmin@examplecorp.com"
    }
    response = requests.put(
        f"{BASE_URL}/org/update",
        params={"organization_name": ORG_NAME},
        headers=headers,
        json=update_data
    )
    print_response("UPDATE ORGANIZATION", response)
    
    # 5. Delete Organization (commented out to preserve data)
    # Uncomment to test deletion
    """
    print("5. Deleting organization...")
    response = requests.delete(
        f"{BASE_URL}/org/delete",
        params={"organization_name": ORG_NAME},
        headers=headers
    )
    print_response("DELETE ORGANIZATION", response)
    """
    
    print("\nExample workflow completed!")
    print(f"Note: Organization '{ORG_NAME}' was not deleted.")
    print("Uncomment the delete section in the script to test deletion.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API.")
        print("Make sure the FastAPI server is running on http://localhost:8000")
    except Exception as e:
        print(f"Error: {e}")

