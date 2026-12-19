from parsers.model_student_parser import model_parser
from Structure.Structure import fetch_ans,fetch_question,flatten_ans,flatten_Question,generate_mark_blueprint
from matching.evaluation_build import evaluation_builder_function
from matching.similarity import similarity_matrix_func
from matching.greedy_matching import greedy_matching
from db.database import db
from services.model_services import store_model_info,store_modelpaper_utility
from scoring.scoring_logic import mark_analysis,Ultimate_scoring_marks
from schemas.result_schema import ResultStore
from schemas.model_schema import ModelPaperCreate
from services.evaluation_services import evaluation_records
from api.results import store_result

#  ADD SESSION_ID PARAMETER TO EVALUATOR FUNCTIONN--->>>

def evaluator(model_text,student_text,question_marks,session_id,model_paper_filename,student_files,user_id):
    # Parsing
    model_structure = model_parser(model_text)
    result_data = {}
    model_flatten_ans = fetch_ans(model_structure)
    model_flat = flatten_Question(model_structure)
    marks_blueprint = generate_mark_blueprint(model_structure,question_marks)
    model_questions = fetch_question(model_flat)
    model_id =  store_modelpaper_utility(session_id_saved=session_id,data=ModelPaperCreate
    (session_id=session_id,paper_name="Test",model_docx_path=model_paper_filename,max_marks_blueprint=marks_blueprint,total_student=len(student_files)),db=db)
    db.flush()
    print('MODELFLATAND QUESTIONA',model_flat,"|| ", model_questions)
    model_paper_id = store_model_info(model_questions=model_questions,model_id_saved=model_id,model_answers=model_flatten_ans,marks_blueprint=marks_blueprint,db=db)

    # database_model_question = 
    # database_model_question = model_questions
    # global database_max_marks
    # database_max_marks = marks_blueprint
    # global database_model_ans
    # database_model_ans = model_flatten_ans
    # database_model_question = model_questions
    for i in range(len(student_text)):
        t_marks = 0


        student_structure = model_parser(student_text[i])
        # flatten
        student_flat = flatten_Question(student_structure)

        #  marks blueprint
        print("quesaltesj",question_marks)


        # fetching question 

        student_questions = fetch_question(student_flat)
        print('STUDENT QUESTIONFETCHINGGG',student_questions)

        # Combined Student sheet And model paper

        evaluation_sheet = evaluation_builder_function(marks_blueprint,model_structure,student_structure)
        print(evaluation_sheet)

        # Question Similarity and Best matching

        similarity_questions = similarity_matrix_func(model_questions,student_questions)
        Question_matching = greedy_matching(similarity_questions)

        # Marks Analysis And Distribution

        score_result = Ultimate_scoring_marks(model_flat,student_flat,evaluation_sheet,similarity_questions,Question_matching)
        result_data[f"Student{i+1}_Sheet"] = score_result
        #  ISSUEEE
        for k in result_data[f"Student{i+1}_Sheet"].keys():

          t_marks += result_data[f"Student{i+1}_Sheet"][k]["marks"]
        result_data[f"Student{i+1}_Sheet"]["total_marks_given"] = t_marks
        
        store_result(data=ResultStore(model_id=model_id,file_path=student_files[i].filename,session_id=session_id,evaluation_json=score_result,total_marks=result_data[f"Student{i+1}_Sheet"]["total_marks_given"]),db=db)
        print("scoreres",score_result)
    evaluation_records(db=db,user_id=user_id,session_id=session_id)
    db.commit()


    return result_data
    # return model_structure

model_tested = "Q.1 What is AI? \n Ans1: Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language. \n Q.2 What   is NLP? \n Ans2: Natural Language Processing (NLP) helps computer understand, interpret and produce human language. It studies language as data and develops a model that can analyze linguistic structure, meaning and context in both written and spoken communication. \n Q.3 Choose the correct option: \n a) What is full form of nlp? \n  Ans: Natural language processing. \n b) What is full form of AI? \n Ans: Artificial Intelligence."
student_tested = "Q.1 What  is AI? \n Ans1: Artificial Intelligence is a branch of mathematical that enables humans to simulate computer intelligence, such as learning from data, reasoning, problem-solving, and understanding movies. \n Q.2 What  is NLP? \n Ans2: Never luck passed (NLP) helps humans understand, interpret and produce computer language. It studies language as data and develops a model that can analyze linguistic structure, meaning and context in both written and spoken communication."

question_marks = {"Q.1":3,"Q.2":2,"Q.3":2}

# print(evaluator(model_tested,student_tested,question_marks))