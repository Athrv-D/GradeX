from fastapi import FastAPI, File, UploadFile , HTTPException,File,Form, status
from typing import List
from sqlalchemy.orm import Session
from parsers.model_student_parser import parse_sheet_docx
from api.session import  create_session,SessionCreate
from db.database import db
from db.models import User, EvaluationSession
from services.session_services  import total_stu, saved_time_session
from services import auth_services
from fastapi.responses import RedirectResponse
from api.model_paper import store_modelpaper,ModelPaperCreate
import json
from services.model_services import view_model_paper
from security.security import get_current_user
from  services.model_services import view_model_paper
app = FastAPI()

# FLOW WORK LIKE THIS
"""INPUT PAPER==> MAX MARKS UI CALLED ===> PROCESS FILE CALLED (CREATE SESSION, EVALUATION RECORDS FUNCTION , DB HISTORY CREATION , EVALUATOR run)===> EVALUATION HTML """

async def process_file(user_id:int,question_marks:str = Form(...), model_paper:UploadFile = File(...), student_paper:List[UploadFile] = File(...)):
 from pipeline.evaluator import evaluator
 final_student_sheet = []
 res_data = []
 model_content = await model_paper.read()                        
 final_model_sheet =parse_sheet_docx(model_content)
 question_marks = json.loads(question_marks)
 print(final_student_sheet,"FINAL")
 print(final_model_sheet)
 
 for i in range(len(student_paper)):

  student_content = await student_paper[i].read()

  final_student_sheet.append(parse_sheet_docx(student_content))
 print("GROUP OF ",final_student_sheet)
 print("LENOFSTUDENTPAPER",len(student_paper)+1)
 print('MODELANSFILENAME',model_paper.filename)
#  session_id = await create_session(data=SessionCreate(session_name="Test",total_student=len(student_paper),model_paper_filename=model_paper.filename),db=db)
 

#  print("SESSIONIDD",session_id)
#  ADD SESSION_ID PARAMETER TO EVALUATOR FUNCTIONN--->>>

 session_id = 38
 data = evaluator(final_model_sheet,final_student_sheet,question_marks,session_id,model_paper_filename=model_paper.filename,student_files=student_paper,user_id=user_id)
 evaluation_records(db=db,session_id=session_id,user_id=user_id)
 total_stu(session_id=session_id,db=db,user_id=user_id)
 
 return data

async def max_marks_ui(user_id:int,model_paper:UploadFile=File(...)):
 import re
 print("m",model_paper)
 model_content = await model_paper.read()
#  student_content = await student_paper.read()
 final_model_sheet = parse_sheet_docx(model_content)
 total_q = []
 for word in final_model_sheet.split("\n"):
  detect_question = re.match(r'(?im)(^q\.?\s*\d+\s*(.+))',word)
  if detect_question:
   total_q.append(detect_question.group(1))
   print(total_q)
#  evaluation_records(db=db,user_id=user_id)
 return total_q


def evaluation_records(db:Session,session_id:int,user_id:int):
    print('EVALUATION RECORD CALLS')
    user = db.query(User).filter(User.id == user_id).update({User.total_evaluations:User.total_evaluations+1})
    total_model_paper = len(view_model_paper(session_id_saved=session_id,db=db,user_id=user_id))
    print("length of",total_model_paper)
    saved_time_session(db=db,session_id=session_id,user_id=user_id)

    db.query(EvaluationSession).filter(EvaluationSession.id == session_id, EvaluationSession.user_id == user_id).update({EvaluationSession.model_paper:total_model_paper})                                                   

    if not user:
      return RedirectResponse(url="/auth/login",status_code=status.HTTP_303_SEE_OTHER)
      
    db.commit()