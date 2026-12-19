# Implementation Plan: Telegram Chat Backup

**Branch**: `001-telegram-chat-backup` | **Date**: 2026-10-03 | **Spec**: specs/001-telegram-chat-backup/spec.md

**Input**: Feature specification from `/specs/001-telegram-chat-backup/spec.md`

## Summary

رونوشت خودکار همه پیام‌های رفت و برگشت گفتگوهای خصوصی حساب شخصی به تاپیک هم‌نام هر فرد در یک ابرگروه بایگانی. رویکرد فنی: یوزربات Telethon با نشست حساب شخصی، ساخت تاپیک انجمن با API رسمی، فوروارد مستقیم پیام (بدون دانلود مجدد رسانه)، و نگاشت گفتگو به تاپیک در SQLite محلی.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: Telethon (نسخه پایدار)، python-dotenv

**Storage**: SQLite محلی (فقط نگاشت شناسه‌ها، نه محتوای پیام)

**Testing**: pytest، سناریوهای دستی quickstart (اتصال واقعی نیاز به نشست دارد)

**Target Platform**: Linux server (همین VPS)، اجرای دائمی با systemd

**Project Type**: single project (سرویس بک‌گراند)

**Performance Goals**: رونوشت هر پیام جدید در کمتر از یک دقیقه؛ پشتیبانی از ۱۰۰+ گفتگوی فعال

**Constraints**: بدون ارسال پیام به هم‌گفتگو؛ نشست و کلیدها فقط در ‎.env؛ حافظه کم، بدون دانلود اضافه رسانه

**Scale/Scope**: یک کاربر (صاحب حساب)، یک گروه بایگانی، صدها تاپیک

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] I. Userbot Safety: فقط خواندن و رونوشت؛ هیچ ارسالی به هم‌گفتگو؛ خطا باعث پیام تکراری نمی‌شود (شناسه‌نگاشت + idempotency).
- [x] II. Python + Telethon: بدون وابستگی اضافه؛ SQLite stdlib و dotenv حداقلی.
- [x] III. Secrets Isolation: ‎.env جدا، gitignore، بدون چاپ در لاگ.
- [x] IV. Minimal Diff: یک تاپیک برای هر گفتگو، بدون قابلیت اضافه.
- [x] V. Observability: لاگ ساختاریافته اتصال/تاپیک/رونوشت/خطا با ارجاع به پیام مبدا.

## Project Structure

### Documentation (this feature)

```text
specs/001-telegram-chat-backup/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output
```

### Source Code (repository root)

```text
src/
├── main.py        # ورود، اتصال، ثبت هندلرها، حلقه اصلی
├── config.py      # خواندن ‎.env و اعتبارسنجی
├── topics.py      # ساخت/یافتن تاپیک، نام یکتا
├── forwarder.py   # رونوشت پیام، ویرایش، حذف
└── store.py       # SQLite نگاشت گفتگو→تاپیک و پیام→پیام

tests/
└── test_topics.py # نام‌سازی یکتا و منطق نگاشت (بدون شبکه)

.env.example        # قالب متغیرها (بدون مقدار واقعی)
requirements.txt
.gitignore
```

**Structure Decision**: Single project ساده؛ سرویس بک‌گراند بدون فرانت‌اند. منطق شبکه (Telethon) از منطق خالص (نام تاپیک، نگاشت) جداست تا بدون شبکه تست شود.

## Complexity Tracking

بدون تخلف؛ جدول لازم نیست.
