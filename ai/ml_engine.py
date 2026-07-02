import re
import time
from collections import defaultdict

# تخزين عدد الطلبات لكل IP
request_counter = defaultdict(list)


def calculate_risk(ip, payload, path="/api/login"):
    risk = 10  # القيمة الأساسية

    # -------------------
    # 1️⃣ كشف SQL Injection
    # -------------------
    sql_patterns = [
        r"or\s+1=1",
        r"union\s+select",
        r"drop\s+table",
        r"--",
        r"'"
    ]

    for pattern in sql_patterns:
        if re.search(pattern, payload.lower()):
            risk += 60
            break

    # -------------------
    # 2️⃣ كشف Brute Force
    # -------------------
    now = time.time()
    request_counter[ip].append(now)

    # نحسب الطلبات خلال آخر 10 ثواني
    request_counter[ip] = [t for t in request_counter[ip] if now - t < 10]

    if len(request_counter[ip]) > 10:
        risk += 30

    # -------------------
    # تحديد الحد الأعلى
    # -------------------
    return min(risk, 100)
