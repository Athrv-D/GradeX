from fastapi import APIRouter,Depends, Request, status
from db.database import get_db
from sqlalchemy.orm import Session
from services.model_services import store_modelpaper_utility,view_model_paper, store_model_info, get_model_info, view_model_paperbyid, delete_model_paperbyid, rename_model_paper
from security.security import get_current_user, authenticate_user_from_cookie
from db.models import User
from core.templates import templates
from schemas.model_schema import ModelPaperCreate,ModelPaperResponse,ModelInfoStore
from fastapi.responses import RedirectResponse

router = APIRouter()
    

@router.post("/sessions/{session_id_saved}/modelpaper")

def store_modelpaper(session_id_saved,data:ModelPaperCreate,db:Session=Depends(get_db)):

   model_id =store_modelpaper_utility(session_id_saved,data,db,)
   print(model_id)
   db.commit()

   return model_id
      
@router.get("/sessions/{session_id_saved}/modelpaper",response_model=list[ModelPaperResponse])
async def view_modelpaper(session_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):

   return  view_model_paper(session_id_saved=session_id_saved,db=db,user_id=current_user.id)
   
@router.delete("/sessions/{session_id}/modelpaper/{model_id}")
async def delete_modelpaperbyid(session_id:int, model_id:int, db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    
    if delete_model_paperbyid(session_id=session_id,model_id=model_id,db=db,user_id=current_user.id )=="404":
        return status.HTTP_404_NOT_FOUND
    return RedirectResponse(url="/dashboard",status_code=status.HTTP_200_OK)
    
@router.get("/sessions/{session_id}/modelpaper/{model_id}")
async def view_modepaperbyid(session_id:int ,model_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return view_model_paperbyid(session_id=session_id,model_id=model_id,db=db,user_id=current_user.id)

@router.post("/sessions/{session_id}/modelpaper/{model_id}")
async def rename_modelpaper(new_name:str,session_id:int,model_id:int, db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    
    modelpaper = await rename_model_paper(new_name=new_name,session_id=session_id,model_id=model_id,db=db,user_id=current_user.id)
    if not modelpaper:
        return status.HTTP_404_NOT_FOUND
    return status.HTTP_202_ACCEPTED
    

@router.post("/sessions/{session_id_saved}/{model_id_saved}/modelinfo")

def store_modelinfo(data:ModelInfoStore,db:Session=Depends(get_db)):
    
    return store_model_info(model_id_saved=data.model_id_saved,model_questions=data.model_questions, model_answers=data.model_answers, marks_blueprint=data.marks_blueprint,db=db)


@router.get("/sessions/{session_id_saved}/{model_id_saved}/modelinfo")

def get_modelinfo(session_id_saved:int,model_id_saved:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    
    return get_model_info(session_id_saved=session_id_saved,model_id_saved=model_id_saved,db=db,user_id=current_user.id)


@router.get("/sessions/{session_id}/models/{model_id}")

def get_modelinfo_page(request:Request,session_id:int, model_id:int, db:Session=Depends(get_db)):
    user = authenticate_user_from_cookie(request=request,db=db)
    if not user:
        return RedirectResponse(url="/auth/login",status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request, name="model_info.html",context={"request":request,"user":user, "model_id":model_id,"session_id":session_id})

@router.get("/sessions/{session_id}/top_models")

def get_top_models_page(request:Request,session_id:int, db:Session=Depends(get_db)):
    user = authenticate_user_from_cookie(request=request, db=db)

    if not user:
        return RedirectResponse(url="/auth/login",status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request, name="top_models.html", context={"request":request, "user":user, "session_id":session_id})