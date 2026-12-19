"""Entry point: long-poll business updates, copy into archive forum."""
import argparse
import logging
import sys
import time

from .api import BotApi
from .config import load_config
from .forwarder import handle_business_message, handle_deleted, handle_edited
from .store import Store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s")
log = logging.getLogger("backup")


def check_setup(api: BotApi, archive: int):
    me = api.call("getMe")
    log.info("bot=@%s id=%s", me.get("username"), me.get("id"))
    chat = api.call("getChat", {"chat_id": archive})
    log.info("archive=%s type=%s forum=%s",
             chat.get("title"), chat.get("type"),
             chat.get("is_forum"))
    if not chat.get("is_forum"):
        log.error("ARCHIVE_GROUP must be a forum supergroup "
                  "(Topics ON)")
        return False
    try:
        member = api.call("getChatMember", {
            "chat_id": archive, "user_id": me["id"]})
        log.info("bot-status-in-archive=%s",
                 member.get("status"))
    except Exception as e:
        log.warning("member-check: %s", e)
    return True


def run_loop(api: BotApi, store: Store, archive: int, timeout: int):
    offset = 0
    log.info("polling business updates...")
    while True:
        try:
            updates = api.get_updates(offset, timeout)
        except Exception as e:
            # 409 = رقیب دیگر هم getUpdates می‌زند؛ کمی صبر و ادامه
            log.error("poll-failed: %s", e)
            time.sleep(5)
            continue
        for upd in updates:
            offset = max(offset, upd["update_id"] + 1)
            try:
                if "business_connection" in upd:
                    c = upd["business_connection"]
                    store.save_connection(c["user_chat_id"],
                                          c["id"])
                    log.info("business-connected owner=%s enabled=%s",
                             c.get("user_chat_id"),
                             c.get("is_enabled"))
                elif "business_message" in upd:
                    handle_business_message(
                        api, store, archive,
                        upd["business_message"])
                elif "edited_business_message" in upd:
                    handle_edited(api, store, archive,
                                  upd["edited_business_message"])
                elif "deleted_business_messages" in upd:
                    handle_deleted(api, store, archive,
                                   upd["deleted_business_messages"])
            except Exception as e:
                log.error("update-failed %s: %s",
                          upd.get("update_id"), e)


def main():
    p = argparse.ArgumentParser(
        description="Business-bot PV backup to forum")
    p.add_argument("--check", action="store_true",
                   help="verify token + archive group, then exit")
    args = p.parse_args()

    try:
        cfg = load_config()
    except ValueError as e:
        print(e, file=sys.stderr)
        sys.exit(2)

    store = Store("backup.db")
    api = BotApi(cfg.bot_token)

    ok = check_setup(api, cfg.archive_group)
    if args.check:
        sys.exit(0 if ok else 1)
    if not ok:
        sys.exit(1)
    run_loop(api, store, cfg.archive_group, cfg.poll_timeout)


if __name__ == "__main__":
    main()
