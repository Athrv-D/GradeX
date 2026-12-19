from fastapi import APIRouter, Request, Depends
from db.database import get_db
from security.security import authenticate_user_from_cookie
from core.templates import templates
from sqlalchemy.orm import Session


router = APIRouter(tags=['Home'])


@router.get("/",name="home") 

def home_page(request:Request,db:Session=Depends(get_db)):
    user = authenticate_user_from_cookie(request=request,db=db)
    return templates.TemplateResponse(request=request,name="home.html" , context={"request":request,"user":user})