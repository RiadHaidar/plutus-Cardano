import requests
import json

# API endpoint
API_URL = 'http://localhost:8000'

def test_health():
    """Test health check endpoint"""
    print("=" * 50)
    print("Testing Health Check...")
    print("=" * 50)
    
    response = requests.get(f'{API_URL}/health')
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_text_chat():
    """Test text-only chat"""
    print("=" * 50)
    print("Testing Text Chat...")
    print("=" * 50)
    
    payload = {
        "message": "How Should i learn plutus programming language?"
    }
    
    response = requests.post(
        f'{API_URL}/chat',
        headers={'Content-Type': 'application/json'},
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_image_chat():
    """Test image + text chat (vision model)"""
    print("=" * 50)
    print("Testing Image + Text Chat...")
    print("=" * 50)
    
    payload = {
        "message": "Describe this image in one sentence.",
        "image_url": "https://cdn.britannica.com/61/93061-050-99147DCE/Statue-of-Liberty-Island-New-York-Bay.jpg"
    }
    
    response = requests.post(
        f'{API_URL}/chat',
        headers={'Content-Type': 'application/json'},
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

def test_error_handling():
    """Test error handling with missing message"""
    print("=" * 50)
    print("Testing Error Handling...")
    print("=" * 50)
    
    payload = {}  # Missing 'message' field
    
    response = requests.post(
        f'{API_URL}/chat',
        headers={'Content-Type': 'application/json'},
        json=payload
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

if __name__ == '__main__':
    print("\n" + "=" * 50)
    print("PLUTUS AI SERVICE - API TESTS")
    print("=" * 50 + "\n")
    
    try:
        # Test health check
        test_health()
        
        # Test text chat
        test_text_chat()
        
        # Test image chat
        test_image_chat()
        
        # Test error handling
        test_error_handling()
        
        print("=" * 50)
        print("ALL TESTS COMPLETED!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to API server")
        print("Make sure the Flask server is running (python app.py)")
    except Exception as e:
        print(f"ERROR: {str(e)}")
