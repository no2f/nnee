import pandas as pd
import numpy as np

# توليد بيانات لطلبات طبيعية (1000 طلب)
normal_data = {
    "payload_len": np.random.randint(10, 100, 1000),
    "request_rate": np.random.randint(1, 5, 1000),
    "special_char_count": np.random.randint(0, 2, 1000),
    "label": 1,
}

# توليد بيانات لهجمات (50 هجوم)
attack_data = {
    "payload_len": np.random.randint(500, 2000, 50),
    "request_rate": np.random.randint(50, 100, 50),
    "special_char_count": np.random.randint(10, 30, 50),
    "label": -1,
}

# دمجهم في ملف واحد
df = pd.concat([pd.DataFrame(normal_data), pd.DataFrame(attack_data)]).sample(frac=1)
df.to_csv("api_traffic.csv", index=False)
print("✅ ممتاز! تم إنشاء ملف api_traffic.csv بنجاح.")

