import base64
import json
import os
import platform
import secrets
import socket
import sys
from pathlib import Path
import uuid

from utils.popup_screen import show_popup


current_file = Path(__file__).resolve()
src_dir = current_file.parents[2]
sys.path.insert(0, str(src_dir))


from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from fastapi import BackgroundTasks, FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


app = FastAPI(
    title="POPUP API client",
    description="POPUP API client",
    version="0.0.1",
    deprecated=False
)

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["access-control-allow-headers"] = "authorization, content-type"
        response.headers["access-control-allow-methods"] = "GET, POST, PUT, DELETE, PATCH, OPTIONS"
        response.headers["access-control-allow-origin"] = os.getenv("CORS_ALLOW_ORIGIN", "")
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response
app.add_middleware(SecurityHeadersMiddleware)

@app.options("/{path:path}")
async def options_handler(path: str):
    return Response(
        content="",
        headers={
            "access-control-allow-origin": os.getenv("CORS_ALLOW_ORIGIN", ""),
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Authorization, Content-Type",
        },
        status_code=200
    )

@app.get("/")
def status_check():
    return {'status': 'ok'}

@app.get("/check")
def status_check():
    hostname = socket.gethostname()
    mac = ':'.join(f'{(uuid.getnode()>>i)&0xff:02x}' for i in range(0,8*6,8)[::-1])
    operating_system = platform.system() + " " + platform.release()
    key = AESGCM.generate_key(bit_length=256)
    with open("key.bin", "wb") as f:
        f.write(key)
    data = {"hostname": hostname, "mac": mac, "operating_system": operating_system, "key": key.hex()}

    with open("public_key.pem", "rb") as f:
        public_key = load_pem_public_key(f.read())
        ciphertext = public_key.encrypt(
        json.dumps(data).encode('utf-8'),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
    
    return ciphertext.hex()

@app.post('/launch')
async def create_popup(
    request: Request,
    background_tasks: BackgroundTasks
):
    with open("key.bin", "rb") as f:
        key = f.read()
    aesgcm = AESGCM(key)
    body_bytes = await request.body()
    text = body_bytes.decode("utf-8")
    data = base64.urlsafe_b64decode(text.encode("utf-8"))
    nonce = data[:12]
    ct = data[12:]
    plaintext = aesgcm.decrypt(nonce, ct, associated_data=None)
    payload = json.loads(plaintext.decode("utf-8"))
    background_tasks.add_task(show_popup, payload['image_base64'], payload['name'], payload['description'])
    return Response(content="OK", media_type="text/plain")
