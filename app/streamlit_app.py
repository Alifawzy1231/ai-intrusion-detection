# -*- coding: utf-8 -*-
"""
streamlit_app.py
================
الواجهة الرسومية (Web UI) لنظام كشف التسلل المدعوم بالذكاء الاصطناعي.

تتيح هذه الواجهة للمستخدم:
1. اختيار عينة عشوائية من بيانات الاختبار وتحليلها.
2. أو رفع ملف CSV يحتوي على سجلات مرور الشبكة.
ثم تعرض النتيجة: نوع الهجوم، نسبة الثقة، وهل المرور آمن أم مشبوه.

طريقة التشغيل:
    streamlit run app/streamlit_app.py
"""

import os
import sys

import pandas as pd
import streamlit as st

# إضافة مجلد src إلى مسار بايثون حتى نستطيع استيراد وحداتنا الخاصة.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "src"))

from predict import load_model, predict_record  # noqa: E402
from preprocess import load_dataset  # noqa: E402

TEST_PATH = os.path.join(BASE_DIR, "data", "test.csv")

# إعدادات الصفحة العامة.
st.set_page_config(
    page_title="نظام كشف التسلل بالذكاء الاصطناعي",
    page_icon="🛡️",
    layout="centered",
)

# تنسيق بسيط لجعل الاتجاه من اليمين لليسار (RTL) لأن الواجهة باللغة العربية.
st.markdown(
    """
    <style>
    .stApp { direction: rtl; text-align: right; }
    h1, h2, h3, p, label, div { text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_model():
    """تحميل النموذج مرة واحدة فقط وتخزينه في الذاكرة لتسريع الواجهة."""
    return load_model()


@st.cache_data
def get_test_data():
    """تحميل بيانات الاختبار مرة واحدة لعرض عينات منها."""
    return load_dataset(TEST_PATH)


def show_result(result: dict):
    """عرض نتيجة التحليل بشكل واضح وجميل للمستخدم."""
    # عنوان الحالة (آمن أو مشبوه) بلون مناسب.
    if result["is_safe"]:
        st.success(f"### الحالة: {result['status_arabic']}")
    else:
        st.error(f"### الحالة: {result['status_arabic']}")

    # عرض ثلاثة مؤشرات رئيسية جنباً إلى جنب.
    col1, col2 = st.columns(2)
    with col1:
        st.metric("نوع الهجوم المكتشف", result["category_arabic"])
    with col2:
        st.metric("نسبة الثقة", f"{result['confidence'] * 100:.1f}%")

    # شريط تقدم يوضح نسبة الثقة بصرياً.
    st.progress(result["confidence"])

    # وصف مبسّط لنوع الهجوم.
    st.info(result["description"])

    # رسم بياني يوضح احتمال كل فئة (اختياري لكنه مفيد للفهم).
    st.subheader("احتمالات جميع الفئات")
    probs = pd.Series(result["class_probabilities"]).sort_values(ascending=False)
    st.bar_chart(probs)


def main():
    st.title("🛡️ نظام كشف التسلل المدعوم بالذكاء الاصطناعي")
    st.write(
        "هذا المشروع يستخدم تعلّم الآلة (Machine Learning) لتحليل مرور الشبكة "
        "وتحديد ما إذا كان **طبيعياً وآمناً** أم أنه **هجوم مشبوه**، مع بيان "
        "نوع الهجوم ونسبة الثقة في النتيجة."
    )

    # الشريط الجانبي: معلومات عن المشروع.
    with st.sidebar:
        st.header("عن المشروع")
        st.write(
            "- الخوارزمية: Random Forest\n"
            "- البيانات: NSL-KDD\n"
            "- الفئات: طبيعي / DoS / Probe / R2L / U2R"
        )
        st.write("مشروع تعليمي لمادة الأمن السيبراني.")

    # محاولة تحميل النموذج مع رسالة خطأ واضحة إن لم يكن موجوداً.
    try:
        model = get_model()
    except FileNotFoundError as error:
        st.warning(str(error))
        st.stop()

    st.divider()
    st.subheader("١) اختر طريقة إدخال البيانات")

    mode = st.radio(
        "طريقة الإدخال:",
        ["عينة عشوائية من بيانات الاختبار", "رفع ملف CSV خاص بي"],
    )

    record = None      # السجل الذي سيتم تحليله.
    true_label = None  # التصنيف الحقيقي (إن وُجد) لعرضه للمقارنة.

    if mode == "عينة عشوائية من بيانات الاختبار":
        test_df = get_test_data()
        if st.button("🎲 اختر عينة عشوائية"):
            # نحفظ العينة في حالة الجلسة حتى لا تتغير عند كل تفاعل.
            st.session_state["sample"] = test_df.sample(n=1)

        if "sample" in st.session_state:
            sample = st.session_state["sample"]
            true_label = sample["label"].iloc[0]
            record = sample.drop(columns=["label"])
            st.write("**السجل المختار (أول الأعمدة):**")
            st.dataframe(record.iloc[:, :8])

    else:
        uploaded = st.file_uploader("ارفع ملف CSV بنفس أعمدة بيانات NSL-KDD", type="csv")
        if uploaded is not None:
            user_df = pd.read_csv(uploaded)
            # إذا احتوى الملف على عمود label نحذفه لأنه ليس من مدخلات النموذج.
            if "label" in user_df.columns:
                user_df = user_df.drop(columns=["label"])
            st.write(f"تم رفع {len(user_df)} سجل. سيتم تحليل أول سجل.")
            record = user_df.iloc[[0]]

    st.divider()
    st.subheader("٢) تحليل المرور")

    # زر التحليل يظهر فقط عند توفر سجل صالح.
    if record is not None and st.button("🔍 حلّل الآن"):
        result = predict_record(model, record)
        show_result(result)
        if true_label is not None:
            st.caption(f"التصنيف الحقيقي لهذا السجل في البيانات: **{true_label}**")


if __name__ == "__main__":
    main()
