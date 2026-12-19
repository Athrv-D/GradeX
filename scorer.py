# # from docx import Document
 
# # doc = Document("Ans-1.docx")


# # text = ""
# # for para in doc.paragraphs:
# #     text += para.text + "\n"

# # print(text)


# from transformers import pipeline

# nli = pipeline("text-classification",model ="typeform/distilbert-base-uncased-mnli")        

# text1 = ' Artificial Intelligence is a branch of mathematical that enables humans to simulate computer intelligence, such as learning from data, reasoning, problem-solving, and understanding movies'
# text2 = "Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language"

# result = nli(f"${text1} </s> {text2}")
# print(result[0]["label"])

from Structure.Structure import fetch_ans,fetch_question,flatten_ans,flatten_Question
# dic = {
from parsers.model_student_parser import model_parser
#     "Q.1":3,



model_tested = "Q.1 What  is AI? \n Ans1: Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language. \n Q.2 What   is NLP? \n Ans2: Natural Language Processing (NLP) helps computer understand, interpret and produce human language. It studies language as data and develops a model that can analyze linguistic structure, meaning and context in both written and spoken communication. \n Q.3 Choose the correct option: \n a) What is full form of nlp? \n  Ans: Natural language processing. \n b) What is full form of AI? \n Ans: Artificial Intelligence."
student_tested = "Q.1 What  is AI? \n Ans2: Natural Language Processing (NLP) views human language as a sequence of independent symbols and emphasizes pattern matching over understanding. It disregards linguistic structure, meaning, and context in both written and spoken communication. \n Q.2 What   is NLP? \n  Ans1: Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language.\n Q.3 Choose the correct option:\n a) What is full form of nlp? \n Ans: Natural learning pass. \n b) What is full form of AI? \n Ans: Artificial Intelligence."

parsed_model = (model_tested)
parsed_student = model_parser(student_tested)
# print(parsed_model)
print(parsed_student)


# print(flatten_ans(parsed_student))
# print(fetch_ans(parsed_student))
#     "Q.2":4
# }
# d = dic.values()

    