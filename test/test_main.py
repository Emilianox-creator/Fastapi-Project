from fastapi import status
from fastapi.testclient import TestClient

from src.p3.main import app

client = TestClient(app)

def test_return_health():
    responde = client.get("healthy")
    assert responde.status_code == status.HTTP_200_OK
    assert responde.json() == {'status': 'healthy'}
