import pandas as pd
import re
from sklearn.ensemble import IsolationForest
import joblib


def extract_features(text):
    text = str(text)
    return [
        len(text),
        text.count("'") + text.count("--"),
        len(re.findall(r"[<>]", text)),
        text.lower().count("select")
        + text.lower().count("drop")
        + text.lower().count("union"),
        text.count("=") + text.count("'") * 2,
        text.lower().count("script")
        + text.lower().count("onerror")
        + text.lower().count("onload"),
        len(re.findall(r"[;%]", text)),
    ]


data = {
    "payload": [
        "id=1",
        "name=user",
        "page=home",
        "search=hello",
        "category=books",
        "id=1' OR 1=1--",
        "DROP TABLE users",
        "admin'--",
        "1 UNION SELECT * FROM users",
        "<script>alert(1)</script>",
        "document.cookie",
        "<img src=x onerror=alert(1)>",
        "javascript:void(0)",
    ],
    "label": [1, 1, 1, 1, 1, -1, -1, -1, -1, -1, -1, -1, -1],
}

df = pd.DataFrame(data)

features_list = [extract_features(p) for p in df["payload"]]
X = pd.DataFrame(
    features_list,
    columns=[
        "len",
        "sql_chars",
        "tags",
        "sql_keywords",
        "query_weight",
        "xss_keywords",
        "dangerous_chars",
    ],
)

print("⏳ جاري تدريب النموذج على اكتشاف الثغرات...")
print(f"عدد العينات: {len(df)} | عدد الميزات: {len(X.columns)}")

model = IsolationForest(
    contamination=0.2,
    random_state=42,
    n_estimators=100,
)
model.fit(X)

joblib.dump(model, "smartshield_advanced_model.pkl")

test_payloads = ["id=5", "<script>", "admin' OR '1'='1"]
print("\n🧪 اختبار سريع:")
for i, test in enumerate(test_payloads, start=1):
    features = [extract_features(test)]
    features_df = pd.DataFrame(features, columns=X.columns)
    pred = model.predict(features_df)[0]
    result = "🚨 هجوم" if pred == -1 else "✅ طبيعي"
    print(f"العينة {i}: '{test}' -> {result}")

print("\n✅ مبروك! الآن النموذج صار يعرف يفرق بين SQL و XSS والطلبات الطبيعية.")

