#!/usr/bin/env python3

import requests
import time
import sys

def simple_test():
    """Simple test to check server availability"""
    url = "http://localhost:5000/health"
    
    for attempt in range(5):
        try:
            print(f"Attempt {attempt + 1}: Testing {url}")
            response = requests.get(url, timeout=2)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            return True
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(2)
    
    return False

if __name__ == "__main__":
    simple_test()
