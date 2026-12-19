"""Thin Bot API client over HTTPS (long-polling, no webhook needed)."""
import logging

import requests

log = logging.getLogger("backup.api")


class BotApi:
    def __init__(self, token: str):
        self.base = f"https://api.telegram.org/bot{token}"
        self.s = requests.Session()

    def call(self, method: str, params: dict | None = None,
             files: dict | None = None, timeout: int = 60) -> dict:
        r = self.s.post(f"{self.base}/{method}", data=params or {},
                        files=files, timeout=timeout)
        data = r.json()
        if not data.get("ok"):
            raise RuntimeError(f"API {method} failed: {data}")
        return data["result"]

    def get_updates(self, offset: int = 0, timeout: int = 50) -> list:
        return self.call("getUpdates", {
            "offset": offset,
            "timeout": timeout,
            "allowed_updates": "business_connection,business_message,"
                               "edited_business_message,"
                               "deleted_business_messages",
        }, timeout=timeout + 10) or []

    def create_topic(self, chat_id: int, name: str) -> int:
        res = self.call("createForumTopic",
                        {"chat_id": chat_id, "name": name})
        return res["message_thread_id"]

    def forward(self, chat_id: int, thread: int, from_chat: int,
                msg_id: int, conn_id: str | None = None) -> int:
        params = {"chat_id": chat_id, "message_thread_id": thread,
                  "from_chat_id": from_chat, "message_id": msg_id}
        if conn_id:
            params["business_connection_id"] = conn_id
        return self.call("forwardMessage", params)["message_id"]

    def msg(self, chat_id: int, thread: int, text: str) -> int:
        return self.call("sendMessage", {
            "chat_id": chat_id, "message_thread_id": thread,
            "text": text})["message_id"]

    def photo(self, chat_id: int, thread: int, file_id: str,
              caption: str = "") -> int:
        return self.call("sendPhoto", {
            "chat_id": chat_id, "message_thread_id": thread,
            "photo": file_id, "caption": caption})["message_id"]

    def video(self, chat_id: int, thread: int, file_id: str,
              caption: str = "") -> int:
        return self.call("sendVideo", {
            "chat_id": chat_id, "message_thread_id": thread,
            "video": file_id, "caption": caption})["message_id"]

    def animation(self, chat_id: int, thread: int, file_id: str,
                  caption: str = "") -> int:
        return self.call("sendAnimation", {
            "chat_id": chat_id, "message_thread_id": thread,
            "animation": file_id, "caption": caption})["message_id"]

    def audio(self, chat_id: int, thread: int, file_id: str,
              caption: str = "") -> int:
        return self.call("sendAudio", {
            "chat_id": chat_id, "message_thread_id": thread,
            "audio": file_id, "caption": caption})["message_id"]

    def voice(self, chat_id: int, thread: int, file_id: str,
              caption: str = "") -> int:
        return self.call("sendVoice", {
            "chat_id": chat_id, "message_thread_id": thread,
            "voice": file_id, "caption": caption})["message_id"]

    def video_note(self, chat_id: int, thread: int, file_id: str) -> int:
        return self.call("sendVideoNote", {
            "chat_id": chat_id, "message_thread_id": thread,
            "video_note": file_id})["message_id"]

    def doc(self, chat_id: int, thread: int, file_id: str,
            caption: str = "") -> int:
        return self.call("sendDocument", {
            "chat_id": chat_id, "message_thread_id": thread,
            "document": file_id, "caption": caption})["message_id"]

    def sticker(self, chat_id: int, thread: int, file_id: str) -> int:
        return self.call("sendSticker", {
            "chat_id": chat_id, "message_thread_id": thread,
            "sticker": file_id})["message_id"]

    def location(self, chat_id: int, thread: int, lat: float,
                 lon: float) -> int:
        return self.call("sendLocation", {
            "chat_id": chat_id, "message_thread_id": thread,
            "latitude": lat, "longitude": lon})["message_id"]

    def contact(self, chat_id: int, thread: int, phone: str,
                first: str, last: str = "") -> int:
        return self.call("sendContact", {
            "chat_id": chat_id, "message_thread_id": thread,
            "phone_number": phone, "first_name": first,
            "last_name": last})["message_id"]

    def file(self, chat_id: int, thread: int, content: bytes,
             filename: str, caption: str = "") -> int:
        return self.call("sendDocument",
                         {"chat_id": chat_id,
                          "message_thread_id": thread,
                          "caption": caption},
                         files={"document": (filename, content)}
                         )["message_id"]

    def get_chat(self, chat_id: int) -> dict:
        return self.call("getChat", {"chat_id": chat_id})

    def get_photos(self, user_id: int) -> dict:
        return self.call("getUserProfilePhotos",
                         {"user_id": user_id, "limit": 1})

    def get_file_bytes(self, file_id: str) -> tuple[bytes, str]:
        info = self.call("getFile", {"file_id": file_id})
        path = info["file_path"]
        url = f"https://api.telegram.org/file/bot{self.base.split('bot')[1]}/{path}"
        r = self.s.get(url, timeout=60)
        r.raise_for_status()
        return r.content, path.rsplit("/", 1)[-1]

    def edit_text(self, chat_id: int, msg_id: int, text: str):
        return self.call("editMessageText", {
            "chat_id": chat_id, "message_id": msg_id, "text": text})

    def edit_caption(self, chat_id: int, msg_id: int, caption: str):
        return self.call("editMessageCaption", {
            "chat_id": chat_id, "message_id": msg_id,
            "caption": caption})
