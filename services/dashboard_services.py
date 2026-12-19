from sqlalchemy.orm import Session
from sqlalchemy import  func, cast, Float
from db.models import EvaluationSession,ModelPaper,StudentResult,User

def dashboard_statistics(db:Session,user_id:int):
    total_session = db.query(func.count(EvaluationSession.id)).filter(EvaluationSession.user_id == user_id).scalar()
    total_model_paper = db.query(func.count(ModelPaper.id)).join(EvaluationSession, ModelPaper.session_id == EvaluationSession.id).filter(EvaluationSession.user_id == user_id).scalar()
    total_student_evaluated = db.query(func.count(StudentResult.id)).join(EvaluationSession, StudentResult.session_id == EvaluationSession.id).join(ModelPaper, StudentResult.model_id == ModelPaper.id).filter(EvaluationSession.user_id == user_id).scalar()
    total_evaluation = db.query(User.total_evaluations).filter(User.id == user_id).scalar()
    
    highest_scoring_session = db.query(EvaluationSession.id.label("session_id"),(func.sum(cast(StudentResult.total_marks,Float))/func.sum(cast(ModelPaper.max_marks,Float))).label("true_percentage")).join(ModelPaper, EvaluationSession.id == ModelPaper.session_id).join(StudentResult, EvaluationSession.id == StudentResult.session_id).filter(EvaluationSession.user_id == user_id).group_by(EvaluationSession.id).subquery()
    rows = (db.query(highest_scoring_session.c.session_id, highest_scoring_session.c.true_percentage).order_by(highest_scoring_session.c.true_percentage.desc()).all())
    print("highest scoring rows",rows)
    recent_session = db.query(EvaluationSession.id).filter(EvaluationSession.user_id == user_id).order_by(EvaluationSession.saved_at.desc()).first()
    print('highst scorin gsession', highest_scoring_session)

    if not recent_session:
        recent_session = 0
    return  {"total_session":total_session , "recent_session":recent_session[0],"total_model_paper":total_model_paper,"total_student_evaluated":total_student_evaluated  ,"total_evaluation":total_evaluation,"Top_performing_session": [{"session_id":r[0],"perc":r[1]} for r in rows]}





    
