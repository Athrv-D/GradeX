from fastapi import Depends,APIRouter,HTTPException, Request,status
from sqlalchemy.orm import Session
from services.session_services import session_update, session_delete
from db.database import get_db
from schemas.session_schema import SessionCreate,SessionUpdate,SessionDelete
from db.models import EvaluationSession,ModelPaper, User
from security.security import get_current_user, authenticate_user_from_cookie
from core.templates import templates
from fastapi.responses import RedirectResponse


router = APIRouter(prefix="/sessions", tags=["Session"])

@router.get("/", name="sessions")
def session_page(request:Request,db:Session=Depends(get_db)):
    user  = authenticate_user_from_cookie(request=request,db=db)
    if not user:
        return RedirectResponse(url="/auth/login",status_code=status.HTTP_303_SEE_OTHER)

    return templates.TemplateResponse(request=request,name="sessions.html", context={"request":request,"user":user})

@router.post("/create")

async def create_session(data:SessionCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):


    session = EvaluationSession(
        user_id = current_user.id,
        session_name = data.session_name,
        total_student = data.total_student,
        model_paper_filename = data.model_paper_filename,
        model_paper = data.total_model_paper
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    print(session.id,"SESSION-ID")


    return session.id
@router.get("/view")

async def view_session(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    all_session = db.query(EvaluationSession).filter(EvaluationSession.user_id == current_user.id).all()
    if not all_session:
        raise HTTPException(status_code=404, detail="Session not created.")

    return all_session  


@router.get("/view/{session_id}")

async def view_session_byid(session_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    session = db.query(EvaluationSession).filter(EvaluationSession.id == session_id, EvaluationSession.user_id == current_user.id).first()

    return session

@router.put("/update/{session_id}")

async def update_session(session_id:int,data:SessionUpdate,db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    return  session_update(new_session_name=data.new_session_name,user_id=current_user.id,session_id=session_id,db=db)

@router.delete("/delete/{session_id}")

async def delete_session(session_id:int,db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):

    return await session_delete(session_id=session_id, user_id=current_user.id, db=db)

@router.get("/{session_id}")

def session_detail(request:Request, session_id:int,db:Session=Depends(get_db)):
    user = authenticate_user_from_cookie(request=request,db=db)
    if not user:
        return RedirectResponse(url="/auth/login", status_code= status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request, name="session_details.html", context={"request":request, "session_id":session_id})