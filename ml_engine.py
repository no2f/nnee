import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import logging
import random

logger = logging.getLogger("MLEngine")

class AnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
        self.is_trained = False
        self.feature_columns = ['req_count_1min', 'payload_len', 'method_code', 'time_since_last']

    def train_dummy_model(self):
        """
        تدريب النموذج على بيانات مصطنعة تمثل السلوك الطبيعي
        لغرض النموذج الأولي (Prototype) فقط
        """
        logger.info("Training ML model on synthetic data...")
        
        # توليد بيانات طبيعية (Normal Behavior)
        # req_count_1min: عادة بين 1 و 20 طلب في الدقيقة
        # payload_len: عادة طلبات صغيرة (0-1000 بايت)
        # method_code: 0 (GET), 1 (POST), 2 (PUT)
        # time_since_last: عادة بضع ثواني (1-60)
        
        n_samples = 1000
        data = {
            'req_count_1min': np.random.normal(10, 5, n_samples),  # متوسط 10 طلبات/دقيقة
            'payload_len': np.random.exponential(100, n_samples),  # متوسط 100 بايت
            'method_code': np.random.choice([0, 1, 2], n_samples, p=[0.7, 0.2, 0.1]), # غالباً GET
            'time_since_last': np.random.exponential(5, n_samples) # متوسط 5 ثواني
        }
        
        df = pd.DataFrame(data)
        
        # تنظيف البيانات السالبة إن وجدت
        df[df < 0] = 0
        
        self.model.fit(df[self.feature_columns])
        self.is_trained = True
        logger.info("Model trained successfully.")

    def predict_risk_score(self, features):
        """
        التنبؤ بدرجة الخطر (0-100)
        """
        if not self.is_trained:
            self.train_dummy_model()

        # تحويل الخصائص إلى DataFrame
        # features input expected: dict
        # method mapping: GET=0, POST=1, PUT=2, DELETE=3, OTHERS=4
        method_map = {'GET': 0, 'POST': 1, 'PUT': 2, 'DELETE': 3}
        method_code = method_map.get(features.get('method', 'GET').upper(), 4)
        
        input_data = pd.DataFrame([{
            'req_count_1min': features.get('req_count_1min', 1),
            'payload_len': features.get('payload_len', 0),
            'method_code': method_code,
            'time_since_last': features.get('time_since_last', 10)
        }])
        
        # Isolation Forest returns:
        # 1 for inliers (normal)
        # -1 for outliers (anomaly)
        # decision_function: returns a score. Lower is more anomalous.
        
        anomaly_score = self.model.decision_function(input_data)[0]
        
        # تحويل النتيجة إلى سكور 0-100
        # decision_function عادة يعطي قيم بين -0.5 (شاذ جداً) و 0.5 (طبيعي جداً)
        # نحتاج عكسها وتطبيعها: كلما قلت القيمة زاد الخطر
        
        # تطبيع تقريبي:
        # score = 0.5 -> Risk 0
        # score = 0.0 -> Risk 50
        # score = -0.5 -> Risk 100
        
        # معادلة خطية بسيطة للتحويل: Risk = (0.5 - score) * 100
        # لكن سنحدد الحدود بدقة
        
        raw_score = anomaly_score
        
        # تحويل خطي بسيط مع قص القيم (Clipping)
        # إذا كان raw_score = 0.2 (طبيعي) -> (0.5 - 0.2) * 100 = 30
        # إذا كان raw_score = -0.2 (شاذ) -> (0.5 - (-0.2)) * 100 = 70
        
        risk_score = (0.5 - raw_score) * 100
        
        # ضبط الحدود
        risk_score = max(0, min(100, risk_score))
        
        return int(risk_score)
