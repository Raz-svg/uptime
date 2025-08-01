import requests
import time

def check_website(url):
    try:
        start = time.time()
        response = requests.get(url, timeout=5)
        latency = (time.time() - start) * 1000
        return response.status_code == 200, latency
    except requests.exceptions.RequestException as e:
        # Handle all request exceptions (timeout, connection error, etc.)
        latency = (time.time() - start) * 1000 if 'start' in locals() else 5000
        print(f"⚠️ Error checking {url}: {str(e)[:100]}...")
        return False, latency
    except Exception as e:
        # Handle any other unexpected errors
        print(f"⚠️ Unexpected error checking {url}: {str(e)[:100]}...")
        return False, 5000