from pydantic import BaseModel, ConfigDict, field_serializer
from db.models import EvaluationSession
from datetime import datetime


class SessionList(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    session_id:int
    perc:float
    
#     # session_name:tuple
#     # created_at:tuplen



class DashboardSummary(BaseModel):
    total_session:int
    recent_session:int
    total_model_paper:int
    total_student_evaluated:int
    total_evaluation:int
    Top_performing_session:list[SessionList]
    

    # @field_serializer("Top_performing_session")
    # def ser_session(self,v):

    #     return {"id":v.id}

    model_config = ConfigDict(from_attributes=True)

