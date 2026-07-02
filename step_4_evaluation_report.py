import pandas as pd
import joblib
from sklearn.metrics import classification_report, confusion_matrix
import re

# 1. تحميل النموذج المطور ودالة استخراج الميزات
model = joblib.load("smartshield_advanced_model.pkl")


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


# 2. تجهيز بيانات اختبار جديدة "لم يراها النموذج من قبل"
test_data = {
    "payload": [
        "user_id=55",
        "search=laptop",
        "order=asc",
        "id=' or 1=1 --",
        "exec sp_executesql",
        "union select null",
        "<svg/onload=alert(1)>",
        "<iframe src=javascript:alert(1)>",
        "name=ahmed",
        "query=python_course",
    ],
    "actual_label": [1, 1, 1, -1, -1, -1, -1, -1, 1, 1],
}

# 3. تحويل البيانات واختبار النموذج
features = [extract_features(p) for p in test_data["payload"]]
X_test = pd.DataFrame(features)
predictions = model.predict(X_test)

# 4. طباعة التقرير الاحترافي
print("📊 --- تقرير أداء ذكاء SmartShield --- 📊\n")
print(
    classification_report(
        test_data["actual_label"],
        predictions,
        target_names=["Attack (Blocked)", "Normal (Allowed)"],
    )
)

print("\n📈 مصفوفة الارتباك (Confusion Matrix):")
print(confusion_matrix(test_data["actual_label"], predictions))

