"""Copy business messages into archive topics, tagged with sender name."""
import logging

from .topics import get_or_create_topic

log = logging.getLogger("backup.fwd")


def sender_name(msg: dict) -> str:
    frm = msg.get("from", {}) or {}
    name = " ".join(p for p in
                    [frm.get("first_name", ""),
                     frm.get("last_name", "")] if p).strip()
    if name:
        return name
    if frm.get("username"):
        return "@" + frm.get("username")
    return "ناشناس"


def biggest(photos: list) -> dict:
    return max(photos, key=lambda p: p.get("file_size", 0))


def copy_one(api, archive: int, topic: int, msg: dict) -> int | None:
    """Re-post with 'از <نام>' header line, original content untouched."""
    tag = f"از {sender_name(msg)}"
    cap0 = msg.get("caption") or ""
    cap = f"{tag}\n{cap0}" if cap0 else tag
    if "text" in msg and "photo" not in msg:
        return api.msg(archive, topic, f"{tag}\n{msg.get('text', '')}")
    if "photo" in msg:
        return api.photo(archive, topic,
                         biggest(msg["photo"])["file_id"], cap)
    if "video" in msg:
        return api.video(archive, topic,
                         msg["video"]["file_id"], cap)
    if "animation" in msg:
        return api.animation(archive, topic,
                             msg["animation"]["file_id"], cap)
    if "audio" in msg:
        return api.audio(archive, topic,
                         msg["audio"]["file_id"], cap)
    if "voice" in msg:
        return api.voice(archive, topic,
                         msg["voice"]["file_id"], cap)
    if "video_note" in msg:
        mid = api.video_note(archive, topic,
                             msg["video_note"]["file_id"])
        api.msg(archive, topic, tag)
        return mid
    if "document" in msg:
        return api.doc(archive, topic,
                       msg["document"]["file_id"], cap)
    if "sticker" in msg:
        mid = api.sticker(archive, topic,
                          msg["sticker"]["file_id"])
        api.msg(archive, topic,
                f"{tag}\nاستیکر: "
                f"{msg['sticker'].get('emoji', '')}")
        return mid
    if "location" in msg:
        loc = msg["location"]
        mid = api.location(archive, topic,
                           loc["latitude"], loc["longitude"])
        api.msg(archive, topic, tag)
        return mid
    if "contact" in msg:
        c = msg["contact"]
        mid = api.contact(archive, topic, c["phone_number"],
                          c.get("first_name", ""),
                          c.get("last_name", ""))
        api.msg(archive, topic, tag)
        return mid
    if "poll" in msg:
        q = msg["poll"].get("question", "")
        return api.msg(archive, topic, f"{tag}\nنظرسنجی: {q}")
    return api.msg(archive, topic, f"{tag}\n(نوع پشتیبانی‌نشده)")


def handle_business_message(api, store, archive: int, msg: dict):
    chat_id = msg["chat"]["id"]
    topic = get_or_create_topic(api, store, archive, chat_id)
    if topic is None:
        return
    try:
        new_id = copy_one(api, archive, topic, msg)
        if new_id:
            store.save_message(chat_id, msg["message_id"], new_id)
        log.info("copied chat=%s msg=%s topic=%s",
                 chat_id, msg["message_id"], topic)
    except Exception as e:
        log.error("copy-failed chat=%s msg=%s err=%s",
                  chat_id, msg.get("message_id"), e)


def handle_edited(api, store, archive: int, msg: dict):
    chat_id = msg["chat"]["id"]
    arch_id = store.get_archive_msg(chat_id, msg["message_id"])
    if not arch_id:
        return
    try:
        new_text = (msg.get("text") or msg.get("caption") or "") \
            + "\n\n✏️ ویرایش شد"
        if "photo" in msg or "video" in msg or "document" in msg \
                or "animation" in msg or "audio" in msg \
                or "voice" in msg:
            api.edit_caption(archive, arch_id, new_text)
        else:
            api.edit_text(archive, arch_id, new_text)
        log.info("edit-marked chat=%s msg=%s", chat_id,
                 msg["message_id"])
    except Exception as e:
        log.error("edit-failed chat=%s msg=%s err=%s", chat_id,
                  msg.get("message_id"), e)


def handle_deleted(api, store, archive: int, payload: dict):
    chat = payload.get("chat", {})
    chat_id = chat.get("id")
    for mid in payload.get("message_ids", []):
        arch_id = store.get_archive_msg(chat_id, mid) if chat_id else None
        anchor = arch_id
        if not anchor:
            row = store.get_topic(chat_id) if chat_id else None
            anchor = row["topic_id"] if row else None
            if not anchor:
                continue
        try:
            api.msg(archive, anchor, "🗑 یک پیام حذف شد")
            log.info("delete-marked chat=%s msg=%s", chat_id, mid)
        except Exception as e:
            log.error("delete-failed chat=%s msg=%s err=%s",
                      chat_id, mid, e)
