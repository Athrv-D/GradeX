from pydantic import BaseModel,EmailStr


class SessionCreate(BaseModel):
    session_name : str
    total_student:int
    model_paper_filename:str
    total_model_paper:int

class SessionUpdate(BaseModel):
    new_session_name:str

class SessionDelete(BaseModel):
    session_id:int



