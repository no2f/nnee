import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

# 1️⃣ قراءة بيانات API
df = pd.read_csv("api_traffic.csv")
X = df[["payload_len", "request_rate", "special_char_count"]]

# 2️⃣ إنشاء نموذج Isolation Forest
model = IsolationForest(contamination=0.05, random_state=42)
model.fit(X)

# 3️⃣ حفظ النموذج لاستخدامه لاحقاً
joblib.dump(model, "api_model.pkl")
print("✅ نموذج AI جاهز ومخزن باسم api_model.pkl")

