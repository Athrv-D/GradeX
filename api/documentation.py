from fastapi import APIRouter,Request, Depends, status
from core.templates import templates
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse
from db.database import get_db
from security.security import authenticate_user_from_cookie

router = APIRouter(prefix="/documentation", tags=['Documentation'])


@router.get("/",name="documentation")
def documentation_page(request:Request,db:Session=Depends(get_db)):
    user = authenticate_user_from_cookie(request=request,db=db)
    if not user:
        return RedirectResponse(url="auth/login",status_code=status.HTTP_303_SEE_OTHER)

    
    return templates.TemplateResponse(request=request, name="documentation.html",context={"request":request, "user":user})          