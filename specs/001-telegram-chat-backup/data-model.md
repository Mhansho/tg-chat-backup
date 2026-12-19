# Data Model: Telegram Chat Backup

**Date**: 2026-10-03
**Feature**: specs/001-telegram-chat-backup/spec.md

## Entities

### Dialog (گفتگو — فقط خواندنی، از تلگرام)

- `chat_id` (int): شناسه یکتای کاربر طرف گفتگو (از رویداد).
- `display_name` (string): نام نمایشی (نام + نام خانوادگی یا یوزرنیم).
- رابطه: هر Dialog دقیقاً یک Topic دارد.

### Topic (تاپیک بایگانی — جدول `topics`)

- `chat_id` (INTEGER PRIMARY KEY): کلید پیوند به گفتگو.
- `topic_id` (INTEGER NOT NULL): شناسه top-message تاپیک در گروه بایگانی.
- `name` (TEXT): نام نهایی تاپیک (یکتا شده).
- قانون: `chat_id` یکتاست؛ درج تکراری نادیده گرفته می‌شود.

### MessageMapping (نگاشت پیام — جدول `messages`)

- `chat_id` (INTEGER)، `orig_msg_id` (INTEGER): کلید مرکب پیام اصلی.
- `archive_msg_id` (INTEGER NOT NULL): پیام متناظر در تاپیک.
- استفاده: یافتن پیام بایگانی هنگام ویرایش/حذف نسخه اصلی.

## Validation Rules

- نام تاپیک خالی یا تکراری پذیرفته نیست؛ نام‌ساز باید همیشه رشته غیرخالی یکتا بدهد (پسوند شمارنده در تکرار).
- `ARCHIVE_GROUP` باید ابرگروه با تاپیک فعال باشد؛ در شروع برنامه اعتبارسنجی می‌شود.
- هیچ محتوای پیامی در SQLite ذخیره نمی‌شود.

## State Transitions

- گفتگوی جدید → تاپیک ساخته شد → نگاشت ثبت شد → پیام‌های بعدی مستقیم فوروارد.
- قطع اتصال → اتصال مجدد خودکار Telethon → ادامه از پیام‌های جدید (جاافتاده‌های حین قطعی کوتاه با `catch_up` اختیاری فاز بعد).
