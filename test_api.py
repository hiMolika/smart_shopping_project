import requests
import json
import time

# Test script to verify the API is working

def test_api():
    base_url = "http://127.0.0.1:8000/api"
    
    print("Testing Smart Shopping API...")
    print("=" * 50)
    
    # Test 1: Health check
    print("1. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health/")
        if response.status_code == 200:
            print("✓ Health check passed")
            print(f"Response: {response.json()}")
        else:
            print("✗ Health check failed")
    except Exception as e:
        print(f"✗ Health check error: {e}")
    
    print("\n" + "-" * 30 + "\n")
    
    # Test 2: API info
    print("2. Testing API info...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✓ API info retrieved")
            print(f"API Name: {response.json().get('name')}")
        else:
            print("✗ API info failed")
    except Exception as e:
        print(f"✗ API info error: {e}")
    
    print("\n" + "-" * 30 + "\n")
    
    # Test 3: Product search via GET
    print("3. Testing product search (GET)...")
    try:
        query = "365 WholeFoods Peanut Butter"
        response = requests.get(f"{base_url}/search/", params={
            'query': query,
            'max_results': 5
        })
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Product search (GET) successful")
            print(f"Found {data.get('count', 0)} products")
            print(f"Response time: {data.get('response_time', 'N/A')}")
            print(f"Cached: {data.get('cached', False)}")
            
            # Show first product if available
            if data.get('results') and len(data['results']) > 0:
                first_product = data['results'][0]
                print(f"First product: {first_product.get('name', 'N/A')}")
                print(f"Price: {first_product.get('price', 'N/A')}")
                print(f"Brand: {first_product.get('brand', 'N/A')}")
        else:
            print("✗ Product search (GET) failed")
            print(f"Status code: {response.status_code}")
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"✗ Product search (GET) error: {e}")
    
    print("\n" + "-" * 30 + "\n")
    
    # Test 4: Product search via POST
    print("4. Testing product search (POST)...")
    try:
        query = "Organic Almond Butter"
        payload = {
            'query': query,
            'max_results': 3
        }
        
        response = requests.post(f"{base_url}/search/", 
                               json=payload,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Product search (POST) successful")
            print(f"Found {data.get('count', 0)} products")
            print(f"Response time: {data.get('response_time', 'N/A')}")
            print(f"Cached: {data.get('cached', False)}")
        else:
            print("✗ Product search (POST) failed")
            print(f"Status code: {response.status_code}")
            print(f"Response: {response.text}")
    except Exception as e:
        print(f"✗ Product search (POST) error: {e}")
    
    print("\n" + "-" * 30 + "\n")
    
    # Test 5: Error handling - empty query
    print("5. Testing error handling (empty query)...")
    try:
        response = requests.get(f"{base_url}/search/", params={'query': ''})
        if response.status_code == 400:
            print("✓ Error handling working correctly")
            print(f"Error message: {response.json().get('error')}")
        else:
            print("✗ Error handling not working as expected")
    except Exception as e:
        print(f"✗ Error handling test error: {e}")
    
    print("\n" + "=" * 50)
    print("API testing completed!")

if __name__ == "__main__":
    test_api()