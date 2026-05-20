from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from pydantic import BaseModel

# 1. Imports for database and models
import models
from database import engine, get_db
from models import UserDB

# 2. Automatically create the tables in MySQL
models.Base.metadata.create_all(bind=engine)  

app = FastAPI()

# Tell FastAPI where your HTML files are
templates = Jinja2Templates(directory="templates")

# Set up password hashing context
# Change this line near the top of app.py
pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")


# 3. Route to display the signup/login page
@app.get("/", response_class=HTMLResponse)
async def get_login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")


# 4. Route to handle the form submission and save data to MySQL
@app.post("/signup")
async def signup(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(...),
    experience: str = Form(...),
    email: str = Form(...),
    contact: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Check if the username already exists in MySQL
    existing_user = db.query(UserDB).filter(UserDB.username == username).first()
    if existing_user:
        return templates.TemplateResponse(request, "login.html", {"error": "Username already taken!"})

    # Check if the email already exists in MySQL
    existing_email = db.query(UserDB).filter(UserDB.email == email).first()
    if existing_email:
        return templates.TemplateResponse(request, "login.html", {"error": "Email already registered!"})

    # Securely hash the password
    hashed_pwd = pwd_context.hash(password)

    # Create a new database record using our model blueprint
    new_user = UserDB(
        first_name=first_name,
        last_name=last_name,
        experience=experience,
        email=email,
        contact=contact,
        username=username,
        hashed_password=hashed_pwd
    )

    # Save the record into your MySQL database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # After saving, reload the page to show clean success
    return templates.TemplateResponse(request, "success.html", {"user": new_user})

# For Login
@app.get("/signin", response_class=HTMLResponse)
async def get_signin_page(request: Request):
    # This will render your login/signin page file
    return templates.TemplateResponse(request, "signin.html")


# 1. Define a Pydantic layout schema for Postman's incoming JSON data
class UserCreateSchema(BaseModel):
    first_name: str
    last_name: str
    experience: str
    email: str
    contact: str
    username: str
    password: str

# 2. Create the API route for Postman
@app.post("/api/signup")
async def api_signup(user_data: UserCreateSchema, db: Session = Depends(get_db)):
    # 1. Check if the username already exists in MySQL
    existing_user = db.query(UserDB).filter(UserDB.username == user_data.username).first()
    if existing_user:
        return {"status": "error", "message": "Username already taken"}

    # 2. Check if the email already exists in MySQL
    existing_email = db.query(UserDB).filter(UserDB.email == user_data.email).first()
    if existing_email:
        return {"status": "error", "message": "Email already registered"}

    # 3. Securely hash the password
    hashed_pwd = pwd_context.hash(user_data.password)
    
    # === CRITICAL MISSING PIECE IS HERE ===
    # 4. Create the new_user object using the incoming data from Postman
    new_user = UserDB(
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        experience=user_data.experience,
        email=user_data.email,
        contact=user_data.contact,
        username=user_data.username,
        hashed_password=hashed_pwd
    )
    # ======================================

    # 5. Save the record into your MySQL database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 6. Return your custom pretty JSON block to Postman
    return {
        "message": "user register successfully",
        "data": {
            "id": new_user.id,
            "name": new_user.first_name,
            "lastname": new_user.last_name,
            "experience": new_user.experience,
            "email": new_user.email,
            "contact": new_user.contact,
            "username": new_user.username
        }
    }

# ==========================================
# 1. WEB BROWSER LOGIN ROUTE
# ==========================================
@app.post("/signin")
async def web_signin(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Search for the user in the database
    user = db.query(UserDB).filter(UserDB.username == username).first()
    
    # If user doesn't exist, or password hash doesn't match, reload with error
    if not user or not pwd_context.verify(password, user.hashed_password):
        return templates.TemplateResponse(request, "signin.html", {"error": "Invalid username or password!"})
    
    # If successful, send them to the pretty print success dashboard
    return templates.TemplateResponse(request, "success.html", {"user": user})


# ==========================================
# 2. POSTMAN API LOGIN ROUTE
# ==========================================
# Simple Pydantic schema for the login payload
class UserLoginSchema(BaseModel):
    username: str
    password: str

@app.post("/api/signin")
async def api_signin(login_data: UserLoginSchema, db: Session = Depends(get_db)):
    # Search for the user in the database
    user = db.query(UserDB).filter(UserDB.username == login_data.username).first()
    
    # Verify both username existence and password validity
    if not user or not pwd_context.verify(login_data.password, user.hashed_password):
        return {"status": "error", "message": "Invalid username or password"}
    
    # Return perfect clean data structure to Postman
    return {
        "message": "user logged in successfully",
        "data": {
            "id": user.id,
            "name": user.first_name,
            "lastname": user.last_name,
            "email": user.email,
            "username": user.username
        }
    }

# ==========================================
# 1. WEB BROWSER LOGIN ROUTE
# ==========================================
@app.post("/signin")
async def web_signin(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Search for the user in the database
    user = db.query(UserDB).filter(UserDB.username == username).first()
    
    # If user doesn't exist, or password hash doesn't match, reload with error
    if not user or not pwd_context.verify(password, user.hashed_password):
        return templates.TemplateResponse(request, "login.html", {"error": "Invalid username or password!"})
    
    # If successful, send them to the pretty print success dashboard
    return templates.TemplateResponse(request, "success.html", {"user": user})


# ==========================================
# 2. POSTMAN API LOGIN ROUTE
# ==========================================
# Simple Pydantic schema for the login payload
class UserLoginSchema(BaseModel):
    username: str
    password: str

@app.post("/api/signin")
async def api_signin(login_data: UserLoginSchema, db: Session = Depends(get_db)):
    # Search for the user in the database
    user = db.query(UserDB).filter(UserDB.username == login_data.username).first()
    
    # Verify both username existence and password validity
    if not user or not pwd_context.verify(login_data.password, user.hashed_password):
        return {"status": "error", "message": "Invalid username or password"}
    
    # Return perfect clean data structure to Postman
    return {
        "message": "user logged in successfully",
        "data": {
            "id": user.id,
            "name": user.first_name,
            "lastname": user.last_name,
            "email": user.email,
            "username": user.username
        }
    }