
import socket
import requests

original_getaddrinfo = socket.getaddrinfo

def ipv4_only(host, port, family=0, *args, **kwargs):
    results = original_getaddrinfo(
        host, port, family, *args, **kwargs
    )
    return [r for r in results if r[0] == socket.AF_INET]

socket.getaddrinfo = ipv4_only

try:
    response = requests.get(
        "https://generativelanguage.googleapis.com",
        timeout=10
    )
    print("Python connection successful!")
    print("HTTP status:", response.status_code)

except Exception as e:
    print("Connection failed:", repr(e))
