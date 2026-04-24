import requests
import json

base_url = "http://localhost:8080/api"

# 1. Signup Admin
print("Signing up admin...")
res = requests.post(f"{base_url}/auth/signup", json={
    "name": "Admin Tester",
    "email": "admin2@test.com",
    "password": "password",
    "role": "admin"
})
print("Signup Response:", res.status_code, res.text)

# 2. Login
print("Logging in...")
res = requests.post(f"{base_url}/auth/login", json={
    "email": "admin2@test.com",
    "password": "password"
})
print("Login Response:", res.status_code, res.text)

if res.status_code == 200:
    token = res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Create Course
    print("Creating course...")
    res = requests.post(f"{base_url}/admin/courses", json={
        "title": "Test Course",
        "description": "Test Desc",
        "duration": "1 Week"
    }, headers=headers)
    print("Create Course Response:", res.status_code, res.text)
