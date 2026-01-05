"""Test suite for the application"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.database import Base, get_db
from main import app
from app.models import User, GridData
from app.auth import AuthUtil


@pytest.fixture
async def test_db():
    """Create test database"""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async def override_get_db():
        async with async_session() as session:
            yield session
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield async_session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_health_check(test_db):
    """Test health check endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_root_endpoint(test_db):
    """Test root endpoint"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data


@pytest.mark.asyncio
async def test_password_hashing():
    """Test password hashing"""
    password = "test_password_123"
    hashed = AuthUtil.hash_password(password)
    assert hashed != password
    assert AuthUtil.verify_password(password, hashed)


@pytest.mark.asyncio
async def test_token_creation():
    """Test JWT token creation"""
    data = {"sub": "test_user"}
    token = AuthUtil.create_access_token(data)
    assert token is not None
    
    payload = AuthUtil.verify_token(token)
    assert payload is not None
    assert payload["sub"] == "test_user"
