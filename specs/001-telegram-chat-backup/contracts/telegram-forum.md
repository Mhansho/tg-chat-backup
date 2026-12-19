# Contract: Telegram Forum API Usage

**Date**: 2026-10-03

یوزربات فقط از این متدهای MTProto (از طریق Telethon) استفاده می‌کند؛ هیچ متد ارسال‌کننده به PV استفاده نمی‌شود.

## Outbound (خواندن/نوشتن مجاز فقط در گروه بایگانی)

- `messages.CreateForumTopicRequest(peer, title)` → ساخت تاپیک، خروجی شامل top-message id.
- `messages.GetForumTopicsRequest(peer, ...)` → فهرست تاپیک‌های موجود (جلوگیری از تکرار).
- `messages.ForwardMessagesRequest(to_peer, id, from_peer, top_msg_id)` → رونوشت پیام اصلی به تاپیک با همان رسانه.
- `messages.SendMessage(to_peer, message, reply_to=top_msg_id)` → فقط یادداشت‌های سیستمی (ویرایش/حذف) داخل تاپیک.
- `messages.EditMessage(peer, id, message)` → به‌روزرسانی متن رونوشت هنگام ویرایش.

## Inbound (رویدادها، فقط گفتگوی خصوصی)

- `NewMessage(is_private)` → متن و رسانه، رفت و برگشت.
- `MessageEdited(is_private)` → ثبت علامت ویرایش.
- `MessageDeleted(is_private)` → ثبت یادداشت حذف.

## Env Contract (‎.env)

| Key | Format | Example |
|-----|--------|---------|
| API_ID | int | 123456 |
| API_HASH | hex string | 0123456789abcdef... |
| ARCHIVE_GROUP | int (‎-100...) یا یوزرنیم | -1001234567890 |
| SESSION_NAME | string | backup_session |
