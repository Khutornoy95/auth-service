import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_register_login_and_me():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # register
        r = await ac.post("/auth/register", json={"email":"t@mail.com","password":"secret","name":"T"})
        assert r.status_code in (200, 201)
        # login
        r = await ac.post("/auth/login", json={"email":"t@mail.com","password":"secret"})
        assert r.status_code == 200
        tokens = r.json()
        assert "access_token" in tokens and "refresh_token" in tokens
        # me
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}
        r = await ac.get("/users/me", headers=headers)
        assert r.status_code == 200
