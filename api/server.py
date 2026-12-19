from fastapi import FastAPI, File, UploadFile , HTTPException,File,Form, Depends
from typing import List
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from api.auth import router as auth_router
from api.session import router as session_router,create_session,SessionCreate
from api.results import router as result_router
from api.documentation import router as documentation_router
from api.analytics import router as analytics_router
from db.database import db
from api.home import router as home_router
from api.dashboard import router as dashboard_router
from fastapi import Request
from config import settings
from core.templates import templates
from db.models import User
from services.evaluation_services import process_file,max_marks_ui
from pipeline.evaluator import evaluator
from security.security import get_current_user
from api.model_paper import store_modelpaper,ModelPaperCreate,router as model_paper_router
import json

app = FastAPI()
app.include_router(auth_router)
app.include_router(home_router)
app.include_router(dashboard_router)
app.include_router(analytics_router)
app.include_router(model_paper_router)
app.include_router(session_router)
app.include_router(result_router)
app.include_router(documentation_router)

app.add_middleware(
 CORSMiddleware,
 allow_origins=['http://127.0.0.1:5500'],
 allow_credentials = True,
 allow_methods=["*"],
 allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="UI"),name="static")

# model_tested = "Q.1 what is economic \n scarcity resources and unlimited wants \n Q.2 Demand slope is? \n highly elastic \n Q.3 What is tfc and tvc \n total fixed cost and total variable cost"
# student_tested = "Q.1 Demand slope is? \n Ans1: Highly elastic  \n Q.2 what is tvc and tfc? \n Ans2: total fixed cost and total changing cost \n Q.3 what is economic \n Ans3: scaricity resources and unlimited wants"
# question_marks= {
#     "Q.1":2,
#     "Q.2":4,
#     "Q.3":2
# }


@app.get('/')
def home(request:Request):
 return templates.TemplateResponse({
  "dashboard.html",
  {
   "request":request,
   "google_client_id":settings.GOOGLE_CLIENT_ID
  }
 })


@app.post('/input')
async def input_paper(question_marks:str = Form(...), model_paper:UploadFile = File(...), student_paper:List[UploadFile] = File(...),current_user:User=Depends(get_current_user)):
 print(f"Model Paper Name: {model_paper.filename}")
 print(f"student paper length:{student_paper}")

 return{
  "status":"success",
  "model_recevied":model_paper.filename,
  "student_received":student_paper,
  "message":"Both files processed successfully",
  "dataaa": await process_file(question_marks=question_marks,model_paper=model_paper,student_paper=student_paper,user_id=current_user.id)
 }
@app.post('/submit')

async def input_marks(model_paper:UploadFile=File(...),student_paper:UploadFile=File(...),user:User=Depends(get_current_user)):
 return  await max_marks_ui(user_id=user.id,model_paper=model_paper)

@app.get("/evaluation")

def evaluation_page(request:Request):
 return templates.TemplateResponse(
 request=request, name="evaluation.html", context={"request":request}
 )
 


 

 

