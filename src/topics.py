"""Topic management: unique names, get-or-create, identity header."""
import logging

log = logging.getLogger("backup.topics")

MAX_TITLE = 90


def display_of(user: dict) -> str:
    name = " ".join(p for p in
                    [user.get("first_name", ""), user.get("last_name", "")]
                    if p).strip()
    if name:
        return name
    if user.get("username"):
        return "@" + user["username"]
    return ""


def build_topic_name(display_name: str, username: str | None,
                     chat_id: int, existing: set) -> str:
    """Unique, non-empty topic title. Pure function (no network)."""
    base = (display_name or "").strip() or (f"@{username}" if username else "")
    base = base or str(chat_id)
    base = base[:MAX_TITLE]
    if base not in existing:
        return base
    if username and f"{base} @{username}" not in existing:
        return f"{base} @{username}"[:MAX_TITLE]
    suffixed = f"{base} {chat_id}"
    if suffixed not in existing:
        return suffixed[:MAX_TITLE]
    i = 2
    while f"{suffixed} ({i})" in existing:
        i += 1
    return f"{suffixed} ({i})"[:MAX_TITLE]


def build_identity_text(display_name: str, username: str | None,
                        chat_id: int, bio: str | None) -> str:
    """Identity card: first message of every new topic. Pure function."""
    lines = ["👤 شناسنامه گفتگو", f"نام: {display_name or '—'}"]
    lines.append(f"آیدی: @{username}" if username else "آیدی: —")
    lines.append(f"شناسه عددی: `{chat_id}`")
    lines.append(f"بیو: {bio}" if bio else "بیو: —")
    return "\n".join(lines)


def send_identity_header(api, store, archive: int, chat_id: int,
                         user: dict, bio: str | None) -> int | None:
    """Create topic + post identity card. Returns archive msg id or None."""
    display = display_of(user)
    username = user.get("username")
    title = build_topic_name(display, username, chat_id,
                             store.topic_titles())
    try:
        topic_id = api.create_topic(archive, title)
    except Exception as e:
        log.error("topic-create-failed chat=%s err=%s", chat_id, e)
        return None
    store.save_topic(chat_id, topic_id, title)
    log.info("topic-created chat=%s topic=%s title=%s",
             chat_id, topic_id, title)

    text = build_identity_text(display, username, chat_id, bio)
    try:
        photos = api.get_photos(chat_id)
        total = photos.get("total_count", 0)
        if total:
            fid = photos["photos"][0][-1]["file_id"]
            content, fname = api.get_file_bytes(fid)
            return api.file(archive, topic_id, content, fname, text)
    except Exception as e:
        log.warning("photo-unavailable chat=%s err=%s", chat_id, e)
    try:
        return api.msg(archive, topic_id, text)
    except Exception as e:
        log.error("identity-failed chat=%s err=%s", chat_id, e)
        return None


def get_or_create_topic(api, store, archive: int, chat_id: int) -> int | None:
    """Return topic_id, creating topic + identity header on first sight."""
    cached = store.get_topic(chat_id)
    if cached:
        return cached["topic_id"]
    try:
        chat = api.get_chat(chat_id)
    except Exception as e:
        log.error("get-chat-failed chat=%s err=%s", chat_id, e)
        return None
    bio = chat.get("bio")
    if send_identity_header(api, store, archive, chat_id, chat, bio) is None:
        return None
    row = store.get_topic(chat_id)
    return row["topic_id"] if row else None
