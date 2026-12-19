from pydantic import BaseModel,ConfigDict
from datetime import datetime

class ModelPaperCreate(BaseModel):
    session_id :int
    paper_name :str
    max_marks_blueprint:dict
    model_docx_path:str
    total_student:int
    model_config = ConfigDict(from_attributes=True)


class ModelInfoCrate(BaseModel):
    model_id :int
    question_number:str
    question_text:str
    model_answer:str
    max_marks:float


class ModelPaperResponse(BaseModel):
    paper_name:str
    id :int
    total_student:int
    model_docx_path:str
    session_id:int
    created_at:datetime

    model_config = ConfigDict(from_attributes=True)


class ModelInfoStore(BaseModel):
        model_id_saved:int
        model_questions:dict
        model_answers:dict
        marks_blueprint:dict