from sklearn.ensemble import IsolationForest
import joblib
import numpy as np

# بيانات طبيعية (طلبات عادية)
normal_data = np.array([
    [5, 6, 0, 0, 40],
    [4, 8, 0, 0, 45],
    [6, 7, 0, 0, 50],
    [5, 5, 0, 0, 42],
])

model = IsolationForest(
    n_estimators=100,
    contamination=0.2,
    random_state=42
)

model.fit(normal_data)

joblib.dump(model, "ai/isolation_forest.pkl")
print("Model trained & saved")
