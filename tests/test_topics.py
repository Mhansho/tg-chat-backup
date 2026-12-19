from src.forwarder import copy_one, sender_name
from src.topics import (build_identity_text, build_topic_name, display_of)


def test_unique_base_name():
    assert build_topic_name("Ali", "ali", 1, set()) == "Ali"


def test_duplicate_name_gets_username():
    assert build_topic_name("Ali", "ali2", 2, {"Ali"}) == "Ali @ali2"


def test_duplicate_name_no_username_gets_id():
    assert build_topic_name("Ali", None, 99, {"Ali"}) == "Ali 99"


def test_empty_name_falls_back():
    assert build_topic_name("", "ali", 7, set()) == "@ali"
    assert build_topic_name("", None, 7, set()) == "7"


def test_triple_collision_numbered():
    existing = {"Ali", "Ali @ali", "Ali 5"}
    assert build_topic_name("Ali", "ali", 5, existing) == "Ali 5 (2)"


def test_identity_full():
    t = build_identity_text("Ali R", "ali", 123, "hello")
    assert "@ali" in t and "123" in t and "Ali R" in t and "hello" in t


def test_identity_missing_fields():
    t = build_identity_text("", None, 123, None)
    assert "—" in t and "123" in t


def test_display_of_prefers_full_name():
    u = {"first_name": "Ali", "last_name": "R", "username": "ali"}
    assert display_of(u) == "Ali R"


def test_display_of_falls_back_username():
    assert display_of({"username": "ali"}) == "@ali"


def test_display_of_empty():
    assert display_of({}) == ""


def test_sender_name_full():
    assert sender_name(
        {"from": {"first_name": "Ali", "last_name": "R"}}) == "Ali R"


def test_sender_name_username():
    assert sender_name({"from": {"username": "ali"}}) == "@ali"


def test_sender_name_unknown():
    assert sender_name({}) == "ناشناس"


class FakeApi:
    def __init__(self):
        self.calls = []

    def msg(self, chat, thread, text):
        self.calls.append(("msg", text))
        return 101


def test_copy_text_has_sender_header():
    api = FakeApi()
    mid = copy_one(api, -100, 5,
                   {"message_id": 1, "chat": {"id": 7},
                    "from": {"first_name": "Ali"},
                    "text": "salam"})
    assert mid == 101
    assert api.calls[0][1] == "از Ali\nsalam"


class FakeMediaApi(FakeApi):
    def photo(self, chat, thread, fid, cap=""):
        self.calls.append(("photo", fid, cap))
        return 202

    def sticker(self, chat, thread, fid):
        self.calls.append(("sticker", fid))
        return 203


def test_copy_photo_caption_gets_header():
    api = FakeMediaApi()
    mid = copy_one(api, -100, 5,
                   {"message_id": 2, "chat": {"id": 7},
                    "from": {"first_name": "Ali"},
                    "photo": [{"file_id": "s", "file_size": 1},
                              {"file_id": "big", "file_size": 9}],
                    "caption": "ax"})
    assert mid == 202
    assert api.calls[0][1] == "big"
    assert api.calls[0][2] == "از Ali\nax"


def test_copy_unknown_type_has_header():
    api = FakeApi()
    mid = copy_one(api, -100, 5,
                   {"message_id": 3, "chat": {"id": 7},
                    "from": {"username": "ali"},
                    "dice": {"value": 5}})
    assert mid == 101
    assert api.calls[0][1].startswith("از @ali")
