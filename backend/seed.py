
from backend.database import engine, SessionLocal, Base
from backend.models import User, InvestigationCase
from pwdlib import PasswordHash

# Create database tables if they do not exist
Base.metadata.create_all(bind=engine)

# Password hashing utility
password_hash = PasswordHash.recommended()

# Create a database session
db = SessionLocal()

try:
    # Create demo users if they do not already exist
    demo_users = [
        ("ali", "ali123", "Analyst"),
        ("sara", "sara123", "Analyst"),
        ("supervisor", "super123", "Supervisor")
    ]

    for username, password, role in demo_users:
        existing_user = db.query(User).filter_by(
            username=username
        ).first()

        if not existing_user:
            new_user = User(
                username=username,
                password_hash=password_hash.hash(password),
                role=role
            )
            db.add(new_user)

    db.commit()

    # Retrieve users from the database
    ali = db.query(User).filter_by(username="ali").first()
    sara = db.query(User).filter_by(username="sara").first()

    # Create fictional investigation cases
    demo_cases = [
        {
            "title": "Suspicious Login Activity",
            "description": "Unusual login activity detected in a demo account.",
            "severity": "Medium",
            "assigned_to": ali.id
        },
        {
            "title": "Unauthorized Data Exposure",
            "description": "A fictional report of exposed internal information.",
            "severity": "High",
            "assigned_to": sara.id
        },
        {
            "title": "Phishing Incident",
            "description": "A simulated phishing email reported by an employee.",
            "severity": "Low",
            "assigned_to": ali.id
        }
    ]

    for case_data in demo_cases:
        existing_case = db.query(InvestigationCase).filter_by(
            title=case_data["title"]
        ).first()

        if not existing_case:
            new_case = InvestigationCase(**case_data)
            db.add(new_case)

    db.commit()

    print("CaseBoard database seeded successfully!")
    print("Demo users and investigation cases are ready.")

finally:
    db.close()
