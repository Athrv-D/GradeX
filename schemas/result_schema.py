from pydantic import BaseModel


class ResultStore(BaseModel):
    session_id:int
    model_id:int
    evaluation_json:dict
    total_marks:float
    file_path:str
    
class StudentResponse(BaseModel):
    evaluation_json:dict
    total_marks:float
    file_path:str
    model_id:int
    id:int

class StudentUpdate(BaseModel):
    marks:float
    question_no:int
