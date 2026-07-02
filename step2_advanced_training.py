import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

# 1. تحميل البيانات (تأكد أن ملف api_traffic.csv موجود)
df = pd.read_csv("api_traffic.csv")

# 2. تحسين المعايير (Hyperparameter Tuning)
# سنقوم بتعديل n_estimators لزيادة دقة الغابة العشوائية
# وتعديل contamination بناءً على دقة البيانات لدينا
model = IsolationForest(
    n_estimators=200,      # زيادة عدد الأشجار لزيادة الدقة
    max_samples="auto",
    contamination=0.07,    # رفعنا النسبة قليلاً لتشمل هجمات أكثر تعقيداً
    random_state=42,
)

# 3. تدريب "العقل" على الميزات الثلاث
X = df[["payload_len", "request_rate", "special_char_count"]]
model.fit(X)

# 4. حفظ النموذج المطور
joblib.dump(model, "api_model.pkl")

print("🎯 تم تحديث ذكاء SmartShield بنموذج أكثر دقة!")

# اختبار ذكاء النموذج
test_samples = [
    [50, 2, 0],    # طلب طبيعي (متوقع 1)
    [1500, 1, 15], # هجوم SQL (متوقع -1)
    [40, 100, 0],  # هجوم Brute Force (متوقع -1)
]

predictions = model.predict(test_samples)
for i, pred in enumerate(predictions):
    status = "✅ آمن" if pred == 1 else "🚨 هجوم!!"
    print(f"العينة {i+1}: {status}")

