# Online Examination System — Hardened Implementation Plan

## Goal Description
Add a secure, accurate, and trustworthy **Online Examination System** to **GRADEX (Copy Checker System)** integrated with the existing FastAPI backend, PostgreSQL database, authentication system, and AI semantic/NLI grading engine.

Teachers can create online exams with both **Subjective** (AI-graded via `all-MiniLM-L6-v2` + DistilBERT MNLI) and **MCQ** (instant exact-match) questions—either through a **manual web form builder** or via a **2-step `.docx` Model Paper import (Parse → Preview & Edit → Save)**.

Exams support **two clear student access modes**:
1. **Planned Students Only (`access_mode = "restricted"`):** The teacher selects already-registered students directly from a searchable registered-students list and assigns them to the exam. Guest access and all other unregistered/unassigned users are strictly blocked server-side, and the teacher sees full attendance (`Not Joined` / `In Progress` / `Locked` / `Graded`).
2. **Open Access (`access_mode = "open"`):** When no planned student roster is defined, students can join via the shareable exam link/code (as guests with Name + Roll Number or logged-in accounts), and the teacher sees a live **Joined Students** list showing every student's Name, Roll Number, and status.

Both modes are protected by **Fullscreen Immersive Mode** and **Server-Enforced Exam Locking with Teacher Unlock**.

---

## System Architecture & Flow

```mermaid
flowchart TD
    T["Teacher (role=teacher)"] --> C1["Manual Question Builder (MCQ + Subjective)"]
    T --> C2["Import .docx -> Preview & Edit -> Confirm"]
    C1 --> MODE{"Exam Access Mode?"}
    C2 --> MODE

    MODE -- "Restricted (Planned Students)" --> ROSTER["Select Registered Students -> ExamAllowedStudent (Guest & Others Blocked)"]
    MODE -- "Open (Not Predefined)" --> CODE["Generate exam_code & /exam/join/{code} (Guest + Logged-in Allowed)"]
    ROSTER --> EX["Exam Published (questions locked)"]
    CODE --> EX

    S["Student"] --> AUTHCHK{"access_mode == restricted?"}
    AUTHCHK -- Yes --> VERIFY["Require Login + Check ExamAllowedStudent (401/403 if unauthorized)"]
    AUTHCHK -- No --> JOIN["Enter Name + Roll No (or Logged-in) + Accept Proctoring Rules"]
    VERIFY --> JOIN

    JOIN --> ATT["Create ExamAttempt + Set HttpOnly cookie + Enter Fullscreen"]
    ATT --> TAKE["Immersive Exam UI (Timer, Auto-save, Back-button trap, Fullscreen)"]

    TAKE -- "Tab switch / Home / App switch / Fullscreen exit" --> LOCK["Server Locks Attempt (status=locked, 423 Locked, questions hidden)"]
    LOCK -- "Teacher clicks Unlock (+ optional extra mins)" --> TAKE

    TAKE --> SUB["Submit (Manual / Auto-submit / Lazy expire finalizer)"]
    SUB --> BG["BackgroundTasks + Row Lock (submitted -> grading -> graded)"]
    BG --> MCQ["MCQ -> Exact Normalized Match"]
    BG --> SUBJ["Subjective -> Hardened Semantic + NLI Scorer + Needs Review flag"]
    MCQ --> SAVE["Persist ExamAnswer marks + ExamAttempt total_marks & receipt_code"]
    SUBJ --> SAVE

    SAVE --> REL{"instant_result OR results_published?"}
    REL -- Yes --> SRES["Student views score & breakdown (Cookie / Account / Receipt Lookup)"]
    REL -- No --> WAIT["Confirmation + Receipt Code (Pending teacher release)"]
    T --> REV["Teacher views Planned Roster or Joined Students (Name & Roll No), unlocks Locked exams, overrides marks, publishes results"]
```

---

## Browser & Mobile OS Security Reality (Important Transparency)

> [!CAUTION]
> **What a Web App CAN vs. CANNOT Physically Lock on Phones & Desktops:**
> Because GRADEX runs inside a standard web browser (Chrome/Safari/Edge), mobile and desktop operating systems enforce strict sandbox boundaries so malicious websites cannot trap users' devices:
> * **What we WILL enforce cleanly:**
>   1. **Hide phone bottom navigation bar & browser tab bar (Android Chrome/Edge/Firefox + Desktop):** Using `document.documentElement.requestFullscreen({ navigationUI: "hide" })` plus a dedicated distraction-free exam UI with zero app menus/navbars.
>   2. **Trap Back button & Close/Reload:** `history.pushState` + `popstate` intercepts the browser/phone Back button and shows a strict alert modal warning that exiting will lock the exam; `beforeunload` warns on reload/close.
>   3. **Instant Server-Side Exam Lock on Escape:** The instant a student leaves the tab, presses the phone **Home** button, switches apps, opens the tab switcher, or exits Fullscreen (`visibilitychange`, `pagehide`, `fullscreenchange`), the client immediately fires a `sendBeacon`/`keepalive` violation to the server. The server sets `status = "locked"`, hides all questions, and returns `423 Locked` on save/submit/reload — **only the teacher can unlock it**.
>   4. **Block copy/paste, right-click, and common shortcut keys** (`Ctrl+C`, `Ctrl+V`, `F12`, `Ctrl+Shift+I`).
> * **OS-level limitations (cannot be physically blocked by any website):**
>   1. No web page can physically disable the OS Home button, swipe-up Recents gesture, or desktop `Alt+Tab` — instead, our system **detects the exit immediately and locks the exam server-side** so leaving cannot be abused.
>   2. **iOS Safari limitation:** Apple's iOS Safari does not support the standard Fullscreen API on HTML documents, so Safari's bottom toolbar cannot be hidden programmatically on iPhone (unless installed to Home Screen as a PWA). Our UI will detect iOS Safari so it does **not** falsely lock iPhone users for missing Fullscreen API support, while still enforcing strict server-side lock on any tab switch, Home button press, or app switch (`visibilitychange` / `pagehide`).
>   3. True OS-level hardware kiosk locking (physically disabling Home/Recents) would require a native Android Lock Task APK or Safe Exam Browser wrapper in a future phase.

---

## Confirmed Decisions

> [!IMPORTANT]
> **Finalized Design Decisions:**
> 1. **Lock & Timer Rule (`strict_proctoring = True`) — CONFIRMED:**
>    * Before starting, the student must check a strict warning agreement (*"Leaving the tab, pressing Home/Back, or exiting Fullscreen will immediately lock your exam. Only your teacher can unlock it."*).
>    * Pressing the Back button triggers a strict in-page blocking alert without leaving. Actually leaving the tab / hitting Home / switching apps / exiting Fullscreen **immediately locks the exam server-side** (`status = "locked"`, questions hidden, `423 Locked` on save/submit/reload).
>    * **Timer while locked:** The countdown timer stays visible inside the Locked overlay and continues ticking (preventing students from pausing the clock via intentional lockouts), while the teacher's **Unlock Exam** modal includes an optional **`+ Extra Minutes`** field if the exit was accidental.
> 2. **Registration & Guest Rules — CONFIRMED:**
>    * **Role Registration:** Public registration defaults to **`"student"`**, with **`"teacher"`** registration optionally gated by `TEACHER_INVITE_CODE` in `.env` (open in dev when unset).
>    * **Guest Anti-Hijacking + Receipt Lookup:** Active attempts are bound to an `HttpOnly` cookie (blocking roll-number hijacking; zero secret tokens in URLs), with a teacher **Reset / Unlock Attempt** control, and submitted guests receive a short `receipt_code` to check results once published.
> 3. **Predefined Planned Students vs. Open Access — NEW REQUIREMENT INCLUDED:**
>    * **Restricted Mode (`access_mode = "restricted"`):** Teacher picks already-registered student accounts (`User.role == "student"`) and assigns them to the exam (`ExamAllowedStudent`). Guest links/access and all other users are **strictly blocked (`401`/`403`)**. Teacher sees every planned student's live status (`Not Joined` / `In Progress` / `Locked` / `Submitted` / `Graded`), and assigned students see the exam automatically on their student portal (`/exam/my-attempts`).
>    * **Open Mode (`access_mode = "open"`):** When no planned roster is predefined, guest & logged-in students can join via link/code, and the teacher sees a live **Joined Students** table showing every joined student's **Roll Number**, **Name**, account type (`Guest` vs. registered email), and status.

> [!WARNING]
> **Prerequisite Security & Core Fixes Included in Phase 1–2:**
> * `config.py` & `db/database.py`: Fix `ACCESS_TOKEN_EXPIRE_MINUTES: int = 30`, read `settings.DATABASE_URL` instead of hardcoded DB credentials, and add `COOKIE_SECURE: bool = False`.
> * `security/security.py` & `services/auth_services.py`: Sign & verify JWTs with `settings.SECRET_KEY`, fix `google_login_service` crash (`user.id` read before user creation), fix `register` returning a Python `set`, and wire `register.html` + `auth.js`.
> * `scoring/scoring_logic.py`: Fix the `"Explanation"` gibberish free-marks bug, fix DistilBERT NLI pair input (`truncation=True`), fix negation regex/typo, prevent `ZeroDivisionError`, and clamp marks to `[0, max_marks]`.
> * `parsers/model_student_parser.py`: Fix latent `only_question` (`AttributeError`), leading-header (`StopIteration`), and leading-`Ans` (`KeyError`) crashes.
> * `api/server.py`: Remove duplicate broken `@app.get("/")` route.

---

## Proposed Changes

### Phase 1: Prerequisite Security, Auth & Parser Fixes

#### [MODIFY] [config.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/config.py)
* Fix `ACCESS_TOKEN_EXPIRE_MINUTES: int = 30`.
* Add `COOKIE_SECURE: bool = False` (set `True` under HTTPS in production).
* Add `TEACHER_INVITE_CODE: str | None = None` (optional gate for teacher registration).

#### [MODIFY] [database.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/db/database.py)
* Replace hardcoded PostgreSQL connection string with `settings.DATABASE_URL`.

#### [MODIFY] [security.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/security/security.py)
* Use `settings.SECRET_KEY` and `settings.ALGORITHM` in `create_access_token`, and use timezone-aware `datetime.now(timezone.utc)`.
* Add explicit auth dependencies separating API vs. HTML behavior:
  * `require_teacher_api`: verifies authenticated `User` with `role == "teacher"`, otherwise raises `401` / `403` JSON.
  * `require_teacher_page`: returns `User` if authenticated teacher, else `None` (routes redirect to `/auth/login` or render `403`).
  * `get_optional_user`: returns logged-in `User | None` without failing for guests.
  * `get_attempt_from_cookie(request, db)`: reads `exam_attempt_token` from `HttpOnly` cookie and resolves the owning `ExamAttempt` securely (never accepting attempt secrets from URL paths).

#### [MODIFY] [user.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/schemas/user.py), [auth_services.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/services/auth_services.py), [auth.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/api/auth.py), [register.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/register.html), [auth.js](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/js/auth.js)
* Add `role: Literal["student", "teacher"] = "student"` and optional `invite_code: str | None = None` to `UserCreate`.
* Enforce `TEACHER_INVITE_CODE` if configured when `role == "teacher"`.
* Fix `google_login_service` to create/commit new user *before* calling `create_access_token({"sub": str(user.id)})`.
* Use `secure=settings.COOKIE_SECURE` when setting auth cookies.
* Support `?next=...` redirect after login (so students redirected from a restricted exam link land right back on `/exam/join/{exam_code}` after signing in!).
* Remove redundant `User.password_hash == user.password_hash` check in `api/auth.py` and return proper JSON instead of a Python `set`.
* Wire `register.html` (with Student / Teacher toggle) + `auth.js` to call `POST /auth/register`.

#### [MODIFY] [model_student_parser.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/parsers/model_student_parser.py)
* Fix `only_question` line 36 (`only_question.group(1)` instead of `main_question.group(1)`).
* Guard `Ans_only_detection` and trailing `else` fallback against `current_main is None` or empty `result` dict (ignoring document title/header lines before `Q.1` instead of crashing).

---

### Phase 2: Hardened AI Scoring Engine & Model Singleton

#### [NEW] [model_loader.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/scoring/model_loader.py)
* Provide thread-safe lazy-loaded singletons `get_embedding_model()` (`all-MiniLM-L6-v2`) and `get_nli_pipeline()` (`typeform/distilbert-base-uncased-mnli`) so heavy models are loaded **once** per process instead of duplicated across `similarity.py` and `scoring_logic.py`.

#### [MODIFY] [similarity.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/matching/similarity.py) & [scoring_logic.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/scoring/scoring_logic.py)
* Switch both modules to use `scoring/model_loader.py`.
* Fix `nli_analysis(model_ans, student_ans)` to pass HuggingFace pair format `nli({"text": model_ans, "text_pair": student_ans}, truncation=True, max_length=512)` instead of `f"{model_ans} </s> {student_ans}"`.
* Fix negation check in `scoring_logic.py` (lines 193–194) using regex word tokens `re.findall(r"[a-z']+", text.lower())`.
* Add `score_single_subjective_answer(model_answer: str, student_answer: str, max_marks: float) -> dict`:
  * Immediately returns `marks = 0.0` if `student_answer` or `model_answer` is blank (prevents `ZeroDivisionError`).
  * Uses clean non-overlapping word-count brackets (`1–4: one_word`, `5–10: very_short`, `11–30: Definition`, `31–90: short_ans`, `91+: Explanation`).
  * **Semantic relevance gate:** If `similarity < 0.40`, awards `0.0` (eliminates the `"Explanation"` free-marks-for-gibberish flaw).
  * Runs NLI contradiction check whenever `similarity >= 0.40`; if `"CONTRADICTION"`, awards `0.0` and sets `is_contradiction = True`.
  * Clamps marks strictly to `[0.0, max_marks]` rounded to 2 decimal places (`Decimal`-safe).
  * Computes `needs_review = is_contradiction or (0.35 <= similarity <= 0.65)`.

---

### Phase 3: Database Models & Schemas

#### [MODIFY] [models.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/db/models.py)
Import `Boolean`, `JSON`, `UniqueConstraint` and add 5 new tables (leaving existing tables intact):

```python
class Exam(Base):
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    exam_code = Column(String(16), unique=True, index=True, nullable=False)
    duration_minutes = Column(Integer, nullable=False, default=30)
    total_marks = Column(Numeric(6, 2), nullable=False, default=0)
    status = Column(String(20), nullable=False, default="draft")  # draft | published | closed
    # Access control: "open" (guest/registered via link) | "restricted" (ExamAllowedStudent roster ONLY)
    access_mode = Column(String(20), nullable=False, default="open")
    allow_guest = Column(Boolean, nullable=False, default=True)  # Always forced False when access_mode == "restricted"
    strict_proctoring = Column(Boolean, nullable=False, default=True)
    require_fullscreen = Column(Boolean, nullable=False, default=True)
    instant_result = Column(Boolean, nullable=False, default=False)
    results_published = Column(Boolean, nullable=False, default=False)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ExamAllowedStudent(Base):
    __tablename__ = "exam_allowed_students"
    __table_args__ = (
        UniqueConstraint("exam_id", "student_user_id", name="uq_exam_allowed_student"),
    )

    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True)
    student_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    assigned_roll_number = Column(String(60), nullable=True)  # Optional teacher-predefined roll no
    added_at = Column(DateTime(timezone=True), server_default=func.now())

class ExamQuestion(Base):
    __tablename__ = "exam_questions"

    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False)
    question_type = Column(String(20), nullable=False)  # "mcq" | "subjective"
    question_text = Column(Text, nullable=False)
    options_json = Column(JSON().with_variant(JSONB, "postgresql"), nullable=True)
    correct_option = Column(String(10), nullable=True)
    model_answer = Column(Text, nullable=True)
    max_marks = Column(Numeric(6, 2), nullable=False, default=1)

class ExamAttempt(Base):
    __tablename__ = "exam_attempts"
    __table_args__ = (
        UniqueConstraint("exam_id", "normalized_roll_number", name="uq_exam_attempt_roll"),
    )

    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True)
    student_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    student_name = Column(String(120), nullable=False)
    roll_number = Column(String(60), nullable=False)
    normalized_roll_number = Column(String(60), nullable=False)
    attempt_token = Column(String(64), unique=True, index=True, nullable=False)  # HttpOnly cookie only
    receipt_code = Column(String(16), nullable=False)
    # Status flow: in_progress <-> locked -> submitted -> grading -> graded
    status = Column(String(20), nullable=False, default="in_progress")
    lock_reason = Column(String(255), nullable=True)
    locked_at = Column(DateTime(timezone=True), nullable=True)
    unlock_count = Column(Integer, nullable=False, default=0)
    violation_logs = Column(JSON().with_variant(JSONB, "postgresql"), nullable=False, default=list)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    max_marks_snapshot = Column(Numeric(6, 2), nullable=False, default=0)
    total_marks_awarded = Column(Numeric(6, 2), nullable=False, default=0)
    tab_switch_count = Column(Integer, nullable=False, default=0)

class ExamAnswer(Base):
    __tablename__ = "exam_answers"
    __table_args__ = (
        UniqueConstraint("attempt_id", "question_id", name="uq_exam_answer_attempt_question"),
    )

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("exam_attempts.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("exam_questions.id", ondelete="RESTRICT"), nullable=False)
    selected_option = Column(String(10), nullable=True)
    answer_text = Column(Text, nullable=True)
    marks_awarded = Column(Numeric(6, 2), nullable=False, default=0)
    similarity_score = Column(Float, nullable=True)
    is_contradiction = Column(Boolean, nullable=False, default=False)
    needs_review = Column(Boolean, nullable=False, default=False)
    manually_overridden = Column(Boolean, nullable=False, default=False)
```

#### [NEW] [exam_schema.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/schemas/exam_schema.py)
* Strict Pydantic v2 schemas:
  * `ExamCreate`, `ExamUpdate` (including `access_mode: Literal["open", "restricted"]`, `strict_proctoring`, `require_fullscreen`; automatically coerces `allow_guest = False` whenever `access_mode == "restricted"`).
  * `RegisteredStudentPublic` (`id`, `name`, `email` — never exposing passwords or teacher accounts).
  * `AssignStudentItem` (`student_user_id: int`, `assigned_roll_number: str | None = None`), `AssignStudentsRequest` (`students: list[AssignStudentItem]`).
  * `ExamQuestionCreate` (validates `max_marks > 0`, MCQ options & `correct_option`, non-empty `model_answer` for subjective).
  * `StudentQuestionPublic` (structurally omits `correct_option` and `model_answer`).
  * `ViolationEventRequest` (`violation_type: Literal["tab_switch", "fullscreen_exit", "page_hide", "back_button", "window_blur"]`, `details: str | None`).
  * `TeacherUnlockRequest` (`extra_minutes: int = Field(0, ge=0, le=60)`, `note: str | None = None`).
  * `TeacherMarkOverrideRequest`, `GuestResultLookupRequest`.

---

### Phase 4: Services, Planned Roster / Joined List, Proctoring Lock/Unlock & API Router

#### [NEW] [exam_grading_service.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/services/exam_grading_service.py)
* `grade_attempt(attempt_id: int, db: Session)`: Atomic row lock (`submitted -> grading -> graded`), grades MCQs (exact match) + Subjective (`score_single_subjective_answer`), fills `0` for unanswered questions, sums `total_marks_awarded` with `Decimal` precision.
* `grade_attempt_background(attempt_id: int)`: Opens fresh `SessionLocal()` inside FastAPI `BackgroundTasks` so concurrent auto-submissions never freeze the async event loop.
* `finalize_expired_attempts(exam_id: int, db: Session)`: Auto-finalizes & grades any `in_progress` **or `locked`** attempt whose `expires_at + 15s < now`, using whatever answers were saved before timeout/lock.

#### [NEW] [exam_services.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/services/exam_services.py)
* **Strict Ownership & Draft Lock:** Every teacher service verifies `Exam.teacher_id == teacher_id`. Question edits/deletes are rejected (`409`) once `exam.status != "draft"` or attempts exist.
* **Registered Students Directory & Planned Roster Management:**
  * `list_registered_students(query, limit, offset, db)`: Searches `User` where `User.role == "student"` by `name` or `email` (case-insensitive `ILIKE`), returning safe fields only (`id`, `name`, `email`).
  * `assign_planned_students(exam_id, students, teacher_id, db)`:
    * Verifies all `student_user_id`s exist with `role == "student"`.
    * Automatically ensures `exam.access_mode = "restricted"` and `exam.allow_guest = False` (rejects switching to `"restricted"` with `409` if guest attempts already exist on this exam).
    * Upserts `ExamAllowedStudent` rows (safe even after publishing so teachers can add a late-enrolled student).
  * `remove_planned_student(exam_id, student_user_id, teacher_id, db)`: Removes student from `ExamAllowedStudent` only if they have not started an `ExamAttempt` yet (`409` otherwise).
  * `publish_exam`: Validates exam has at least 1 question, AND if `exam.access_mode == "restricted"`, validates at least 1 planned student is assigned (`400 Bad Request` otherwise).
  * `get_exam_roster_or_joined(exam_id, teacher_id, db)`:
    * Runs `finalize_expired_attempts` first.
    * **If `exam.access_mode == "restricted"`:** Returns the full planned student roster joined with `ExamAttempt` — showing each planned student's `name`, `email`, `roll_number`, and live attendance status (`not_joined`, `in_progress`, `locked`, `submitted`, `graded`), plus score & lock reason.
    * **If `exam.access_mode == "open"`:** Returns the live **Joined Students** list from `ExamAttempt` — showing every student who joined with their `student_name`, `roll_number`, `account_type` (`"Guest"` or registered `email`), live status, `started_at`, score, and lock controls.
* **2-Step `.docx` Import:** `preview_docx_questions` validates `.docx` extension and size `<= 5 MB`, parses via hardened `model_parser`, skips empty subpart header questions, returns JSON preview; `bulk_add_questions` saves teacher-confirmed questions.
* **Student Attempt Lifecycle & Strict Access + Lock Enforcement:**
  * `start_or_resume_attempt(exam_code, student_name, roll_number, user, cookie_token, db)`:
    * Validates `exam.status == "published"` and schedule window.
    * **Strict Restricted Mode Gate (`exam.access_mode == "restricted"`):**
      * If `user is None` (guest): raise **`401 Unauthorized`** (*"This exam is restricted to predefined registered students. Please log in."*).
      * Look up `ExamAllowedStudent(exam_id=exam.id, student_user_id=user.id)`. If not found: raise **`403 Forbidden`** (*"You are not assigned to this exam. Contact your teacher."*).
      * Use `user.name` as `student_name` and `allowed.assigned_roll_number` (if predefined by teacher) or provided `roll_number`.
      * Check existing attempt by `student_user_id` (prevents a logged-in assigned student from starting twice with a different roll number!).
    * **Open Mode (`exam.access_mode == "open"`):**
      * Allows guest (`allow_guest=True`) or logged-in student; records `student_name` and `roll_number` so they immediately appear in the teacher's **Joined Students** list.
      * Resumes own attempt ONLY via matching `HttpOnly` cookie or `student_user_id`; blocks duplicate `(exam_id, normalized_roll_number)` with `409 Conflict`.
    * If existing attempt has `status == "locked"`, returns `locked` state (never allowing restart!).
    * Caps `expires_at = min(now + duration, exam.end_time)`.
  * `record_violation(attempt, payload, db)`:
    * Appends timestamped event to `violation_logs`.
    * For `back_button`: logs warning and returns strict alert payload without corrupting attempt.
    * For exit events (`tab_switch`, `fullscreen_exit`, `page_hide`, sustained `window_blur`) with `strict_proctoring=True`: increments `tab_switch_count` and immediately sets `attempt.status = "locked"`, `locked_at = now`, `lock_reason`.
  * `save_answer` & `submit_attempt`: Reject with **`423 Locked`** if `attempt.status == "locked"`; atomic locking + background grading on submit.
  * `unlock_attempt(exam_id, attempt_id, extra_minutes, note, teacher_id, db)`: Teacher-only unlock transitioning `locked -> in_progress`, optional `+ extra_minutes` (capped by `exam.end_time`), logs unlock in `violation_logs`.
  * `get_student_portal(user_id, db)`: Returns both `assigned_exams` (published restricted exams assigned via `ExamAllowedStudent` that the student hasn't submitted yet) and `past_attempts` (all submitted/graded attempts for this user).

#### [NEW] [exam.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/api/exam.py)
* **Teacher HTML Pages (`require_teacher_page` → redirects to `/auth/login`):**
  * `GET /exams`, `GET /exams/{exam_id}/builder`, `GET /exams/{exam_id}/results`
* **Teacher JSON APIs (`require_teacher_api` + ownership enforced):**
  * `GET /exams/api/students` (searchable registered student directory for assigning planned students)
  * `POST /exams/api/create`, `GET /exams/api/list`, `GET /exams/api/{exam_id}`, `PATCH /exams/api/{exam_id}`
  * `GET /exams/api/{exam_id}/students`, `POST /exams/api/{exam_id}/students`, `DELETE /exams/api/{exam_id}/students/{student_user_id}`
  * `POST /exams/api/{exam_id}/questions`, `POST /exams/api/{exam_id}/questions/bulk`, `PUT /exams/api/{exam_id}/questions/{question_id}`, `DELETE /exams/api/{exam_id}/questions/{question_id}`
  * `POST /exams/api/{exam_id}/preview-docx`, `PATCH /exams/api/{exam_id}/status`
  * `GET /exams/api/{exam_id}/attempts`, `GET /exams/api/{exam_id}/attempts/{attempt_id}`
  * `POST /exams/api/{exam_id}/attempts/{attempt_id}/unlock`
  * `PUT /exams/api/{exam_id}/attempts/{attempt_id}/override`
  * `DELETE /exams/api/{exam_id}/attempts/{attempt_id}/reset`
* **Student HTML Pages & APIs (cookie-authorized; zero secret tokens in URLs):**
  * `GET /exam/join`, `GET /exam/join/{exam_code}`, `GET /exam/api/info/{exam_code}` (returns `access_mode` without leaking student roster!)
  * `POST /exam/api/join/{exam_code}/start` (enforces restricted roster or open mode; sets `HttpOnly` cookie)
  * `GET /exam/take/{exam_code}`, `GET /exam/api/attempt/current`, `GET /exam/api/attempt/status`
  * `POST /exam/api/attempt/save`, `POST /exam/api/attempt/violation`, `POST /exam/api/attempt/submit`
  * `GET /exam/submitted/{exam_code}`, `GET /exam/api/attempt/result`, `POST /exam/api/result/lookup`
  * `GET /exam/my-attempts`, `GET /exam/api/my-attempts` (returns `assigned_exams` + `past_attempts`)

#### [MODIFY] [server.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/api/server.py)
* Register `exam_router`, remove duplicate broken `@app.get("/")`, initialize tables on FastAPI `lifespan`.

---

### Phase 5: Frontend UI Templates, JS & CSS

All templates strictly use **XSS-safe DOM rendering** (`textContent` / `createElement`).

* **Teacher UI:**
  * `[NEW]` [exams.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/exams.html): Exam list with `Open` / `Restricted (N Planned)` badges, status badges, copyable link (with note when Restricted), and create exam modal.
  * `[NEW]` [exam_builder.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/exam_builder.html):
    * **Access Mode Panel:** Switch between **Open Access (Shareable Link — Guests & Registered)** and **Planned Students Only (Restricted)**.
    * When **Planned Students Only** is selected, opens a searchable **Registered Students Picker** (`GET /exams/api/students`) allowing the teacher to select registered students, optionally set their Roll No, and add/remove them directly to the exam (automatically disabling guest access).
    * Manual MCQ/Subjective builder + 2-step `.docx` Preview→Confirm import + published lock banner.
  * `[NEW]` [exam_results.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/exam_results.html): Live auto-refreshing proctor, roster & grading dashboard:
    * **If Restricted Mode:** Shows the full **Planned Students Roster** (`Name`, `Email`, `Roll No`, `Attendance/Status`: `Not Joined` / `In Progress` / `LOCKED` / `Graded`, `Score`, `Actions`) plus an **"Add Planned Student"** button.
    * **If Open Mode:** Shows the live **Joined Students List** (`Roll No`, `Name`, `Guest / Registered Email`, `Status`, `Joined At`, `Score`, `Actions`).
    * Highlights **`LOCKED`** students prominently at the top with exact `lock_reason`, full timestamped `violation_logs`, and **`Unlock Exam`** modal (with optional `+ Extra Minutes`).
    * Shows **"Needs Review"** flags, similarity %, contradiction badges, inline bounds-validated mark override, and **Publish Results** toggle.
* **Student UI:**
  * `[NEW]` [exam_join.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/exam_join.html):
    * If `access_mode == "restricted"` and student is not logged in: hides guest inputs and displays a clear **"Restricted Exam — Registered Students Only"** card with a **Login to Continue** button (`/auth/login?next=/exam/join/{code}`).
    * If `access_mode == "restricted"` and logged in: pre-fills Name (read-only) and predefined Roll No (if assigned), shows mandatory **Strict Proctoring Agreement** checkbox, and **Start Exam**.
    * If `access_mode == "open"`: Name & Roll Number inputs + mandatory **Strict Proctoring Agreement** + **Check Past Result** lookup tab.
  * `[NEW]` [exam_take.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/exam_take.html):
    * Distraction-free Fullscreen shell (`requestFullscreen({ navigationUI: "hide" })`, zero site navbar/bottom menus, iOS Safari fallback detection).
    * Pinned timer bar (stays visible inside Locked overlay too), Back-button trap modal, `visibilitychange`/`pagehide`/`fullscreenchange` instant server lock (`sendBeacon`/`keepalive`), full-screen **EXAM LOCKED** overlay with auto-polling for teacher unlock, and **Re-enter Fullscreen & Resume** button.
  * `[NEW]` [exam_submitted.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/exam_submitted.html) & [my_exams.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/my_exams.html) (**My Assigned Exams** + **Past Attempts & Results**).
* **Assets & Navigation:**
  * `[NEW]` [exam_teacher.js](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/js/exam_teacher.js), [exam_student.js](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/js/exam_student.js), [exam.css](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/css/exam.css)
  * `[MODIFY]` [dashboard.html](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/UI/pages/dashboard.html): Add **Online Exams** link (`/exams`).

---

## Verification Plan

### Test Dependencies
Add `pytest` and `httpx` to [requirements.txt](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/requirements.txt).

### Automated Tests
Create [test_exam_system.py](file:///mnt/c/Users/HP/COPY%20CHECKER%20SYSTEM/tests/test_exam_system.py) using `pytest` + FastAPI `TestClient` covering:
1. **Auth, Roles & Ownership (IDOR):** Student signup blocked from `/exams/api/*` (`403`); Teacher B blocked from Teacher A's exams (`404`/`403`); Teacher HTML route redirects unauthenticated users (`303 -> /auth/login`); `GET /exams/api/students` returns only `role == "student"` with safe fields and blocks non-teachers.
2. **Predefined Planned Students (Restricted) vs. Open Access:**
   * Publishing a `restricted` exam with 0 planned students fails (`400`).
   * Assigning registered students sets `access_mode = "restricted"`, `allow_guest = False`.
   * Guest attempting to join a `restricted` exam gets **`401 Unauthorized`**.
   * Another logged-in registered student NOT in `ExamAllowedStudent` gets **`403 Forbidden`**.
   * Assigned registered student starts successfully, appears on `/exam/api/my-attempts` (`assigned_exams`), and cannot start a second attempt by changing roll number.
   * Teacher roster API shows `not_joined` for absent planned students and `in_progress`/`graded` for joined ones.
   * For an **`open`** exam, both guest and registered students can join, and the teacher's joined-students API accurately lists every joined student's **Roll Number** and **Name**.
3. **Exam Lifecycle & `.docx` Import:** Create draft, add MCQ + Subjective, preview & bulk-import `UI/example-sheet/model_paper.docx`, reject oversized/invalid uploads, enforce published edit lock (`409`).
4. **Strict Proctoring Lock & Teacher Unlock:**
   * `tab_switch` / `fullscreen_exit` / `page_hide` immediately sets `status = "locked"` and logs event.
   * While `locked`: `save` and `submit` return **`423 Locked`**, `current` returns `questions == []`, and `/start` refuses restart.
   * Only the owning teacher can call `/unlock`; unlocking restores `in_progress`, increments `unlock_count`, and applies optional `extra_minutes`.
5. **Guest Security & Concurrency:** No answer keys leaked; `attempt_token` only in `HttpOnly` cookie; roll-number hijacking blocked (`409`); auto-save upserts safely; double-submit idempotent; expired `in_progress` and `locked` attempts lazily finalize & grade.
6. **Hardened Grading Accuracy:** MCQ exact match; subjective proportional score clamped `[0, max_marks]`; gibberish `"Explanation"` returns `0.0`; empty answer/model answer returns `0.0` without crash; NLI contradiction returns `0.0` + `needs_review = True`.
7. **Result Release, Overrides & Lookup:** Hidden until published; bounds-checked teacher override updates total; guest `receipt_code` lookup and logged-in `/exam/api/my-attempts` work after release.

Command to run:
```bash
pytest tests/test_exam_system.py -v
```

### Manual Verification
1. Start server: `uvicorn api.server:app --reload`.
2. Register 2 student accounts (Student A & Student B) and log in as a **teacher**.
3. **Test Restricted (Planned Students) Exam:** Create an exam → choose **Planned Students Only** → pick **Student A** from the registered students list → add questions → publish.
   * Verify incognito guest is blocked with **"Restricted Exam — Login Required"** (`401`).
   * Log in as **Student B** and open the link → verify blocked (`403`).
   * Log in as **Student A** → verify exam appears under **My Assigned Exams**, start exam, test Fullscreen + Back trap + Tab-switch Lock → teacher unlocks from `/exams/{id}/results` (where Student A shows in Planned Roster) → Student A finishes & submits.
4. **Test Open Exam:** Create a second exam in **Open Access** mode → publish → join in incognito as a guest with Name & Roll Number → verify the teacher's `/exams/{id}/results` immediately shows the joined student's **Roll Number & Name** live.
5. Verify teacher mark override, **Publish Results**, and guest `receipt_code` result lookup.
