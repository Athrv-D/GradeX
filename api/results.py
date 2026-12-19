from fastapi import APIRouter,Depends
from schemas.result_schema import ResultStore,StudentResponse,StudentUpdate
from db.models import User
from services.result_services import result_view, view_student_result_byid, store_student_results, update_student_byid
from db.database import get_db
from security.security import get_current_user
from sqlalchemy.orm import Session

router = APIRouter()


@router.post("/students_result")

def store_result(data:ResultStore,db:Session=Depends(get_db)):
    return store_student_results(session_id=data.session_id,model_id=data.model_id,total_marks=data.total_marks,evaluation_json=data.evaluation_json,file_path=data.file_path,db=db)

    

@router.get("/{session_id_saved}/{model_id_saved}/students_result/",response_model=list[StudentResponse])

def view_result(session_id_saved:int,model_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):

    return result_view(session_id_saved=session_id_saved,model_id_saved=model_id_saved,user_id=current_user.id,db=db)


@router.get("/{model_id_saved}/{student_id_saved}/student_sheet",response_model=StudentResponse)

def view_student_by_id(model_id_saved:int,student_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):

    return view_student_result_byid(model_id_saved=model_id_saved,student_id_saved=student_id_saved,db=db,user_id=current_user.id)


@router.put("/{model_id_saved}/{student_id_saved}/student_sheet")

def update_student_marks_by_id(data:StudentUpdate,model_id_saved:int,student_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):


    return update_student_byid(marks=data.marks,question_no=data.question_no,student_id_saved=student_id_saved,model_id_saved=model_id_saved,user_id=current_user.id,db=db)