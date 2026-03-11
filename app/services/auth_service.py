import hashlib
import csv
from datetime import datetime
from pathlib import Path

USERS_CSV = "users_db.csv"

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, password_hash: str) -> bool:
    return hash_password(password) == password_hash

def init_users_csv():
    if not Path(USERS_CSV).exists():
        with open(USERS_CSV, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'username', 'email', 'password_hash', 'created_at'])

def user_exists(username: str, email: str) -> bool:
    init_users_csv()
    with open(USERS_CSV, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('username') == username or row.get('email') == email:
                return True
    return False

def register_user(username: str, email: str, password: str) -> bool:
    if user_exists(username, email):
        return False
    
    init_users_csv()
    with open(USERS_CSV, 'a', newline='') as f:
        writer = csv.writer(f)
        user_id = len(open(USERS_CSV).readlines())
        writer.writerow([user_id, username, email, hash_password(password), datetime.utcnow()])
    return True

def authenticate_user(username: str, password: str) -> dict:
    init_users_csv()
    with open(USERS_CSV, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('username') == username and verify_password(password, row.get('password_hash', '')):
                return {'id': row['id'], 'username': row['username'], 'email': row['email']}
    return None

def get_user_by_username(username: str) -> dict:
    init_users_csv()
    with open(USERS_CSV, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('username') == username:
                return {'id': row['id'], 'username': row['username'], 'email': row['email']}
    return None
