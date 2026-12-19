# Research: Telegram Chat Backup

**Date**: 2026-10-03
**Feature**: specs/001-telegram-chat-backup/spec.md

## Decision 1: یوزربات Telethon به‌جای Bot API

- **Decision**: اتصال با نشست حساب شخصی از طریق Telethon (MTProto)؛ نه Bot API.
- **Rationale**: ربات معمولی به چت‌های خصوصی هیچ دسترسی ندارد؛ فقط یوزرباتِ واردشده با حساب خود کاربر می‌تواند پیام‌های خصوصی را بخواند.
- **Alternatives considered**: Bot API (رد شد: بدون دسترسی به PV)، کتابخانه Pyrogram (رد شد: Telethon برای رویدادهای ویرایش/حذف و API خام انجمن مستندتر و سبک‌تر است).

## Decision 2: فوروارد مستقیم با top_msg_id

- **Decision**: رونوشت با `messages.ForwardMessagesRequest` و پارامتر `top_msg_id` برابر شناسه تاپیک؛ رسانه دوباره دانلود/آپلود نمی‌شود.
- **Rationale**: حفظ کیفیت اصلی، مصرف کم پهنای باند و حافظه، سرعت زیر یک دقیقه.
- **Alternatives considered**: دانلود و ارسال مجدد (رد شد: کند، پرمصرف، افت احتمالی کیفیت).

## Decision 3: مدیریت تاپیک‌های انجمن

- **Decision**: ساخت با `channels.CreateForumTopicRequest`، فهرست با `channels.GetForumTopicsRequest`، و کش محلی نگاشت در SQLite.
- **Rationale**: ساخت تاپیک تکراری ممنوع است؛ کش محلی جلوی فراخوانی اضافه می‌گیرد و بعد از ری‌استارت لازم نیست دوباره فهرست گرفته شود.
- **Alternatives considered**: فقط حافظه RAM (رد شد: بعد از ری‌استارت تاپیک تکراری می‌ساخت).

## Decision 4: SQLite برای نگاشت، بدون ذخیره محتوا

- **Decision**: دو جدول `topics(chat_id → topic_id)` و `messages(chat_id, orig_msg_id → archive_msg_id)`؛ محتوای پیام در دیتابیس ذخیره نمی‌شود.
- **Rationale**: برای ثبت ویرایش/حذف باید پیام بایگانی متناظر پیدا شود؛ محتوا همان تلگرام است و کپی اضافه لازم نیست.
- **Alternatives considered**: فایل JSON (رد شد: با صدها گفتگو کند و ناامن در نوشتن همزمان).

## Decision 5: رویدادهای Telethon

- **Decision**: سه هندلر `NewMessage` (فیلتر `is_private`، شامل رفت و برگشت)، `MessageEdited`، `MessageDeleted`.
- **Rationale**: هر سه سناریوی spec (رونوشت، ویرایش، حذف) را پوشش می‌دهد؛ فیلتر `is_private` گروه‌ها و کانال‌ها را خارج می‌کند.
- **Alternatives considered**: پولینگ دوره‌ای تاریخچه (رد شد: تاخیر و مصرف بیشتر).

## Decision 6: رازها در ‎.env

- **Decision**: `API_ID`، `API_HASH`، `ARCHIVE_GROUP`، `SESSION_NAME` فقط از ‎.env؛ فایل نمونه ‎.env.example بدون مقدار واقعی؛ ‎.env و ‎*.session در gitignore.
- **Rationale**: الزام قانون III؛ جلوگیری از لو رفتن نشست.
