# src/test_base.py
from src.apis.base import BaseAPI

def test_connection():
    # We'll use a public API (JSONPlaceholder) that doesn't need an API key
    client = BaseAPI("https://jsonplaceholder.typicode.com")
    
    print("Testing BaseAPI connection...")
    
    # Try fetching a simple dummy post
    data = client._make_request("/posts/1")
    
    if data:
        print("Success! BaseAPI is working.")
        print(f"Data received: {data}")
    else:
        print("BaseAPI failed. Check your network or the code.")

if __name__ == "__main__":
    test_connection()