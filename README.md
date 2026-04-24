# Internship Portal System

A full-stack application for managing internship candidate courses, tracking progress, and generating certificates.

## Architecture & Tech Stack
- **Frontend**: React.js, Vite, TailwindCSS, React Router, Axios
- **Backend**: Java 17+, Spring Boot 3, Spring Security (JWT), Spring Data JPA, Apache PDFBox
- **Database**: MySQL

## Prerequisites
1. **Java 17+** installed.
2. **Node.js** (v18+) installed.
3. **MySQL Server** running locally on port `3306`.

## Database Setup
1. Open MySQL and create the database:
   ```sql
   CREATE DATABASE internship_portal;
   ```
   *(The Spring Boot application is configured to create the tables automatically using `ddl-auto=update`)*

2. By default, the application connects using:
   - **Username**: `root`
   - **Password**: `root`
   - **URL**: `jdbc:mysql://localhost:3306/internship_portal`
   
   If your MySQL credentials differ, update `backend/src/main/resources/application.properties`.

## How to Run the Backend
1. Open a terminal and navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Run the application using Maven Wrapper:
   - On Windows:
     ```bash
     .\mvnw spring-boot:run
     ```
   - On Mac/Linux:
     ```bash
     ./mvnw spring-boot:run
     ```
3. The backend will start on `http://localhost:8080`.

## How to Run the Frontend
1. Open a new terminal and navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
4. Open the displayed URL (usually `http://localhost:5173`) in your browser.

## Sample Test Data & Flow
1. **Signup as Admin**: 
   - Go to `http://localhost:5173/signup`
   - Enter details and select **Admin** from the "Register as" dropdown.
2. **Create Courses & Add Modules**:
   - Login with your Admin account.
   - You will be redirected to the Admin Dashboard.
   - Use the "Create New Course" form to create courses like "Java Spring Boot Masterclass" with duration "4 Weeks".
   - Once created, click the **"Manage Modules"** button next to the course in the list. This will take you to the Course Details page where you can add new modules/lessons.
3. **Signup as Candidate**:
   - Go to the signup page, enter details and select **Candidate**.
4. **Candidate Flow**:
   - Login with the Candidate account.
   - On the Candidate Dashboard, click "Enroll Now" for a course.
   - Click "Continue Learning" to view modules.
   - Click "Mark Complete" on modules. Progress updates automatically.
   - Once all modules are completed (100%), return to the dashboard and click the "Cert" button to generate and download a PDF certificate.

---

## API Documentation

### Authentication Endpoints
- `POST /api/auth/signup`
  - Body: `{ "name": "Test", "email": "test@test.com", "password": "password", "role": "candidate" }`
- `POST /api/auth/login`
  - Body: `{ "email": "test@test.com", "password": "password" }`

### Candidate Endpoints (Requires JWT)
- `GET /api/courses` - List all courses
- `GET /api/courses/{id}` - Get details for a course
- `GET /api/courses/{id}/modules` - List modules for a course
- `POST /api/enrollments/course/{id}` - Enroll in a course
- `GET /api/enrollments/my` - Get candidate's enrolled courses and progress
- `GET /api/progress/course/{id}` - Get candidate's progress for a specific course
- `POST /api/progress/module/{id}/complete` - Mark a specific module as complete
- `GET /api/certificates/my` - List candidate's generated certificates
- `POST /api/certificates/generate/{courseId}` - Generate certificate if progress is 100%
- `GET /api/certificates/download/{courseId}` - Download generated certificate PDF

### Admin Endpoints (Requires Admin JWT)
- `POST /api/admin/courses` - Create a course
- `PUT /api/admin/courses/{id}` - Update a course
- `DELETE /api/admin/courses/{id}` - Delete a course
- `POST /api/admin/courses/{courseId}/modules` - Add a module to a course
- `PUT /api/admin/modules/{id}` - Update a module
- `DELETE /api/admin/modules/{id}` - Delete a module
- `GET /api/admin/enrollments` - List all candidate enrollments across all courses

---

## Database Schema (ER Diagram Conceptual)

```mermaid
erDiagram
    USERS ||--o{ ENROLLMENTS : "has"
    USERS ||--o{ CERTIFICATES : "receives"
    COURSES ||--o{ MODULES : "contains"
    COURSES ||--o{ ENROLLMENTS : "has"
    COURSES ||--o{ CERTIFICATES : "issues"
    ENROLLMENTS ||--o{ COMPLETED_MODULES : "tracks"

    USERS {
        Long id PK
        String name
        String email
        String password
        Enum role "ADMIN, CANDIDATE"
    }

    COURSES {
        Long id PK
        String title
        Text description
        String duration
    }

    MODULES {
        Long id PK
        Long course_id FK
        String title
        Text content
    }

    ENROLLMENTS {
        Long id PK
        Long user_id FK
        Long course_id FK
        Integer progress
    }

    CERTIFICATES {
        Long id PK
        Long user_id FK
        Long course_id FK
        String certificate_url
        Datetime issue_date
    }
```
