import io
from fastapi import FastAPI
from pipeline.evaluator import evaluator
from fastapi import Request
from fastapi.templating import Jinja2Templates
from config import settings


app = FastAPI()
# INPUT FROM USER 
templates = Jinja2Templates(directory="templates")
student_tested = "Q.1 Demand slope is? \n Ans1: Highly elastic  \n Q.2 what is tvc and tfc? \n Ans2: total fixed cost and total changing cost \n Q.3 what is economic \n Ans3: scaricity resources and unlimited wants"
model_tested = "Q.1 what is economic \n scarcity resources and unlimited wants \n Q.2 Demand slope is? \n highly elastic \n Q.3 What is tfc and tvc \n total fixed cost and total variable cost"

question_marks= {
    "Q.1":2,
    "Q.2":4,
    "Q.3":2
}

@app.get("/")
def home(request:Request):
    return templates.TemplateResponse("index.html",{"request":request,"google_client_id":settings.GOOGLE_CLIENT_ID})



# print(evaluator(model_tested,student_tested,question_marks))

def parse_sheet_docx(file_bytes):
    from docx import Document
    doc_file = io.BytesIO(file_bytes)
    doc = Document(doc_file)

    text = ""   
    for para in doc.paragraphs:
        print(para.text,"finish")
        if para.text == " ":
            continue
        text+= para.text + "\n"
    return text



def parse_sheet(doc):

    from docx import Document
    
    doc = Document(f"{doc}")


    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"

    return text 

