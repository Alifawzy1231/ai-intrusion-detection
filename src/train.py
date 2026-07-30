# -*- coding: utf-8 -*-
"""
train.py
========
سكربت تدريب نموذج الذكاء الاصطناعي (Model Training).

خطوات العمل:
1. تحميل بيانات التدريب والاختبار بعد معالجتها.
2. بناء "خط أنابيب" (Pipeline) يجمع بين المعالجة المسبقة وخوارزمية التعلّم.
3. تدريب النموذج على بيانات التدريب.
4. تقييم دقة النموذج على بيانات الاختبار.
5. حفظ النموذج المدرّب في مجلد models/ لاستخدامه لاحقاً في الواجهة.

الخوارزمية المستخدمة: Random Forest (الغابة العشوائية)
وهي مجموعة من أشجار القرار، سهلة الفهم وتعطي نتائج قوية للمبتدئين.

طريقة التشغيل:
    python src/train.py
"""

import os

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline

from preprocess import build_preprocessor, load_and_prepare

# المسارات الرئيسية للمشروع (نحسبها بالنسبة لموقع هذا الملف حتى تعمل من أي مكان).
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAIN_PATH = os.path.join(BASE_DIR, "data", "train.csv")
TEST_PATH = os.path.join(BASE_DIR, "data", "test.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "ids_model.joblib")


def train():
    """تدريب النموذج وتقييمه ثم حفظه على القرص."""
    print("1) جاري تحميل بيانات التدريب والاختبار ...")
    X_train, y_train = load_and_prepare(TRAIN_PATH)
    X_test, y_test = load_and_prepare(TEST_PATH)

    print(f"   عدد عينات التدريب: {len(X_train)} | عدد عينات الاختبار: {len(X_test)}")

    print("2) جاري بناء خط الأنابيب (معالجة + نموذج) ...")
    preprocessor = build_preprocessor(X_train)
    model = Pipeline(
        steps=[
            ("preprocess", preprocessor),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=120,     # عدد الأشجار في الغابة.
                    max_depth=None,        # نترك الأشجار تنمو بالكامل.
                    n_jobs=-1,             # استخدام كل أنوية المعالج لتسريع التدريب.
                    random_state=42,       # لتكرار نفس النتيجة في كل مرة.
                ),
            ),
        ]
    )

    print("3) جاري تدريب النموذج ... (قد يستغرق بضع ثوانٍ)")
    model.fit(X_train, y_train)

    print("4) جاري تقييم النموذج على بيانات الاختبار ...")
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n>>> دقة النموذج على بيانات الاختبار: {accuracy * 100:.2f}%\n")
    print("تقرير التصنيف التفصيلي:")
    print(classification_report(y_test, y_pred, zero_division=0))

    print("5) جاري حفظ النموذج المدرّب ...")
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"   تم حفظ النموذج في: {MODEL_PATH}")
    print("\nتم الانتهاء من التدريب بنجاح ✅")


if __name__ == "__main__":
    train()
