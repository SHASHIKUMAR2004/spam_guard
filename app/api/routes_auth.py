from fastapi import APIRouter, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.services.auth_service import register_user, authenticate_user, user_exists
from app.core.config import settings

templates = Jinja2Templates(directory="app/templates")
router = APIRouter(tags=["auth"])

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    if request.session.get("user"):
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    user = authenticate_user(username, password)
    if not user:
        return templates.TemplateResponse("login.html", 
            {"request": request, "error": "Invalid username or password"}, status_code=401)
    
    request.session["user"] = user
    return RedirectResponse(url="/", status_code=302)

@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request):
    if request.session.get("user"):
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse("signup.html", {"request": request})

@router.post("/signup", response_class=HTMLResponse)
def signup(request: Request, username: str = Form(...), email: str = Form(...), password: str = Form(...), confirm_password: str = Form(...)):
    if len(username) < 3:
        return templates.TemplateResponse("signup.html", 
            {"request": request, "error": "Username must be at least 3 characters"}, status_code=400)
    
    if password != confirm_password:
        return templates.TemplateResponse("signup.html", 
            {"request": request, "error": "Passwords do not match"}, status_code=400)
    
    if user_exists(username, email):
        return templates.TemplateResponse("signup.html", 
            {"request": request, "error": "Username or email already exists"}, status_code=400)
    
    if register_user(username, email, password):
        user = authenticate_user(username, password)
        request.session["user"] = user
        return RedirectResponse(url="/", status_code=302)
    
    return templates.TemplateResponse("signup.html", 
        {"request": request, "error": "Registration failed"}, status_code=400)

@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=302)
