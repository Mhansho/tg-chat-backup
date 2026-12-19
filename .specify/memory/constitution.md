<!-- Sync Impact Report
Version change: 0.0.0 → 1.0.0
Modified principles: template placeholders → project-specific (I-V)
Added sections: Additional Constraints, Development Workflow
Removed sections: none
Follow-up TODOs: none
-->

# Telegram Backup Constitution

## Core Principles

### I. Business-Bot Safety (NON-NEGOTIABLE)
ربات رسمی با توکن از طریق قابلیت چت‌بات تلگرام به حساب وصل می‌شود و فقط خواندنی و ذخیره‌کننده است. به هیچ هم‌گفتگویی پیام ارسال نمی‌کند و فقط در ابرگروه بایگانی تاپیک می‌سازد و رونوشت می‌نویسد. قطع اتصال یا خطا نباید باعث ارسال پیام تکراری یا ناخواسته شود.

### II. Python + Bot API Stack
پیاده‌سازی فقط با Python و Bot API رسمی تلگرام انجام می‌شود، بدون نشست حساب و بدون کتابخانه سنگین. دریافت رویداد با نظرسنجی بلند و نگاشت گفتگو به تاپیک در SQLite سبک نگه داشته می‌شود.

### III. Secrets Isolation (NON-NEGOTIABLE)
توکن ربات و شناسه گروه بایگانی فقط در فایل محیطی جدا (.env) نگه داشته می‌شود. این فایل هرگز کامیت نمی‌شود و در لاگ چاپ نمی‌شود.

### IV. Minimal Diff و Simplicity
حداقل تغییر، حداقل کد، بدون قابلیت اضافه. هر گفتگوی خصوصی دقیقاً یک تاپیک دارد؛ نام تاپیک از نام نمایشی فرد ساخته می‌شود و تاپیک تکراری ساخته نمی‌شود.

### V. Observability
لاگ ساختاریافته برای اتصال، ساخت تاپیک، رونوشت موفق/ناموفق و خطاها الزامی است. هر رونوشت باید قابل ردیابی به پیام مبدا باشد.

## Additional Constraints

پایتون 3.11+، Telethon نسخه پایدار. گروه مقصد حتماً ابرگروه با تاپیک‌های فعال است. پشتیبانی از متن، عکس، ویدیو، صدا، فایل و استیکر؛ ویرایش و حذف پیام در تاپیک مشخص شود. پیام‌های رفت و برگشت هر دو ذخیره شوند.

## Development Workflow

ترتیب الزامی: constitution → specify → clarify → plan → tasks → implement. هر مرحله با تایید کاربر به مرحله بعد می‌رود. کیفیت spec قبل از plan بررسی می‌شود.

## Governance

این قانون بر همه تصمیم‌های فنی ارجح است. اصلاح آن نیاز به ثبت نسخه و تاریخ دارد. نسخه‌دهی معنایی: MAJOR برای حذف/بازتعریف اصول، MINOR برای اصل جدید، PATCH برای اصلاح متن. هر PR و بازبینی باید انطباق با اصول I و III را تایید کند.

**Version**: 1.0.0 | **Ratified**: 2026-10-03 | **Last Amended**: 2026-10-03
