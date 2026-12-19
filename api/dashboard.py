from fastapi import APIRouter,Depends,Request,HTTPException, status
from sqlalchemy.orm import Session
from db.database import get_db
from services.dashboard_services import dashboard_statistics
from api.auth import login_page
from schemas.dashboard_schema import DashboardSummary
from core.templates import templates
from db.models import User
from security.security import authenticate_user_from_cookie, get_current_user
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/dashboard",tags=["Dashboard"])

@router.get("/",name="dashboard")
def dashboard_page(request:Request,db:Session=Depends(get_db)):
    token = authenticate_user_from_cookie(request,db)
    print(token,"routee")
    if not token:
       return RedirectResponse(url="/auth/login",status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(request=request,name="dashboard.html",context={"request":request,"token":token})

@router.get("/summary", tags=["Dashboard"],response_model=DashboardSummary)
def home_statistics(db:Session=Depends(get_db), current_user:User=Depends(get_current_user)):
    return  dashboard_statistics(db=db,user_id=current_user.id)

