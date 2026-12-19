from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ExamCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    duration_minutes: int = Field(default=30, ge=1, le=600)
    access_mode: Literal["open", "restricted"] = "open"
    allow_guest: bool = True
    strict_proctoring: bool = True
    require_fullscreen: bool = True
    instant_result: bool = False
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    @model_validator(mode="after")
    def validate_exam_rules(self):
        if self.access_mode == "restricted":
            self.allow_guest = False
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class ExamUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    duration_minutes: Optional[int] = Field(default=None, ge=1, le=600)
    access_mode: Optional[Literal["open", "restricted"]] = None
    allow_guest: Optional[bool] = None
    strict_proctoring: Optional[bool] = None
    require_fullscreen: Optional[bool] = None
    instant_result: Optional[bool] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class ExamStatusUpdate(BaseModel):
    status: Optional[Literal["draft", "published", "closed"]] = None
    results_published: Optional[bool] = None
    instant_result: Optional[bool] = None


class RegisteredStudentPublic(BaseModel):
    id: int
    name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


class AssignStudentItem(BaseModel):
    student_user_id: int
    assigned_roll_number: Optional[str] = Field(default=None, max_length=60)


class AssignStudentsRequest(BaseModel):
    students: List[AssignStudentItem] = Field(..., min_length=1)


class ExamQuestionCreate(BaseModel):
    question_type: Literal["mcq", "subjective"]
    question_text: str = Field(..., min_length=1, max_length=5000)
    options_json: Optional[Dict[str, str]] = None
    correct_option: Optional[str] = Field(default=None, max_length=10)
    model_answer: Optional[str] = Field(default=None, max_length=10000)
    max_marks: float = Field(default=1.0, gt=0, le=500)
    order_index: Optional[int] = None

    @model_validator(mode="after")
    def validate_question_payload(self):
        self.question_text = self.question_text.strip()
        if not self.question_text:
            raise ValueError("question_text cannot be empty")

        if self.question_type == "mcq":
            if not self.options_json or len(self.options_json) < 2:
                raise ValueError("MCQ questions must provide at least 2 options")
            cleaned_options = {
                str(k).strip().upper(): str(v).strip()
                for k, v in self.options_json.items()
                if str(k).strip() and str(v).strip()
            }
            if len(cleaned_options) < 2:
                raise ValueError("MCQ questions must provide at least 2 non-empty options")
            self.options_json = cleaned_options
            if not self.correct_option:
                raise ValueError("MCQ questions must specify correct_option")
            self.correct_option = self.correct_option.strip().upper()
            if self.correct_option not in cleaned_options:
                raise ValueError("correct_option must match one of the option keys")
            self.model_answer = None
        else:
            if not self.model_answer or not self.model_answer.strip():
                raise ValueError("Subjective questions must provide a non-empty model_answer")
            self.model_answer = self.model_answer.strip()
            self.options_json = None
            self.correct_option = None
        return self


class ExamQuestionBulkCreate(BaseModel):
    questions: List[ExamQuestionCreate] = Field(..., min_length=1)


class ExamQuestionTeacherResponse(BaseModel):
    id: int
    exam_id: int
    order_index: int
    question_type: str
    question_text: str
    options_json: Optional[Dict[str, str]] = None
    correct_option: Optional[str] = None
    model_answer: Optional[str] = None
    max_marks: float

    model_config = ConfigDict(from_attributes=True)


class StudentQuestionPublic(BaseModel):
    """Structurally omits correct_option and model_answer so keys can never leak to students."""

    id: int
    order_index: int
    question_type: str
    question_text: str
    options_json: Optional[Dict[str, str]] = None
    max_marks: float

    model_config = ConfigDict(from_attributes=True)


class AttemptStartRequest(BaseModel):
    student_name: Optional[str] = Field(default=None, max_length=120)
    roll_number: Optional[str] = Field(default=None, max_length=60)
    accepted_proctoring: bool = True


class AnswerSaveRequest(BaseModel):
    question_id: int
    selected_option: Optional[str] = Field(default=None, max_length=10)
    answer_text: Optional[str] = Field(default=None, max_length=20000)


class ViolationEventRequest(BaseModel):
    violation_type: Literal[
        "tab_switch",
        "fullscreen_exit",
        "page_hide",
        "back_button",
        "window_blur",
    ]
    details: Optional[str] = Field(default=None, max_length=255)


class TeacherUnlockRequest(BaseModel):
    extra_minutes: int = Field(default=0, ge=0, le=60)
    note: Optional[str] = Field(default=None, max_length=255)


class TeacherMarkOverrideRequest(BaseModel):
    answer_id: int
    marks: float = Field(..., ge=0)


class GuestResultLookupRequest(BaseModel):
    exam_code: str = Field(..., min_length=3, max_length=20)
    roll_number: str = Field(..., min_length=1, max_length=60)
    receipt_code: str = Field(..., min_length=4, max_length=20)
