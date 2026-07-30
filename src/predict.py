# -*- coding: utf-8 -*-
"""
predict.py
==========
وحدة التنبؤ (Prediction).

تقوم هذه الوحدة بتحميل النموذج المدرّب ثم استخدامه لتحليل سجلات مرور الشبكة
وإرجاع النتيجة بشكل مبسّط:
- نوع الهجوم المكتشف (إن وُجد).
- نسبة الثقة في التنبؤ (Confidence).
- هل المرور آمن أم مشبوه.

يمكن استخدام هذه الوحدة من الطرفية مباشرة، أو استيرادها داخل واجهة Streamlit.
"""

import os

import joblib
import pandas as pd

from attack_map import CATEGORY_ARABIC, CATEGORY_DESCRIPTION

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "ids_model.joblib")


def load_model(model_path: str = MODEL_PATH):
    """تحميل النموذج المدرّب من القرص.

    إذا لم يكن النموذج موجوداً نطلب من المستخدم تشغيل سكربت التدريب أولاً.
    """
    if not os.path.exists(model_path):
        raise FileNotFoundError(
            "النموذج غير موجود بعد. الرجاء تشغيل الأمر: python src/train.py "
            "لتدريب النموذج وحفظه أولاً."
        )
    return joblib.load(model_path)


def predict_record(model, record: pd.DataFrame) -> dict:
    """تحليل سجل واحد (صف واحد) وإرجاع نتيجة مفصّلة على شكل قاموس.

    الخطوات:
    1. النموذج يتوقع الفئة الأكثر احتمالاً (predict).
    2. نحسب احتمالات كل الفئات (predict_proba) لمعرفة نسبة الثقة.
    3. نترجم النتيجة إلى معلومات واضحة بالعربية.
    """
    # التأكد أن المدخل صف واحد فقط.
    if len(record) != 1:
        raise ValueError("دالة predict_record تتوقع سجلاً واحداً فقط (صف واحد).")

    # الفئة المتوقعة (مثل normal أو DoS ...).
    predicted_category = model.predict(record)[0]

    # حساب نسبة الثقة = أعلى احتمال بين كل الفئات.
    probabilities = model.predict_proba(record)[0]
    classes = model.named_steps["classifier"].classes_
    confidence = float(max(probabilities))

    # هل المرور آمن؟ يكون آمناً فقط إذا كانت الفئة المتوقعة "normal".
    is_safe = predicted_category == "normal"

    # قاموس يربط كل فئة باحتمالها (لعرضه في الواجهة إن رغبنا).
    class_probabilities = {
        cls: float(prob) for cls, prob in zip(classes, probabilities)
    }

    return {
        "category": predicted_category,
        "category_arabic": CATEGORY_ARABIC.get(predicted_category, predicted_category),
        "description": CATEGORY_DESCRIPTION.get(predicted_category, ""),
        "confidence": confidence,
        "is_safe": is_safe,
        "status_arabic": "آمن ✅" if is_safe else "مشبوه ⚠️",
        "class_probabilities": class_probabilities,
    }


def _demo():
    """مثال بسيط للتشغيل من الطرفية: يأخذ أول صف من بيانات الاختبار ويحلله."""
    from preprocess import load_dataset

    model = load_model()
    test_path = os.path.join(BASE_DIR, "data", "test.csv")
    df = load_dataset(test_path)

    # نأخذ عينة عشوائية واحدة ونحذف عمود label لأنه ليس من مدخلات النموذج.
    sample = df.sample(n=1, random_state=None)
    true_label = sample["label"].iloc[0]
    record = sample.drop(columns=["label"])

    result = predict_record(model, record)
    print("=" * 50)
    print(f"الاسم الحقيقي للسجل (من البيانات): {true_label}")
    print(f"الفئة المتوقعة       : {result['category_arabic']}")
    print(f"نسبة الثقة           : {result['confidence'] * 100:.2f}%")
    print(f"الحالة               : {result['status_arabic']}")
    print(f"الوصف                : {result['description']}")
    print("=" * 50)


if __name__ == "__main__":
    _demo()
