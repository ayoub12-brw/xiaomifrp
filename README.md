# Hanover Tool

مشروع ويب مبني بـ Flask لإدارة المستخدمين والعمليات التقنية مع واجهة عربية حديثة.

## المتطلبات
- Python 3.10+
- Flask
- flask_cors
- pyjwt
- werkzeug

## التشغيل المحلي
1. أنشئ بيئة افتراضية:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. ثبّت المتطلبات:
   ```bash
   pip install flask flask_cors pyjwt werkzeug
   ```
3. شغّل السيرفر:
   ```bash
   python server.py
   ```

## الملفات
- server.py: الكود الرئيسي للتطبيق

## ملاحظات
- تأكد من تغيير SECRET_KEY في الكود قبل النشر.
- قاعدة البيانات SQLite تُنشأ تلقائياً عند التشغيل الأول.
