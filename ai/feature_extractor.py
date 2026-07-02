import re

def extract_features(request, body: dict):
    username = body.get("username", "")
    password = body.get("password", "")

    features = [
        len(username),                     # طول اسم المستخدم
        len(password),                     # طول كلمة المرور
        int(bool(re.search(r"'|--|OR", username, re.IGNORECASE))),  # SQL pattern
        int(bool(re.search(r"'|--|OR", password, re.IGNORECASE))),
        len(str(body)),                    # حجم الـ payload
    ]

    return features
