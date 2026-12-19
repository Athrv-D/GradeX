from pydantic import BaseModel,ConfigDict
from datetime import datetime

class SessionAnalytics(BaseModel):
    session_name:str
    session_id:int
    created_at:datetime
    total_model_paper:int
    total_student_evaluated:int
    highest_scoring_student:dict
    top_performing_model_paper:int
    lowest_performing_model_paper:int
    overall_session_performance:int

    model_config = ConfigDict(from_attributes=True)


class ModelAnalytics(BaseModel):
    model_id:int
    created_at:datetime
    total_student_evaluated:int
    highest_scoring_student:int
    Question_wise_average_score:dict
    overall_performance:str


