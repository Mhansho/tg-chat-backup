# Quickstart: Telegram Chat Backup

**Date**: 2026-10-03

## Prerequisites

1. ابرگروه بایگانی با تاپیک‌های فعال (در تنظیمات گروه: Topics روشن).
2. `API_ID` و `API_HASH` از https://my.telegram.org.
3. پایتون 3.11+ روی سرور.

## Setup

```bash
cd ~/telegram-backup
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# مقادیر API_ID ،API_HASH ،ARCHIVE_GROUP را در .env بنویس
```

## Run

```bash
# اولین اجرا: ورود با شماره + کد تایید (نشست ذخیره می‌شود)
python -m src.main

# دیدن شناسه گفتگوها برای عیب‌یابی
python -m src.main --list-dialogs
```

## Validate

1. از یک حساب دیگر به خودت پیام بده (متن + یک عکس).
2. در گروه بایگانی تاپیک هم‌نام آن فرد ساخته شده و هر دو پیام آنجاست.
3. یک پیام را ویرایش کن → در تاپیک علامت ✏️ ثبت می‌شود.
4. یک پیام را حذف کن → در تاپیک یادداشت 🗑 ثبت می‌شود.
5. برنامه را ری‌استارت کن و پیام بده → تاپیک تکراری ساخته نمی‌شود.

## Expected Outcomes

- تاخیر رونوشت زیر یک دقیقه.
- به‌ازای هر فرد دقیقاً یک تاپیک.
- هیچ پیامی به هم‌گفتگو ارسال نمی‌شود.
