from db.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import  func,cast,Float,text
from fastapi import Depends
from db.models import EvaluationSession,ModelPaper,StudentResult,User
from services import auth_services

def session_statistics(session_id_saved:int,db,user_id:int):
    session = db.query(EvaluationSession).filter(EvaluationSession.id == session_id_saved, EvaluationSession.user_id == user_id).first()

    total_model_paper = db.query(func.count(ModelPaper.id)).join(EvaluationSession , ModelPaper.session_id == EvaluationSession.id).filter(ModelPaper.session_id == session_id_saved, EvaluationSession.user_id==user_id).scalar()

    total_student_evaluated=  db.query(func.count(StudentResult.id)).join(EvaluationSession, StudentResult.session_id == EvaluationSession.id).filter(StudentResult.session_id == session_id_saved, EvaluationSession.user_id== user_id).scalar()

    highest_scoring_student = db.query(StudentResult).join(EvaluationSession, StudentResult.session_id==EvaluationSession.id).join(ModelPaper, StudentResult.model_id == ModelPaper.id).filter(StudentResult.session_id == session_id_saved, EvaluationSession.user_id == user_id, ModelPaper.max_marks>0).order_by((cast(StudentResult.total_marks,Float)/(ModelPaper.max_marks)).desc()).first()

    subquery = db.query(StudentResult.model_id.label("paper_id"),((func.sum(cast(StudentResult.total_marks,Float))/func.count(StudentResult.id))/cast(ModelPaper.max_marks,Float)).label("true_percentage")).join(ModelPaper, StudentResult.model_id == ModelPaper.id).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id) & (StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == user_id, EvaluationSession.id == session_id_saved).group_by(StudentResult.model_id,ModelPaper.max_marks).subquery()
    rows = (db.query(subquery.c.paper_id, subquery.c.true_percentage).order_by(subquery.c.true_percentage.desc()).all())
    print(rows)

    Top_performing_model_paper = db.query(ModelPaper).join(subquery, ModelPaper.id == subquery.c.paper_id).order_by(func.coalesce(subquery.c.true_percentage,0).desc()).first()

    # Top_performing_model_paper = db.query(ModelPaper).join(StudentResult, ModelPaper.id == StudentResult.model_id).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id) &(StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == auth_services.curr_user.id).group_by(ModelPaper.id).order_by((func.sum(cast(StudentResult.total_marks, Float))/(func.count(StudentResult.id)*cast(ModelPaper.max_marks,Float))).desc()).first()
    print(Top_performing_model_paper,"toppper")

    Lowest_performing_model_paper = db.query(ModelPaper).join(StudentResult, ModelPaper.id == StudentResult.model_id).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id) &(StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == user_id, EvaluationSession.id == session_id_saved).group_by(ModelPaper.id).order_by(func.avg(StudentResult.total_marks/ModelPaper.max_marks).asc()).first()

    overall_session_performance = db.query(func.avg(cast(StudentResult.total_marks,Float)/cast(ModelPaper.max_marks,Float))).join(ModelPaper, StudentResult.model_id == ModelPaper.id ).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id) & (StudentResult.session_id ==EvaluationSession.id)).filter(EvaluationSession.user_id == user_id, EvaluationSession.id == session_id_saved).scalar()
    print(overall_session_performance)

    return{"session_name":session.session_name,"created_at":session.created_at, "session_id":session_id_saved,"total_model_paper":total_model_paper,"total_student_evaluated":total_student_evaluated,"highest_scoring_student":{"student_id":highest_scoring_student.id,"From_model_paper":highest_scoring_student.model_id},"top_performing_model_paper":Top_performing_model_paper.id,"lowest_performing_model_paper":Lowest_performing_model_paper.id,"overall_session_performance":f"{int(overall_session_performance*100)}"
    }
def model_statistics(session_id_saved:int,model_id_saved:int,db:Session,user_id:int):
    model = db.query(ModelPaper).join(EvaluationSession, ModelPaper.session_id == EvaluationSession.id).filter(EvaluationSession.user_id == user_id,ModelPaper.id == model_id_saved, EvaluationSession.id == session_id_saved).first()

    total_student_evaluated = db.query(func.count(StudentResult.id)).join(ModelPaper, StudentResult.model_id == ModelPaper.id).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id) &(StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == user_id , StudentResult.model_id == model_id_saved).scalar()

    highest_scoring_student = db.query(StudentResult.id).join(ModelPaper, StudentResult.model_id == ModelPaper.id).join(EvaluationSession,(ModelPaper.session_id == EvaluationSession.id) & (StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == user_id , StudentResult.model_id == model_id_saved).order_by((cast(StudentResult.total_marks,Float)/cast(ModelPaper.max_marks,Float)).desc()).first()
    print("highest_scoring",highest_scoring_student)

    subquery = db.query(func.jsonb_object_keys(StudentResult.evaluation_json).label("q_id"), cast(func.jsonb_extract_path(StudentResult.evaluation_json,func.jsonb_object_keys(StudentResult.evaluation_json),'marks'),Float).label("given_marks"),cast(func.jsonb_extract_path(StudentResult.evaluation_json, func.jsonb_object_keys(StudentResult.evaluation_json),"max_marks") ,Float).label("max_marks_limit")).join(ModelPaper, StudentResult.model_id == ModelPaper.id).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id ) & (StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == user_id, ModelPaper.id == model_id_saved).subquery()
    print(subquery,'SUBQUERY AVG SCORE')

    question_wise_average = db.query(subquery.c.q_id.label("question_id"),(func.sum(subquery.c.given_marks)/func.sum(subquery.c.max_marks_limit).filter(subquery.c.max_marks_limit!=0)).label("average_score")).filter(subquery.c.q_id.like("Q%")).group_by(subquery.c.q_id).all()

    avg_question_marks = {}
    for avg_q_marks in question_wise_average:
        avg_question_marks[avg_q_marks[0]] = avg_q_marks[1]


    print(question_wise_average)
    print(avg_question_marks)

    overall_performance=db.query(func.avg(StudentResult.total_marks/ModelPaper.max_marks)).join(ModelPaper, StudentResult.model_id == ModelPaper.id).join(EvaluationSession, (ModelPaper.session_id == EvaluationSession.id) &(StudentResult.session_id == EvaluationSession.id)).filter(EvaluationSession.user_id == user_id, StudentResult.model_id == model_id_saved, ModelPaper.id == model_id_saved).scalar()
    print("overall_perform",overall_performance)

    overall_performance = int(overall_performance*100.0)

    return{"model_name":model.paper_name,"model_id":model.id,"created_at":model.created_at,"total_student_evaluated":total_student_evaluated,"highest_scoring_student":highest_scoring_student.id ,"Question_wise_average_score":avg_question_marks, "overall_performance":f"{overall_performance}%"}



    




    






   


