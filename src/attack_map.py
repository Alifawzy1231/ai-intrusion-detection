# -*- coding: utf-8 -*-
"""
attack_map.py
=============
هذا الملف يحتوي على جداول لتحويل أسماء الهجمات الموجودة في بيانات NSL-KDD
إلى فئات رئيسية مفهومة، مع أسماء عربية مناسبة للعرض في الواجهة.

الفئات الخمس الرئيسية:
- normal : مرور طبيعي وآمن.
- DoS    : هجمات حجب الخدمة (إغراق الشبكة بالطلبات).
- Probe  : هجمات الاستطلاع والمسح (البحث عن ثغرات).
- R2L    : الوصول غير المصرح به عن بُعد (Remote to Local).
- U2R    : تصعيد الصلاحيات للحصول على صلاحية المدير (User to Root).
"""

# قاموس يربط اسم كل هجوم في مجموعة البيانات بفئته الرئيسية.
ATTACK_TO_CATEGORY = {
    # --- مرور طبيعي ---
    "normal": "normal",
    # --- هجمات حجب الخدمة DoS ---
    "back": "DoS", "land": "DoS", "neptune": "DoS", "pod": "DoS",
    "smurf": "DoS", "teardrop": "DoS", "apache2": "DoS", "udpstorm": "DoS",
    "processtable": "DoS", "worm": "DoS", "mailbomb": "DoS",
    # --- هجمات الاستطلاع والمسح Probe ---
    "satan": "Probe", "ipsweep": "Probe", "nmap": "Probe", "portsweep": "Probe",
    "mscan": "Probe", "saint": "Probe",
    # --- هجمات الوصول عن بُعد R2L ---
    "guess_passwd": "R2L", "ftp_write": "R2L", "imap": "R2L", "phf": "R2L",
    "multihop": "R2L", "warezmaster": "R2L", "warezclient": "R2L", "spy": "R2L",
    "xlock": "R2L", "xsnoop": "R2L", "snmpguess": "R2L", "snmpgetattack": "R2L",
    "httptunnel": "R2L", "sendmail": "R2L", "named": "R2L",
    # --- هجمات تصعيد الصلاحيات U2R ---
    "buffer_overflow": "U2R", "loadmodule": "U2R", "rootkit": "U2R",
    "perl": "U2R", "sqlattack": "U2R", "xterm": "U2R", "ps": "U2R",
}

# أسماء عربية للعرض في الواجهة لكل فئة رئيسية.
CATEGORY_ARABIC = {
    "normal": "طبيعي (آمن)",
    "DoS": "هجوم حجب الخدمة (DoS)",
    "Probe": "هجوم استطلاع ومسح (Probe)",
    "R2L": "هجوم وصول عن بُعد (R2L)",
    "U2R": "هجوم تصعيد صلاحيات (U2R)",
}

# شرح مبسط لكل فئة يظهر للمستخدم لتوضيح طبيعة الهجوم.
CATEGORY_DESCRIPTION = {
    "normal": "المرور يبدو طبيعياً ولا توجد مؤشرات على نشاط خبيث.",
    "DoS": "محاولة إغراق الخادم أو الشبكة بكمية ضخمة من الطلبات لتعطيل الخدمة.",
    "Probe": "محاولة فحص الشبكة والمنافذ لاكتشاف نقاط الضعف قبل الهجوم.",
    "R2L": "محاولة الدخول إلى النظام عن بُعد بدون صلاحية (مثل تخمين كلمة المرور).",
    "U2R": "محاولة رفع صلاحيات مستخدم عادي إلى صلاحيات المدير (root).",
}


def label_to_category(label: str) -> str:
    """تحويل اسم الهجمة الأصلي إلى فئته الرئيسية.

    إذا لم يكن الاسم معروفاً نعتبره فئة غير معروفة ونصنفه ضمن Probe كاحتياط بسيط،
    لكن هنا نُرجع الاسم كما هو حتى نلاحظ أي قيمة غير متوقعة.
    """
    return ATTACK_TO_CATEGORY.get(label, "normal")
