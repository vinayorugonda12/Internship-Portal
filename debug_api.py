import urllib.request
import json

def test():
    # Login
    req = urllib.request.Request("http://localhost:8080/api/auth/login", method="POST")
    req.add_header('Content-Type', 'application/json')
    data = json.dumps({"email": "admin3@test.com", "password": "password"}).encode('utf-8')
    try:
        with urllib.request.urlopen(req, data=data) as res:
            login_res = json.loads(res.read().decode('utf-8'))
            token = login_res['token']
            print("Token obtained")
    except Exception as e:
        print("Login failed:", e)
        return

    # Create Course
    req = urllib.request.Request("http://localhost:8080/api/admin/courses", method="POST")
    req.add_header('Content-Type', 'application/json')
    req.add_header('Authorization', f'Bearer {token}')
    data = json.dumps({"title": "Test Course 3", "description": "Desc", "duration": "1w"}).encode('utf-8')
    try:
        with urllib.request.urlopen(req, data=data) as res:
            course = json.loads(res.read().decode('utf-8'))
            course_id = course['id']
            print("Course created:", course_id)
    except urllib.error.HTTPError as e:
        print("Create failed:", e.code, e.read().decode('utf-8'))
        return

    # Get Course
    req = urllib.request.Request(f"http://localhost:8080/api/courses/{course_id}", method="GET")
    req.add_header('Authorization', f'Bearer {token}')
    try:
        with urllib.request.urlopen(req) as res:
            print("Get Course:", res.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print("Get failed:", e.code, e.read().decode('utf-8'))

test()
