import joblib
import numpy as np

_model = None

def get_model():
    global _model
    if _model is None:
        _model = joblib.load("./ai/isolation_forest.pkl")
    return _model

def predict_risk(features):
    model = get_model()
    features = np.array(features).reshape(1, -1)
    score = model.decision_function(features)[0]
    risk = int((1 - score) * 100)
    return max(0, min(100, risk))
