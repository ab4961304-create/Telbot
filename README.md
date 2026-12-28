# بات ثبت سفارش تلگرام (Python)

## امکانات
- انتخاب نوع خدمت از منو
- دریافت توضیحات سفارش و نام مشتری
- دریافت اختیاری شماره تماس
- نمایش پیش‌نمایش و تأیید مشتری
- ارسال سفارش تأییدشده برای مدیر بات

این نمونه فقط برای خدمات مجاز طراحی شده؛ برای هک غیرمجاز، استخراج اطلاعات خصوصی افراد یا بدافزار/RAT استفاده نشود.

## راه‌اندازی محلی
1. Python 3.10 یا جدیدتر نصب کنید.
2. وابستگی‌ها را نصب کنید:
   `pip install -r requirements.txt`
3. از BotFather توکن بگیرید.
4. شناسه عددی تلگرام مدیر را پیدا کنید.
5. متغیرهای محیطی را تنظیم کنید:
   - `BOT_TOKEN`
   - `ADMIN_CHAT_ID`
6. اجرا:
   `python bot.py`

## Render
نوع سرویس: Background Worker
Build Command: `pip install -r requirements.txt`
Start Command: `python bot.py`

در Environment Variables مقدار `BOT_TOKEN` و `ADMIN_CHAT_ID` را وارد کنید.
توکن را در فایل‌های GitHub قرار ندهید.
