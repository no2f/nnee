from fastapi import FastAPI, Request
import numpy as np
import joblib

# 1️⃣ تحميل نموذج الذكاء الاصطناعي
model = joblib.load("api_model.pkl")

# 2️⃣ إنشاء البوابة الذكية
app = FastAPI(title="SmartShield AI Gateway")


# 3️⃣ دالة لتقييم الطلبات
def evaluate_request(payload_len, request_rate, special_char_count):
    features = np.array([[payload_len, request_rate, special_char_count]])
    pred = model.predict(features)  # 1 = طبيعي, -1 = هجوم
    if pred[0] == -1:
        return {"risk": "high", "action": "block"}
    else:
        return {"risk": "low", "action": "allow"}


# 4️⃣ واجهة API لتلقي الطلبات
@app.post("/api_request")
async def api_request(request: Request):
    data = await request.json()

    # استخراج الخصائص
    payload_len = data.get("payload_len", 0)
    request_rate = data.get("request_rate", 0)
    special_char_count = data.get("special_char_count", 0)

    # تقييم الطلب باستخدام AI
    result = evaluate_request(payload_len, request_rate, special_char_count)
    return result

