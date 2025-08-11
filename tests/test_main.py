import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db, Base

# テスト用のSQLiteデータベース
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_health_check():
    """ヘルスチェックのテスト"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_root_endpoint():
    """ルートエンドポイントのテスト"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Accounting Job Agent API"
    assert data["version"] == "1.0.0"

def test_user_registration():
    """ユーザー登録のテスト"""
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword123",
        "full_name": "Test User",
        "role": "job_seeker"
    }
    
    response = client.post("/api/v1/users/register", json=user_data)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == user_data["email"]
    assert data["username"] == user_data["username"]
    assert data["full_name"] == user_data["full_name"]
    assert "id" in data

def test_user_login():
    """ユーザーログインのテスト"""
    # まずユーザーを登録
    user_data = {
        "email": "login@example.com",
        "username": "loginuser",
        "password": "loginpassword123",
        "full_name": "Login User",
        "role": "job_seeker"
    }
    client.post("/api/v1/users/register", json=user_data)
    
    # ログインテスト
    login_data = {
        "email": "login@example.com",
        "password": "loginpassword123"
    }
    
    response = client.post("/api/v1/users/login", json=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user" in data

def test_duplicate_email_registration():
    """重複メールアドレスでの登録テスト"""
    user_data = {
        "email": "duplicate@example.com",
        "username": "user1",
        "password": "password123",
        "full_name": "User One",
        "role": "job_seeker"
    }
    
    # 最初の登録
    response1 = client.post("/api/v1/users/register", json=user_data)
    assert response1.status_code == 200
    
    # 同じメールアドレスで再度登録
    user_data["username"] = "user2"
    response2 = client.post("/api/v1/users/register", json=user_data)
    assert response2.status_code == 400
    assert "Email already registered" in response2.json()["detail"]

def test_invalid_login():
    """無効なログイン情報のテスト"""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "wrongpassword"
    }
    
    response = client.post("/api/v1/users/login", json=login_data)
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]
