from db.models import StudentResult, EvaluationSession, ModelPaper
from sqlalchemy.orm import Session


def result_view(model_id_saved:int,session_id_saved:int,user_id:int,db:Session):
    result = db.query(StudentResult).join(EvaluationSession, StudentResult.session_id == EvaluationSession.id).join(ModelPaper, StudentResult.model_id == ModelPaper.id).filter(ModelPaper.id == model_id_saved, EvaluationSession.id == session_id_saved,EvaluationSession.user_id == user_id).all()
    # print('RESULT',dir(result[0]))

    return result   

def view_student_result_byid(student_id_saved:int,model_id_saved:int,db:Session,user_id:int):
    student_result = db.query(StudentResult).join(ModelPaper, StudentResult.model_id == ModelPaper.id).join(EvaluationSession, StudentResult.session_id == EvaluationSession.id).filter(StudentResult.id == student_id_saved, StudentResult.model_id == model_id_saved, EvaluationSession.user_id == user_id).first()
    print(student_result)
    print(student_result.__dict__)

    print('MARKS',student_result.evaluation_json["Q1"]["marks"])

    return student_result

def store_student_results(session_id:int, model_id:int,evaluation_json:dict,total_marks:float,file_path:str,db:Session):
    student_data = StudentResult(
        session_id=session_id,
        model_id=model_id,
        evaluation_json=evaluation_json,
        total_marks=total_marks,
        file_path=file_path
    )
    db.add(student_data)
    db.commit()
    db.refresh(student_data)


def update_student_byid(marks:float,question_no:int,student_id_saved:int,model_id_saved:int,user_id:int,db:Session):
    student_result = db.query(StudentResult).join(EvaluationSession, StudentResult.session_id == EvaluationSession.id).join(ModelPaper, StudentResult.model_id == ModelPaper.id).filter(EvaluationSession.user_id == user_id, StudentResult.id == student_id_saved, ModelPaper.id == model_id_saved).first()
    if(student_result.evaluation_json[f"{question_no}"]["max_marks"]<marks):
        db.query(StudentResult).filter(StudentResult.id==student_result.id).update({StudentResult.evaluation_json[f"{question_no}"]["max_marks"]:marks})

    db.query(StudentResult).filter(StudentResult.id == student_result.id).update({StudentResult.evaluation_json[f"{question_no}"]["marks"]:marks})
    
    db.refresh(student_result)
    return student_result.__dict__