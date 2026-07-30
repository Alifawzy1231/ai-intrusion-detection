# -*- coding: utf-8 -*-
"""
preprocess.py
=============
سكربت المعالجة المسبقة للبيانات (Data Preprocessing).

المهام الأساسية لهذا الملف:
1. تحميل بيانات الشبكة من ملفات CSV.
2. تحويل أسماء الهجمات إلى فئات رئيسية (normal / DoS / Probe / R2L / U2R).
3. تجهيز الأعمدة (الرقمية والنصية) لتكون جاهزة لتدريب نموذج الذكاء الاصطناعي.

نستخدم أدوات scikit-learn مثل ColumnTransformer و OneHotEncoder و StandardScaler.
"""

import os
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from attack_map import label_to_category

# الأعمدة النصية (الفئوية) التي تحتاج إلى ترميز One-Hot.
CATEGORICAL_COLUMNS = ["protocol_type", "service", "flag"]

# اسم عمود الهدف (الناتج) بعد تحويله إلى فئات.
TARGET_COLUMN = "attack_category"


def load_dataset(csv_path: str) -> pd.DataFrame:
    """تحميل ملف بيانات CSV وإرجاعه على شكل DataFrame.

    نتحقق أولاً من وجود الملف حتى نعطي رسالة خطأ واضحة للطالب إن كان مفقوداً.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"لم يتم العثور على ملف البيانات: {csv_path}\n"
            "تأكد من تشغيل سكربت تحميل البيانات أو من وجود الملفات داخل مجلد data/."
        )
    return pd.read_csv(csv_path)


def add_attack_category(df: pd.DataFrame) -> pd.DataFrame:
    """إضافة عمود جديد يحتوي على الفئة الرئيسية للهجوم بدلاً من الاسم التفصيلي."""
    df = df.copy()
    df[TARGET_COLUMN] = df["label"].apply(label_to_category)
    return df


def split_features_target(df: pd.DataFrame):
    """فصل البيانات إلى (X) المدخلات و (y) الناتج المطلوب توقعه.

    نحذف عمود label الأصلي وعمود attack_category من المدخلات حتى لا "يغش" النموذج.
    """
    y = df[TARGET_COLUMN]
    X = df.drop(columns=["label", TARGET_COLUMN])
    return X, y


def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    """بناء أداة المعالجة المسبقة التي تحوّل البيانات إلى أرقام يفهمها النموذج.

    - الأعمدة النصية: نستخدم OneHotEncoder لتحويلها إلى أعمدة رقمية (0/1).
    - الأعمدة الرقمية: نستخدم StandardScaler لتوحيد المقياس (مهم لبعض الخوارزميات).
    """
    # كل الأعمدة الرقمية = كل الأعمدة ما عدا النصية.
    numeric_columns = [c for c in X.columns if c not in CATEGORICAL_COLUMNS]

    preprocessor = ColumnTransformer(
        transformers=[
            # handle_unknown="ignore" حتى لا ينهار النموذج عند رؤية قيمة جديدة وقت التنبؤ.
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLUMNS),
            ("num", StandardScaler(), numeric_columns),
        ]
    )
    return preprocessor


def load_and_prepare(csv_path: str):
    """دالة مختصرة تجمع كل الخطوات: تحميل + تحويل الفئة + فصل المدخلات عن الناتج."""
    df = load_dataset(csv_path)
    df = add_attack_category(df)
    X, y = split_features_target(df)
    return X, y
