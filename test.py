import requests
URL = "http://localhost:8000"

print("=== Health Check ===")
print(requests.get(f"{URL}/health").json())

print("\n=== Send HOT Lead ===")
r = requests.post(f"{URL}/webhook", json={
    "name": "Maria", "email": "maria@test.com", "phone": "(305) 555-0192",
    "source": "google", "message": "Emergency! Pipe burst. Water everywhere. Need ASAP!"
})
print(r.json())

print("\n=== Send WARM Lead ===")
r = requests.post(f"{URL}/webhook", json={
    "name": "John", "email": "john@test.com",
    "source": "website", "message": "Looking for a quote on monthly service."
})
print(r.json())

print("\n=== Dashboard ===")
print(requests.get(f"{URL}/dashboard").json())
