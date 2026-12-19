# Tasks: Telegram Chat Backup

**Input**: Design documents from `/specs/001-telegram-chat-backup/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/
**Tests**: واحد برای منطق خالص (نام تاپیک، نگاشت)؛ بقیه با quickstart دستی.
**Organization**: گروه‌بندی بر اساس داستان کاربر برای تحویل مستقل.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: قابل اجرای موازی (فایل‌های متفاوت، بدون وابستگی)
- **[Story]**: نگاشت به داستان کاربر (US1، US2، US3)

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: ساختار پروژه و وابستگی‌ها

- [x] T001 Create project structure (src/, tests/, .env.example) per plan.md
- [x] T002 Write requirements.txt (telethon, python-dotenv, pytest) in requirements.txt
- [x] T003 [P] Write .env.example with API_ID, API_HASH, ARCHIVE_GROUP, SESSION_NAME in .env.example
- [x] T004 [P] Write .gitignore covering .env, *.session, __pycache__, .venv in .gitignore

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: زیرساخت مشترکی که همه داستان‌ها به آن نیاز دارند

**⚠️ CRITICAL**: تا این فاز کامل نشود هیچ داستان کاری شروع نمی‌شود

- [x] T005 Implement config loader with validation in src/config.py
- [x] T006 [P] Implement SQLite store (topics + messages tables) in src/store.py
- [x] T007 [P] Implement topic-naming helper (unique, non-empty, RTL-safe) in src/topics.py
- [x] T008 Implement Telethon client connect + archive-group validation in src/main.py
- [x] T009 Unit tests for naming + store mapping in tests/test_topics.py

**Checkpoint**: اتصال به حساب برقرار، گروه بایگانی معتبر، تست‌های واحد سبز

---

## Phase 3: User Story 1 - رونوشت خودکار پیام جدید (Priority: P1) 🎯 MVP

**Goal**: هر پیام رفت/برگشت خصوصی همان لحظه در تاپیک همان فرد رونوشت شود

**Independent Test**: پیام متنی و عکس به/از یک نفر → تاپیک ساخته شده و هر دو پیام آنجاست؛ بدون ارسال به هم‌گفتگو

- [x] T010 [US1] Implement topic get-or-create with identity header (username, numeric id, name, bio, profile photo as first message) in src/topics.py
- [x] T011 [US1] Implement NewMessage private handler with ForwardMessages to topic in src/forwarder.py
- [x] T012 [US1] Record message mapping (orig → archive) in src/forwarder.py (depends on T010, T011)
- [x] T013 [US1] Wire handlers + --list-dialogs flag in src/main.py
- [x] T014 [US1] Add structured logging for connect/topic/forward/error in src/main.py

**Checkpoint**: داستان ۱ به‌تنهایی کار می‌کند و با quickstart قدم ۱ تا ۲ تایید می‌شود

---

## Phase 4: User Story 2 - پیدا کردن تاریخچه هر فرد (Priority: P2)

**Goal**: جستجوی نام فرد → تاپیکش با تاریخچه مرتب

**Independent Test**: سه نفر مختلف → هر سه تاپیک با نام یکتا و تاریخچه مرتب قابل جستجو

- [x] T015 [P] [US2] Sync existing forum topics into store on startup in src/topics.py
- [x] T016 [US2] Handle duplicate/empty display names (username or numeric id suffix) in src/topics.py

**Checkpoint**: داستان ۱ و ۲ هر دو مستقل کار می‌کنند

---

## Phase 5: User Story 3 - مشخص بودن ویرایش و حذف (Priority: P3)

**Goal**: ویرایش و حذف پیام اصلی در تاپیک مشخص باشد

**Independent Test**: یک ویرایش و یک حذف → علامت ✏️ و یادداشت 🗑 در تاپیک

- [x] T017 [US3] Implement MessageEdited handler (edit archive copy + ✏️ mark) in src/forwarder.py
- [x] T018 [US3] Implement MessageDeleted handler (🗑 note via mapping lookup) in src/forwarder.py

**Checkpoint**: هر سه داستان مستقل کار می‌کنند

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: پایداری اجرای دائمی

- [x] T019 Write README with setup/run/validate steps in README.md
- [x] T020 [P] Add auto-reconnect + error backoff for private handlers in src/main.py
- [x] T021 Run quickstart.md validation end-to-end (steps 1-5)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: بدون وابستگی — شروع فوری
- **Foundational (Phase 2)**: وابسته به Setup — مسدودکننده همه داستان‌ها
- **User Stories (Phase 3+)**: همه وابسته به Foundational؛ سپس به ترتیب P1 → P2 → P3
- **Polish (Phase 6)**: وابسته به هر سه داستان

### Within Each User Story

- نگاشت/تاپیک قبل از فوروارد؛ فوروارد قبل از ثبت نگاشت پیام
- تست واحد (T009) قبل از T010

### Parallel Opportunities

- T003، T004 موازی؛ T006، T007 موازی؛ T015، T016 موازی؛ T019، T020 موازی

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. فاز ۱ و ۲ → زیرساخت آماده
2. فاز ۳ → رونوشت خودکار
3. **توقف و اعتبارسنجی**: quickstart قدم ۱ و ۲

### Incremental Delivery

1. Setup + Foundational → آماده
2. US1 → تست مستقل (MVP)
3. US2 → نام یکتا و همگام‌سازی
4. US3 → ویرایش و حذف

---

## Notes

- هیچ کاری به PV پیام نمی‌فرستد؛ فقط خواندن و نوشتن در گروه بایگانی.
- هیچ محتوای پیامی در SQLite ذخیره نمی‌شود؛ فقط شناسه‌ها.
