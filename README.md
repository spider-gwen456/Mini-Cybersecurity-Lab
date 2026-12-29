# CaseBoard | Mini Cybersecurity Lab

**A Practical Demonstration of Broken Access Control (IDOR), Vulnerability Assessment, Remediation, and Verification**

CaseBoard is an educational cybersecurity lab built around a fictional digital forensics investigation portal. It demonstrates how missing object-level authorization checks can allow an authenticated user to access another user's investigation records.

The lab provides a controlled environment to reproduce the vulnerability, understand its root cause, evaluate its impact, and study the appropriate remediation.

## 1. Project Objectives

- Understand authentication versus authorization.
- Demonstrate Broken Access Control through an IDOR-style scenario.
- Implement multiple user roles and protected resources.
- Reproduce unauthorized access in a controlled local environment.
- Identify the technical root cause.
- Demonstrate remediation and expected security verification results.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API |
| SQLAlchemy | Database ORM |
| SQLite | Local database |
| JWT | Authentication tokens |
| pwdlib | Password hashing |
| HTML, CSS, JavaScript | Frontend |
| Uvicorn | Development server |

## 3. Application Scenario

CaseBoard is a fictional investigation management system used by digital forensics analysts.

It contains three demonstration accounts:

| Account | Role | Assigned Cases |
|---|---|---|
| Ali | Analyst | Case #1 and #3 |
| Sara | Analyst | Case #2 |
| Supervisor | Supervisor | All cases |

Analysts should only access their assigned investigations. Supervisors can access all investigation records.

## 4. Authentication and Authorization

**Authentication** verifies the identity of a user.

**Authorization** determines which resources an authenticated user is allowed to access.

CaseBoard uses JWT-based authentication. After successful login, the backend issues a bearer token that is used to authenticate protected API requests.

The application uses role-based access rules and ownership checks to control access to investigation records.

## 5. Vulnerability: Broken Access Control (IDOR)

The intentionally vulnerable endpoint is:

`GET /vulnerable/cases/{case_id}`

The endpoint verifies that the requester is authenticated and retrieves the requested case. However, it does not verify whether the authenticated analyst owns that case.

As a result, an analyst can access another analyst's investigation record by requesting its case ID.

This demonstrates an Insecure Direct Object Reference (IDOR) scenario and Broken Access Control.

### Vulnerability Reproduction

The demonstration takes place entirely within the local CaseBoard application.

1. Log in using Ali's analyst account.
2. Open the Overview dashboard.
3. Locate the integrated Access Control Investigation panel.
4. Enter Sara's Case ID: `2`.
5. Run the access test.
6. Observe that the vulnerable endpoint returns Sara's case information.

**Observed result: HTTP 200 OK**

The server successfully returns the requested record even though Ali is not authorized to access it.

HTTP 200 indicates a successful HTTP response. In this scenario, however, the successful response represents a security failure because the requested resource belongs to another analyst.

### Technical Root Cause

The vulnerable endpoint retrieves a case using its identifier but omits ownership verification.

Authentication confirms who is making the request, but it does not automatically grant permission to access every record.

The missing authorization check allows an authenticated user to access an object outside their assigned permissions.

### Potential Real-World Impact

In an actual case-management or business application, this vulnerability could expose:

- Confidential investigation records.
- Internal reports and sensitive business information.
- Customer or employee data.
- Information belonging to other users or departments.

The severity of the impact depends on the sensitivity of the exposed data and the application's access-control requirements.

## 6. Secure Implementation and Remediation

The secure endpoint is:

`GET /cases/{case_id}`

It checks whether the requested record exists and verifies that an analyst is authorized to access it.

Supervisors are permitted to access all cases, while analysts are restricted to their assigned cases.

A simplified ownership validation example:

```python
if current_user.role != "Supervisor" and case.assigned_to != current_user.id:
    raise HTTPException(
        status_code=403,
        detail="You are not authorized to access this case"
    )
```

If an authenticated analyst requests another analyst's case, the server responds with:

**HTTP 403 Forbidden**

This means the user is authenticated but does not have permission to access the requested resource.

## 7. Remediation Workflow

The Supervisor dashboard provides a structured remediation assessment consisting of:

1. Incident triage.
2. Root cause analysis.
3. Remediation planning.
4. Security knowledge check.
5. Verification and incident closure.

The workflow includes a verification checklist covering legitimate access, unauthorized access, and Supervisor permissions.

**Important implementation note:** The remediation workflow demonstrates the proposed fix and expected verification outcomes within the educational simulation. The intentionally vulnerable backend endpoint remains unchanged so that the original vulnerability can continue to be demonstrated.

## 8. Verification Scenarios

The following table describes the expected behaviour of the secure access-control implementation.

| User | Requested Case | Expected Response |
|---|---:|---|
| Ali | Case #1 | 200 OK |
| Ali | Case #2 | 403 Forbidden |
| Sara | Case #2 | 200 OK |
| Sara | Case #1 | 403 Forbidden |
| Supervisor | Case #1 | 200 OK |
| Supervisor | Case #2 | 200 OK |

For comparison, the intentionally vulnerable endpoint allows Ali to retrieve Sara's Case #2 and returns HTTP 200 OK.

These expected secure responses are demonstrated through the lab's remediation and verification workflow. They should not be interpreted as a claim that the vulnerable endpoint has been patched.

## 9. Project Structure

```text
Mini-Cybersecurity-Lab/
│
├── backend/
│   ├── __init__.py
│   ├── auth.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── seed.py
│
├── frontend/
│   ├── index.html
│   └── index copy.html
│
├── .gitignore
├── requirements.txt
└── README.md
```

## 10. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- A modern web browser.

### Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Mini-Cybersecurity-Lab
```

### Create a virtual environment

```powershell
python -m venv .venv
```

### Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure the secret key

Create a file named `.env` inside the `backend` directory.

Add a securely generated secret key:

```env
SECRET_KEY=YOUR_SECRET_KEY
```

Do not commit the actual `.env` file.

### Initialize the demonstration database

Run this command from the project root:

```powershell
python -m backend.seed
```

The database is created inside the backend directory as `caseboard.db`.

### Start the backend

```powershell
python -m uvicorn backend.main:app --reload
```

The backend API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Start the frontend

Open a second terminal from the project root:

```powershell
python -m http.server 5500 --directory frontend
```

Open the application:

`http://127.0.0.1:5500`

Keep both servers running while using the application.

## 11. Demonstration Accounts

These credentials are provided exclusively for local educational testing.

| Username | Password | Role |
|---|---|---|
| ali | ali123 | Analyst |
| sara | sara123 | Analyst |
| supervisor | super123 | Supervisor |

## 12. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application status |
| GET | `/health` | Health check |
| POST | `/login` | User authentication |
| GET | `/me` | Current user profile |
| GET | `/cases` | Retrieve authorized cases |
| GET | `/cases/{case_id}` | Secure individual case access |
| GET | `/vulnerable/cases/{case_id}` | Intentionally vulnerable case access |

## 13. Security Limitations

This is a deliberately vulnerable educational application.

- The vulnerable endpoint is intentionally insecure.
- Demonstration credentials are not suitable for production.
- The application is intended for local testing only.
- The remediation workflow demonstrates the expected fix but does not patch the vulnerable endpoint.
- The application must not be exposed to the public internet in its vulnerable configuration.

## 14. Conclusion

CaseBoard demonstrates how authentication alone is insufficient to protect sensitive resources.

By comparing an intentionally vulnerable endpoint with an ownership-protected endpoint, the lab illustrates the importance of object-level authorization, role-based access control, and proper security verification.

The project provides a practical learning environment for understanding Broken Access Control and IDOR vulnerabilities through implementation and controlled testing.

---

**Project:** CaseBoard - Mini Cybersecurity Lab  
**Purpose:** Educational Cybersecurity Assessment  
**Developer:** Faria