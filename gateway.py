import time
import json
import logging
from collections import defaultdict, deque
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import uvicorn
from pydantic import BaseModel
import sys

# إعداد السجلات
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('server.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("SecurityGateway")

logger.info("Starting imports...")

# استيراد وظائف الذكاء الاصطناعي الجديدة
try:
    from ai.feature_extractor import extract_features
    from ai.model import predict_risk
    from ai.ml_engine import calculate_risk
    logger.info("AI imports successful")
except Exception as e:
    logger.error(f"AI imports failed: {e}")
    raise

app = FastAPI(title="Smart Security Gateway Prototype")

# تفعيل CORS للسماح للواجهة الأمامية بالاتصال
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Risk-Score", "X-Decision", "X-Security-Gateway-Latency"]
)

# تخزين مؤقت لحالة الطلبات (لغرض الإحصائيات فقط الآن)
request_history = defaultdict(lambda: deque(maxlen=100))

async def analyze_request(request, body: dict):
    ip = request.client.host if request.client else "unknown"
    path = request.url.path
    try:
        payload_str = json.dumps(body) if isinstance(body, dict) else str(body)
    except Exception:
        payload_str = ""
    risk = calculate_risk(ip, payload_str, path)
    decision = "BLOCK" if risk >= 70 else ("CHALLENGE" if risk >= 40 else "ALLOW")
    if decision == "BLOCK":
        risk = 100
    return risk, decision

class SecurityGatewayMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        
        # تسجيل الطلب للإحصائيات
        request_history[client_ip].append(time.time())

        # تجاهل الواجهة والملفات الثابتة: الذكاء يطبق فقط على /api/*
        if not path.startswith("/api"):
            return await call_next(request)
        
        # قراءة الـ Body
        body_bytes = await request.body()
        try:
            body_json = json.loads(body_bytes)
        except:
            body_json = {}
            
        # إعادة تعيين الـ Body ليتمكن التطبيق من قراءته لاحقاً
        async def receive():
            return {"type": "http.request", "body": body_bytes, "more_body": False}
        request._receive = receive
        
        # تحليل الطلب
        risk, decision = await analyze_request(request, body_json)
        
        logger.info(f"IP: {client_ip} | Risk: {risk} | Decision: {decision}")

        # تنفيذ القرار
        response_headers = {
            "X-Risk-Score": str(risk),
            "X-Decision": decision
        }

        if decision == "BLOCK":
            return JSONResponse(
                status_code=403,
                content={"error": "Access Denied: High Security Risk Detected", "risk_score": risk, "decision": decision},
                headers=response_headers
            )
        elif decision == "CHALLENGE":
            time.sleep(2)  # محاكاة تأخير
            
        # تمرير الطلب للتطبيق
        response = await call_next(request)
        
        # إضافة الترويسات للرد
        for k, v in response_headers.items():
            response.headers[k] = v
            
        return response

app.add_middleware(SecurityGatewayMiddleware)

# ---------------------------------------------------------
# نقاط النهاية المحمية (Protected API)
# ---------------------------------------------------------

class LoginRequest(BaseModel):
    username: str
    password: str

class ProfileUpdate(BaseModel):
    bio: str
    email: str

@app.post("/api/login")
async def login(data: LoginRequest):
    # محاكاة تسجيل دخول
    if data.username == "admin" and data.password == "secret":
        return {"token": "fake-jwt-token", "message": "Login successful"}
    return JSONResponse(status_code=401, content={"error": "Invalid credentials"})

@app.put("/api/update-profile")
async def update_profile(data: ProfileUpdate):
    return {"message": "Profile updated successfully", "data": data}

@app.get("/api/metrics")
async def metrics(request: Request):
    """
    Educational-only metrics endpoint inside safe test environment.
    Returns request rate (last 60s) for current client IP.
    """
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    history = request_history[ip]
    while history and history[0] < now - 60:
        history.popleft()
    return {"req_count_1min": len(history)}

@app.get("/")
async def root():
    return FileResponse('static/index.html')

# تقديم الملفات الثابتة (CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    logger.info("Starting Smart Security Gateway...")
    try:
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
    except Exception as e:
        logger.error(f"Server failed to start: {e}")
        raise
