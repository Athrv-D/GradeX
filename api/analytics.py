from fastapi import APIRouter,Depends
from db.database import get_db
from sqlalchemy.orm import Session
from db.models import User
from services.analytics_services import session_statistics,model_statistics
from schemas.analytics_schema import SessionAnalytics,ModelAnalytics
from security.security import get_current_user

router  = APIRouter(prefix="/analytics",tags=["Analytics"])


@router.get("/{session_id_saved}",tags=['Analytics'],response_model=SessionAnalytics)

def session_analytics(session_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return session_statistics(session_id_saved,db=db,user_id=current_user.id)

@router.get("/{session_id_saved}/{model_id_saved}",response_model=ModelAnalytics)

def model_analytics(session_id_saved:int,model_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return model_statistics(session_id_saved=session_id_saved,model_id_saved=model_id_saved,db=db,user_id=current_user.id)





