from schemas.model_schema import ModelPaperCreate
from db.models import ModelPaper
from sqlalchemy.orm import Session
from db.models import EvaluationSession, ModelQuestion

def store_modelpaper_utility(session_id_saved:int,data:ModelPaperCreate,db:Session):
    total_marks = 0
    for i in data.max_marks_blueprint:
        total_marks+= data.max_marks_blueprint[i]
    model_paper = ModelPaper(session_id = session_id_saved,paper_name = data.paper_name,model_docx_path=data.model_docx_path,total_student=data.total_student,max_marks=total_marks)

    db.add(model_paper)
    db.flush()
    print('PRINT',model_paper.id)
    return model_paper.id

def view_model_paper(session_id_saved:int,db:Session,user_id:int):
    model_paper = db.query(ModelPaper).join(EvaluationSession, ModelPaper.session_id == EvaluationSession.id ).filter(EvaluationSession.id == session_id_saved, ModelPaper.session_id == session_id_saved,EvaluationSession.user_id == user_id).all()
    return model_paper
    
def delete_model_paperbyid(session_id:int, model_id:int,db:Session,user_id:int):
   modelpaper = db.query(ModelPaper).join(EvaluationSession,ModelPaper.session_id==EvaluationSession.id).filter(EvaluationSession.id ==session_id,ModelPaper.id==model_id, EvaluationSession.user_id ==user_id).first()
   if not modelpaper:
      return "404"
   

   db.delete(modelpaper)
   db.commit()
   return "200"


def view_model_paperbyid(session_id:int, model_id:int,db:Session,user_id:int):
   modelpaper = db.query(ModelPaper).join(EvaluationSession,ModelPaper.session_id==EvaluationSession.id).filter(EvaluationSession.id==session_id,ModelPaper.id == model_id, EvaluationSession.user_id==user_id).first()
   return modelpaper

def rename_model_paper(new_name:str,session_id:int,model_id:int,db:Session,user_id:int):
   modelpaper = db.query(ModelPaper).join(EvaluationSession, ModelPaper.session_id == EvaluationSession.id).filter(EvaluationSession.id == session_id, ModelPaper.id ==model_id).first()
   if not modelpaper:
      return "404"
   modelpaper.update({ModelPaper.paper_name:new_name})
   db.refresh(modelpaper)
   db.commit()
   db.close()
   return "200"

# Model Question Services

def store_model_info(model_id_saved:int,model_questions:dict,model_answers:dict,marks_blueprint:dict,db:Session):
    for i in model_questions.keys():
     print('MODELINFO KEY',i,'MODELANSWRES',model_answers)
     if(i in model_answers and i in marks_blueprint):
      model_info = ModelQuestion(
               model_id=model_id_saved,
         model_answer=model_answers[i],
         question_text=model_questions[i],
         max_marks= float(marks_blueprint[i]),
         question_number=i
      )
     db.add(model_info)
     db.commit()
     db.refresh(model_info)

    return model_info.id
    
def get_model_info(session_id_saved:int,model_id_saved:int,db:Session,user_id:int):
    model_table =(
       db.query(ModelQuestion).join(ModelPaper, ModelQuestion.model_id == ModelPaper.id).join(EvaluationSession, ModelPaper.session_id == EvaluationSession.id).filter(EvaluationSession.id == session_id_saved ,ModelQuestion.model_id == model_id_saved,  EvaluationSession.user_id == user_id ).all()
    )  
    return model_table
