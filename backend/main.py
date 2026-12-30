
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from backend.database import engine, Base, get_db
from backend import models

from backend.auth import (
    verify_password,
    create_access_token,
    get_current_user
)


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

Base.metadata.create_all(bind=engine)


# ==========================================
# APPLICATION INITIALIZATION
# ==========================================

app = FastAPI(
    title="CaseBoard",
    description="Digital Forensics Investigation Portal",
    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
        "https://caseboard-frontend.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to CaseBoard",
        "status": "operational"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "CaseBoard"
    }


# ==========================================
# USER LOGIN
# ==========================================

@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = db.query(models.User).filter(
        models.User.username == form_data.username
    ).first()

    if not user or not verify_password(
        form_data.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    access_token = create_access_token(
        user.id,
        user.username,
        user.role
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": user.username,
        "role": user.role
    }


# ==========================================
# CURRENT USER PROFILE
# ==========================================

@app.get("/me")
def get_profile(
    current_user: models.User = Depends(get_current_user)
):

    return {
        "username": current_user.username,
        "role": current_user.role
    }


# ==========================================
# GET ALL AUTHORIZED CASES
# ==========================================

@app.get("/cases")
def get_all_cases(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # Supervisors can view all cases
    if current_user.role == "Supervisor":

        cases = db.query(
            models.InvestigationCase
        ).all()

    # Analysts can view assigned cases only
    else:

        cases = db.query(
            models.InvestigationCase
        ).filter(
            models.InvestigationCase.assigned_to == current_user.id
        ).all()

    return [
        {
            "case_id": case.id,
            "title": case.title,
            "description": case.description,
            "severity": case.severity,
            "assigned_to": case.assigned_to
        }

        for case in cases
    ]


# ==========================================
# SECURE INDIVIDUAL CASE ACCESS
# ==========================================

@app.get("/cases/{case_id}")
def get_secure_case(
    case_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    case = db.query(
        models.InvestigationCase
    ).filter(
        models.InvestigationCase.id == case_id
    ).first()

    if not case:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    # Supervisors can access all cases
    if current_user.role == "Supervisor":
        pass

    # Analysts can access assigned cases only
    elif case.assigned_to != current_user.id:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access this case"
        )

    return {
        "case_id": case.id,
        "title": case.title,
        "description": case.description,
        "severity": case.severity,
        "assigned_to": case.assigned_to
    }


# ==========================================
# INTENTIONALLY VULNERABLE ENDPOINT
# LOCAL SECURITY TESTING ONLY
# ==========================================

@app.get("/vulnerable/cases/{case_id}")
def get_vulnerable_case(
    case_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    case = db.query(
        models.InvestigationCase
    ).filter(
        models.InvestigationCase.id == case_id
    ).first()

    if not case:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )

    # Ownership verification is intentionally omitted
    # This endpoint is only for local security testing

    return {
        "case_id": case.id,
        "title": case.title,
        "description": case.description,
        "severity": case.severity,
        "assigned_to": case.assigned_to,
        "accessed_by": current_user.username
    }

