from fastapi import Depends,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_,select,func
from services import auth_services
from db.database import get_db
from db.models import EvaluationSession,ModelPaper


def total_stu(session_id:int,user_id:int,db:Session=Depends(get_db)):
    query = select(ModelPaper.total_student).join(EvaluationSession,ModelPaper.session_id==EvaluationSession.id).filter(EvaluationSession.id==session_id, EvaluationSession.user_id==user_id)
    no_of_students = 0

    total_students = db.execute(query).scalars().all()
    print('totalstudentt',total_students)

    for no_students in range(0,len(total_students)):
      print('NONONOSTUDENTMARKS',no_of_students)
      no_of_students +=  total_students[no_students]

    db.query(EvaluationSession).filter(and_(EvaluationSession.id == session_id, EvaluationSession.user_id == user_id)).update({"total_student":no_of_students})
    db.commit()

# def last_session_created(db:Session=Depends(get_db)):
#    session_id = db.query(EvaluationSession).filter(EvaluationSession.user_id==)

   
def session_update(new_session_name:str,user_id:int,session_id:int,db:Session):
   if not db.query(EvaluationSession).filter(EvaluationSession.id==session_id, EvaluationSession.user_id==user_id).first():
        raise HTTPException(status_code=401, detail = "Wrong Session ID!")
        
    

   old_data = db.query(EvaluationSession).filter(and_(EvaluationSession.id == session_id , EvaluationSession.user_id == user_id)).update({"session_name":f"{new_session_name}"})
   db.commit()
   db.close()

   return {"Updated:":old_data}

def session_delete(session_id:int,user_id:int,db:Session):
    
    if not db.query(EvaluationSession).filter(EvaluationSession.id == session_id, EvaluationSession.user_id == user_id).first():
        return HTTPException(status_code=404, detail="Wrong Session ID!")
    
    deleted =db.query(EvaluationSession).filter(EvaluationSession.id == session_id, EvaluationSession.user_id == user_id).delete()

    db.commit()
    db.close()

    return { "Deleted Successfully":deleted}


def saved_time_session(db:Session,session_id:int,user_id:int):
    db.query(EvaluationSession).filter(EvaluationSession.id == session_id , EvaluationSession.user_id==user_id).update({EvaluationSession.saved_at:func.now()})