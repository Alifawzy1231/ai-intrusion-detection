# -*- coding: utf-8 -*-
"""
download_dataset.py
===================
سكربت اختياري لتحميل مجموعة بيانات NSL-KDD الكاملة من الإنترنت.

المشروع يحتوي بالفعل على عينة جاهزة داخل مجلد data/ (train.csv و test.csv)
حتى يعمل مباشرة بدون إنترنت. لكن إذا رغبت في استخدام البيانات الكاملة
للحصول على دقة أعلى، شغّل هذا السكربت:

    python src/download_dataset.py

سيقوم بتحميل الملفات الكاملة وإضافة أسماء الأعمدة وحفظها في مجلد data/.
"""

import os
import urllib.request

import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

# روابط النسخة الكاملة من مجموعة بيانات NSL-KDD (متاحة للعموم).
TRAIN_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain%2B.txt"
TEST_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTest%2B.txt"

# أسماء الأعمدة الـ 41 (الميزات) + عمود التصنيف + عمود الصعوبة.
COLUMN_NAMES = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
    "land", "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in",
    "num_compromised", "root_shell", "su_attempted", "num_root",
    "num_file_creations", "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count", "serror_rate",
    "srv_serror_rate", "rerror_rate", "srv_rerror_rate", "same_srv_rate",
    "diff_srv_rate", "srv_diff_host_rate", "dst_host_count", "dst_host_srv_count",
    "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate",
    "dst_host_serror_rate", "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate", "label", "difficulty",
]


def download_and_prepare(url: str, out_name: str):
    """تحميل ملف من الرابط، إضافة أسماء الأعمدة، ثم حفظه كملف CSV منظم."""
    print(f"جاري تحميل: {url}")
    tmp_path = os.path.join(DATA_DIR, out_name + ".tmp")
    urllib.request.urlretrieve(url, tmp_path)

    # قراءة الملف بدون رأس وإضافة أسماء الأعمدة يدوياً.
    df = pd.read_csv(tmp_path, names=COLUMN_NAMES)
    # عمود difficulty غير مطلوب في مشروعنا فنحذفه.
    df = df.drop(columns=["difficulty"])

    out_path = os.path.join(DATA_DIR, out_name)
    df.to_csv(out_path, index=False)
    os.remove(tmp_path)
    print(f"تم الحفظ في: {out_path}  (عدد الصفوف: {len(df)})")


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    download_and_prepare(TRAIN_URL, "train_full.csv")
    download_and_prepare(TEST_URL, "test_full.csv")
    print("\nتم تحميل البيانات الكاملة بنجاح ✅")
    print("لاستخدامها في التدريب، أعد تسميتها إلى train.csv و test.csv "
          "أو عدّل المسارات في src/train.py.")


if __name__ == "__main__":
    main()
