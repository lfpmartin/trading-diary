import asyncio
import traceback
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app, raise_server_exceptions=False)

def test():
    try:
        with open('../docs/pdf templates/nec_nota-corretagem_2026-03-05_spot_8656918_N29906416.pdf', 'rb') as f:
            response = client.post(
                "/api/v1/import/upload", 
                files={"file": ("test.pdf", f, "application/pdf")}
            )
            print("Status code:", response.status_code)
            print("Response:", response.json() if response.status_code < 500 else response.text)
    except Exception as e:
        traceback.print_exc()

if __name__ == "__main__":
    test()
