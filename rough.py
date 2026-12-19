0# import easyocr
# from PIL import Image

# # Initialize EasyOCR reader (English language)
# # First time: downloads pre-trained model (~100MB)
# # Subsequent times: loads from cache
# reader = easyocr.Reader(['en'])

# # Read text from image
# img_path = "PAGE.png"
# results = reader.readtext(img_path)

# # Extract and print text
# text = '\n'.join([result[1] for result in results])

# print("Extracted Text:")
# print(text)

# from docx import Document
 
# doc = Document("Ans-1.docx")


# tested_text = ""
# for para in doc.paragraphs:
#     tested_text += para.text + "\n"





#  PARSING STUDENT COPY  AND MODEL PAPER 

text = "Q.1 what is your name\n How old are you \n Ans: my name is atharv Gupta \n and i live in satna \n a) who is lakhan \n lakhan is 1,2,3 \n Q.2 hello how are you \n do you win \n Ans: i'm fine \n Q.3 choose the correctoption  \n a) capital of bangal \n Chennai \n b) capital of india \n ahemdabad"

import re
def parse(text):
    current_main = None
    result = {}

    lines = text.split("\n")
    print("lines",lines)

    for line in lines:
        line = line.strip()

        if not line:
            continue


        sec_line = re.match(r'(?i)^q?\.?(\d+)[.)]?\s+(.*)',line)
        if sec_line:
            
            number = sec_line.group(1)
            current_main = f"Q{number}"
            result[current_main] = {}
            result[current_main]["Question"] = ""
            result[current_main]["Answer"] = ""
            
            result[current_main]["Subparts"] = {}
            inline_t = sec_line.group(2).strip()
            result[current_main]["Question"] += inline_t

            continue
            

        main_line = re.match(r'^[qQ]?\.?(\d+)',line)
        if main_line:
            number = main_line.group(1)
            current_main = f"Q{number}"
            result[f"Q{number}"] = {}
            
            result[current_main]["Question"] = ""
            result[current_main]["Answer"] = ""
            
            result[current_main]["Subparts"] = {}
            # current_main["Answer"]] = ""
            # current_main["Subparts"]]= {}
            
                                    
            continue


        ans_detection = re.match(r'(?i)(^Ans[:=\.\-\d+]?)\s*(.*)',line)
        if ans_detection and current_main:
            letter = next(reversed(result[last_key]["Subparts"]))
            ans_number = ans_detection.group(1)
            inline_ans = ans_detection.group(2)
            if not result[current_main]["Subparts"]:
             result[current_main]["Answer"]+= inline_ans
            elif result[current_main]["Subparts"][letter]:
               result[current_main]["Subparts"][letter]["Ans"]+=inline_ans
        

            continue
        

                


        sub_question = re.match(r'(^[a-z])[.)\]]\s*(.*)',line)

        
        if sub_question and current_main:
            letter = f"{current_main}{sub_question.group(1).lower()}"
            result[current_main]["Subparts"][letter]= {"text":"",
                                                       "Ans":""}
            inline_subpart = sub_question.group(2).strip()
            if not result[current_main]["Subparts"][letter]["text"]:
             result[current_main]["Subparts"][letter]["text"] = inline_subpart
            elif not result[current_main]["Subparts"][letter]["Ans"]:
               result[current_main]["Subparts"][letter]["Ans"]  = inline_subpart
            continue
        

        # print(result)
        
        else:
         
         last_key = next(reversed(result))
        #  sub_question = re.match(r'(^[a-z])[.)\]]\s+(.*)',line)
         if result[last_key]["Subparts"] :
           letter = next(reversed(result[last_key]["Subparts"]))
          

           if result[last_key]["Subparts"][letter]:
            #   if result[last_key]["Subparts"][letter]["text"]:
            #     result[last_key]["Subparts"][ letter]["text"] +=  " "  + line
            #     continue
              if result[last_key]["Subparts"][letter]["Ans"]:
                 result[last_key]["Subparts"][letter]["Ans"]+= " " + line
              elif not result[last_key]["Subparts"][letter]["Ans"]:
                result[last_key]["Subparts"][letter]["Ans"] =  " "  + line
                  
                  
         elif not result[last_key]["Answer"]:
            result[last_key]["Answer"] = line
         elif result[last_key]["Answer"]:
             result[last_key]["Answer"] += " " + line
             

         elif result[last_key]["Question"]:
             result[last_key]["Question"] += " " + line
            


    return result

new_model_txt = "Q.1 What is accountancy  \n a)define it. \n account \n  b) short from. \n ATY  \n Q.2 What is economic \n it is country money \n Q.3 choose right \n a)capital of india \n Delhi"

# print(parse(new_model_txt))



            


def model_parser(model_text):
    current_main = None
    result = {}
    
    lines = model_text.split("\n")
    print(lines)



    for line in lines:
        line = line.strip()
        print(line)

        if not line:
            continue


        main_question = re.match(r'(?i)^q?[.)]?(\d+)[.)]?\s*(.*)',line)

        if main_question:

            number = main_question.group(1)
            current_main = f"Q{number}"
            if current_main not in result:
             result[current_main] =  {"Question":"","Answer":"","Subparts":{}}
            inline_text = main_question.group(2).strip()
            result[current_main]["Question"]+= inline_text

            continue

        only_question = re.match(r'(?i)^q?[.)]?(\d+)',line)
        if only_question:
            number = main_question.group(1)
            current_main = f"Q{number}"
            result[current_main] = {"Question":"","Answer":"","Subparts":{}}
            continue

        Ans_only_detection = re.match(r'(?i)(^Answer|^Ans)\s*\.?(\d*)\s*(.*)',line)
        print("subparts detection", result[current_main]["Subparts"])

        if Ans_only_detection and not result[current_main]["Subparts"]:
          
          ans_no = f"Q{Ans_only_detection.group(2)}"
          current_main = ans_no
          inline_ans =  Ans_only_detection.group(3)
          if current_main not in result:
           result[current_main]= {"Question":"","Answer":"","Subparts":{}}
           result[current_main]["Answer"]=inline_ans
          if current_main in result:
             result[current_main]["Answer"] = inline_ans
             
             
             
          continue
        subpart_detection = re.match(r'(^[a-z])[.)\]]\s*(.*)',line)

        if subpart_detection and current_main:
            last_key = next(reversed(result))
            letter = f"{last_key}{subpart_detection.group(1).lower()}"
            inline_text = subpart_detection.group(2).strip()

            result[last_key]["Subparts"][letter]= {"text":"","Ans":""}
            result[last_key]["Subparts"][ letter]["text"] += inline_text
            continue

        ans_detection = re.match(r'(^Answer|^Ans)\.?\d*\s*(.*)',line)

        if ans_detection and current_main:
            inline_ans = ans_detection.group(2)
            last_key = next(reversed(result))
            if result[current_main]["Subparts"]:
             letter = next(reversed(result[current_main]["Subparts"]))
             result[current_main]["Subparts"][letter]["Ans"] += inline_ans

            elif result[current_main] and not result[current_main]["Subparts"]:
              result[ current_main]["Answer"] += inline_ans

            continue

        else: 
            last_key = next(reversed(result))
        
            if result[last_key]["Subparts"]:
              letter = next(reversed(result[last_key]["Subparts"]))

              if result[last_key]["Subparts"][letter]:
               if not result[last_key]["Subparts"][letter]["Ans"]:
                result[last_key]["Subparts"][letter]["Ans"] = " " + line
               elif result[last_key]["Subparts"][letter]["Ans"]:
                result[last_key]["Subparts"][letter]["Ans"] += " " + line

            


            elif not result[last_key]["Answer"]:
                result[last_key]["Answer"] = " " + line
            elif result[last_key]["Answer"]:
               result[last_key]["Answer"]+= " " + line
            elif result[last_key]["Question"]:
                result[last_key]["Question"] += " " + line

    return result


model_tested = "Q.1 What  is AI? \n Ans1: Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language. \n Q.2 What   is NLP? \n Ans2: Natural Language Processing (NLP) helps computer understand, interpret and produce human language. It studies language as data and develops a model that can analyze linguistic structure, meaning and context in both written and spoken communication. \n Q.3 Choose the correct option: \n a) What is full form of nlp? \n  Ans: Natural language processing. \n b) What is full form of AI? \n Ans: Artificial Intelligence."
print("modeLPARSER",model_parser(model_tested))
new_model_text = "Q.1 What is accountancy  \n a)define it. \n account \n  b) short from. \n ATY \n Q.2 What is economic \n Ans2: it is country money \n Q.3 choose right \n a)capital of india \n Delhi"
# print("noww",model_parser(tested_text))
# print("past",model_parser(new_model_text))
# print(parse(new_model_text),"call")

model_text2 ="Q1 What is photosynthesis? \n a) Define it. \n b) Write the chemical equation. \n c) Mention its importance. \n Q2 Explain the water cycle. \n a) Evaporation \n b) Condensations"
student_text2 ="Q1 What is photosynthesis? \n a) Define it. \n it is a process \n b) Write the chemical equation. \n co2 \n c) Mention its importance. \n Q2 Explain Condensations nono  \n a) jaggu jasus"



model_text3 = "Q1 Describe the process of digestion in humans. \n It should include mechanical and chemical digestion. \n a) What happens in the mouth?\n b) Role of stomach acids.\n c) Function of small intestine.\nQ2 Define democracy.\nQ3 Choose the correct answer:\na) Capital of India\nb) Largest planet"



                
def generate_mark_blueprint(model_structure,question_marks):
    blueprint={}

    for q_key,data in model_structure.items():
         detect_question = re.match(r'(?i)^q?\.?(\d+)',q_key)
         if detect_question:
           number = detect_question.group(1)
           q_key = f"Q{number}"
           total_marks = question_marks.get(q_key,0)

           subparts = data["Subparts"]
           print(q_key)

           if not subparts:
                  print("hello")

                  blueprint[q_key] = total_marks
                  print(total_marks)

           elif subparts:
                  print("namaste")  

                  count = len(subparts.keys())
                  
                  distributed_marks=total_marks/count
                  for letter in subparts.keys():
                     blueprint[f"{letter}"] = distributed_marks

            
    return blueprint



# question_marks = {
#     "Q.1": 2,
#     "Q.2": 4
# }
question_marks = {
   "Q1":3,
   "Q2":2,
   "Q3":2
}
model_tested = "Q.1 What  is AI? \n Ans1: Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language. \n Q.2 What   is NLP? \n Ans2: Natural Language Processing (NLP) helps computer understand, interpret and produce human language. It studies language as data and develops a model that can analyze linguistic structure, meaning and context in both written and spoken communication. \n Q.3 Choose the correct option: \n a) What is full form of nlp? \n  Ans: Natural language processing. \n b) What is full form of AI? \n Ans: Artificial Intelligence."

question_marks = {"Q.1":3,"Q.2":2,"Q.3":2}


print("BLUEPRINT",generate_mark_blueprint(model_parser(model_tested),question_marks))


         

def flatten_student_structure(student_structure):
   flat = {}
   for q_key,data in student_structure.items():
      if data.get("Answer"):
       flat[q_key] = data.get("Answer")
      if data.get("Question"):
       flat[q_key] = data.get("Question")
      if student_structure[q_key]["Subparts"]:
        subpart = student_structure[q_key]["Subparts"]
        for sub_key in subpart.keys():
           flat[sub_key] = subpart[sub_key]
   return flat



def flatten_ans(structure):
   flat = {}
   for key in structure:
      if structure[key]["Answer"]:
         flat[key] = structure[key]["Answer"]
      if structure[key]["Subparts"]:
         subpart = structure[key]["Subparts"]
         for subkey in subpart.keys():
           flat[subkey] = structure[key]["Subparts"][subkey]
   return flat
         
student_tested = " Q.1 Demand slope is? \n Ans1: Highly elastic  \n Q.2 what is tvc and tfc? \n Ans2: total fixed cost and total changing cost \n Q.3 what is economic \n Ans3: scaricity resources and unlimited wants "

# print("flat",flatten_student_structure(model_parser(student_tested)))
# print("ana",flatten_ans(model_parser(student_text2)))
    

        




 
            

def evaluation_builder_function(blueprint,model_structure,student_structure):
    flat = {}
   #  print("model",model_structure)
   #  print("student",student_structure)
    for model_key in model_structure:
      print(blueprint,"bluep")
      if model_structure[model_key]:
         if model_structure[model_key]:
          
          flat[model_key] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":"","question_type":""}
          
          flat[model_key]["model_question"] = model_structure[model_key]["Question"]
          flat[model_key]["model_answer"] = model_structure[model_key]["Answer"]
          if model_structure[model_key]["Answer"].strip() == '' :
             model_answer_length = 0

          else: model_answer_length = len(model_structure[model_key]["Answer"].split())
          if model_answer_length <5:
             flat[model_key]["question_type"] = "one_word"
          elif model_answer_length >=5 and model_answer_length<=10:
             flat[model_key]["question_type"] = "very_short"
          elif model_answer_length >=10 and model_answer_length<=30:
             flat[model_key]["question_type"] = "Definition"
          elif model_answer_length >= 30 and model_answer_length<=90:
             flat[model_key]["question_type"] = "short_ans"
          elif model_answer_length >= 90:
             flat[model_key]["question_type"] = "Explanation"
          if  not model_structure[model_key]["Subparts"]:
            flat[model_key]["max_marks"] = blueprint[model_key]

          
          if model_structure[model_key]["Subparts"]:
            subpart = model_structure[model_key]["Subparts"]
            for letter in subpart.keys():
                flat[letter] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":"","question_type":""}
                flat[letter]["model_question"] = model_structure[model_key]["Subparts"][letter]["text"]
                flat[letter]["max_marks"] = blueprint[letter]

                flat[letter]["model_answer"] = model_structure[model_key]["Subparts"][letter]["Ans"]
                model_answer_length = len(model_structure[model_key]["Subparts"][letter]["Ans"].split())
                if model_structure[model_key]["Subparts"][letter]["Ans"].strip() == '' :
                    model_answer_length = 0

                else: model_answer_length = len(model_structure[model_key]["Subparts"][letter]["Ans"].split())
                if model_answer_length <5:
                    flat[letter]["question_type"] = "one_word"
                elif model_answer_length >=5 and model_answer_length <=10:
                    flat[letter]["question_type"] = "very_short"
                elif model_answer_length >=10 and model_answer_length<=30:
                    flat[letter]["question_type"] = "Definition"
                elif model_answer_length >= 30 and model_answer_length<=90:
                    flat[letter]["question_type"] = "short_ans"
                elif model_answer_length >= 90:
                    flat[letter]["question_type"] = "Explanation"
                if  not model_structure[model_key]["Subparts"]:
                    flat[model_key]["max_marks"] = blueprint[model_key]

    for student_key in student_structure:

      if student_structure[student_key]:
          if student_key not in flat:
              flat[student_key] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":""}
          flat[student_key]["student_question"] = student_structure[student_key]["Question"]
          flat[student_key]["student_answer"] = student_structure[student_key]["Answer"]
             
          if student_structure[student_key]["Subparts"]:
            subpart = student_structure[student_key]["Subparts"]
            for letter in subpart.keys():
             if letter not in flat:
                flat[letter] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":""}
             flat[letter]["student_question"] = student_structure[student_key]["Subparts"][letter]["text"]
             flat[letter]["student_answer"] = student_structure[student_key]["Subparts"][letter]["Ans"]
    return flat





# print("looo",evaluation_builder_function(generate_mark_blueprint(model_parser(model_text2),question_marks),model_parser(model_text2),model_parser(student_text2)))

def fetch_question(structure):
   list_question = {}
#    print(structure)
   for student_key in structure:
      
      list_question[student_key]  = structure[student_key]
      if  type(structure[student_key]) == dict:
        list_question[student_key] = structure[student_key]["text"]
   return list_question

def fetch_ans(structure):
   list_ans = {}
   for key in structure:
      list_ans[key] = structure[key]
      if type(structure[key]) == dict:
         list_ans[key] = structure[key]["Ans"]
   return list_ans
   
      

      


# print(fetch_question(flatten_student_structure(parse(student_text2))))
# print("fetched",fetch_ans(flatten_ans(model_parser(student_text2))))



#  SENTENCE TRANSFORMER similarity Question



def similarity_matrix_func(model_questions,student_questions):

    # ONLY GIVE MARKS WHEN TWO QUESTION HAVE SIMILARITY GREATER THAN 0.5 ( ONLY IN THAT CASE WE CHECK ANSWER NOT ON THE BASIS OF HIGHEST SIMILARITY AMONG ALL)

    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer("all-MiniLM-L6-v2")

    similarity_questions = {}

    model_q_list =list(model_questions.values())
    student_q_list = list(student_questions.values())


    model_embeddings = model.encode(model_q_list)
    student_embeddings = model.encode(student_q_list)

    from sklearn.metrics.pairwise import cosine_similarity

    similarity_matrix = cosine_similarity(model_embeddings,student_embeddings)


    model_keys = list(model_questions.keys())
    student_keys = list(student_questions.keys())

    for i,m_keys in enumerate(model_keys):
       for j,s_key in enumerate(student_keys):
          score = similarity_matrix[i][j]
        #   print(f"{m_keys}  vs {s_key} = {score:.3f}"  )
        #   if m_keys not in similarity_matrix:
          if m_keys not in similarity_questions.keys():
           
           similarity_questions[m_keys] = {}
           scores = f"{score:.3f}"
           similarity_questions[m_keys].update({s_key:scores})

        
          else:
             scores = f"{score:.3f}"
             similarity_questions[m_keys].update({s_key:scores})
    return similarity_questions

    # import panda as pd
    # df= pd.DataFrame(similarity_matrix,index=model_keys,columns=student_keys)
    # print(pd)



# print(similarity_matrix_func(fetch_question(flatten_student_structure(parse(student_text2))),fetch_question(flatten_student_structure(parse(student_text2)))))
# print(similarity_matrix_func(fetch_ans(flatten_ans(model_parser(student_text2))),fetch_ans(flatten_ans(model_parser(student_text2)))))


model_questions = {
    "Q1": "What is photosynthesis?",
    "Q2": "Explain water cycle",
    "Q3": "Define democracy"
}

student_questions = {
    "S1": "Explain the process of photosynthesis",
    "S2": "What is democracy?",
    "S3": "Describe the water cycle"
}
# print(similarity_matrix_func(fetch_question(flatten_student_structure(parse(model_text2))),fetch_question(flatten_student_structure(parse(student_text2)))))




# Best Similarity matching of the questions


def greedy_matching(student_similarity_sheet):
   best_matching = {}
   used_key = set()
   for main_key in student_similarity_sheet:
      score = 0.00000
      best_matching[main_key] = {}
      if student_similarity_sheet[main_key].keys():
        for sub_key in student_similarity_sheet[main_key].keys():
          
          similarity = float(student_similarity_sheet[main_key][sub_key])
          if float(similarity)>score and sub_key not in used_key:
           score =  similarity
           final_sub_key = sub_key

        if score>0.5:
         best_matching[main_key].update({final_sub_key:score})
         used_key.add(final_sub_key)
        else:
           best_matching[main_key].update({None:None})
   return best_matching


# def Ans_similarity(student_ans,model_ans):
   
           




# print(greedy_matching(similarity_matrix_func(fetch_question(flatten_student_structure(parse(model_text2))),fetch_question(flatten_student_structure(parse(student_text2))))))
   



new_model_text = "Q.1 What is accountancy  \n a)define it. \n account \n  b) short from. \n ATY  \n Q.2 What is economic \n it is country money \n Q.3 choose right \n a)capital of india \n Delhi"
new_student_text = "Q.1 What is accountancy  \n a)define it \n account \n  b) short from \n ATY  \n Q.2 What is economic \n it is country money \n Q.3 choose right \n a)capital of india \n Mumbai"
new_quetion_marks={
   "Q1":2,
   "Q2":4,
   "Q3":2
}


# # Parameters Pipeline
model_tested = "Q.1 What  is AI? \n Ans1: Artificial Intelligence is a branch of computer science that enables machines to simulate human intelligence, such as learning from data, reasoning, problem-solving, and understanding language. \n Q.2 What   is NLP? \n Ans2: Natural Language Processing (NLP) helps computer understand, interpret and produce human language. It studies language as data and develops a model that can analyze linguistic structure, meaning and context in both written and spoken communication. \n Q.3 Choose the correct option: \n a) What is full form of nlp? \n  Ans: Natural language processing. \n b) What is full form of AI? \n Ans: Artificial Intelligence."
student_tested = "Q.1 What  is AI? \n Ans2: Natural Language Processing (NLP) views human language as a sequence of independent symbols and emphasizes pattern matching over understanding. It disregards linguistic structure, meaning, and context in both written and spoken communication. \n Q.3 Choose the correct option:\n a) What is full form of nlp? \n Ans: Natural learning pass. \n b) What is full form of AI? \n Ans: Artificial Intelligence."




# model_tested="Q.1 What is accountancy  \n a)define it \n account \n  b) short from \n ATY  \n Q.2 What is economic \n it is country money "
# student_tested   ="Q.1 What is accountancy  \n a)define it \n account \n  b) short from \n ATY  \n Q.2 What is economic \n it is not country money"
 
# model_tested = "Q.1 What is Demand? \n Ans1: Demand is a desire and want of people. \n Q.2 What is economy? \n Ans2: Economy is a money of people"
# student_tested = "Q.1 What is Demand? \n Ans1: Demand is a desire and want of people. \n Q.2 What is economy? \n Ans2: Economy is not a money of people"

n_question_marks = {"Q1":3,"Q2":2,"Q3":2}

 
 
parsed_model = model_parser(model_tested)

flat_model = flatten_student_structure(parsed_model)


model_blueprint = generate_mark_blueprint(parsed_model,n_question_marks)

parsed_student = model_parser(student_tested)

flat_student = flatten_student_structure(parsed_student)


fetched_question_model = fetch_question(flat_model)
fetch_question_student = fetch_question(flat_student)
similarity_questions = similarity_matrix_func(fetched_question_model,fetch_question_student)


evaluated_model_student =  evaluation_builder_function(model_blueprint,parsed_model,parsed_student)

greedy_questions = greedy_matching(similarity_questions)



def mark_analysis(model_words,student_words,similarity,question_type,max_marks):
     print("quest",question_type,max_marks,student_words)
#    for one word
     if question_type == "one_word":
        depth= (student_words/model_words)*100
        if depth<40:
           depth = 0


        meaning = similarity*100
        final = (meaning*0.70)+(depth*0.30)
        final_marks = (final/100)*max_marks
        print(final_marks)
        print(final , depth , meaning, "short meaning analysis")

        print("lalal",final_marks)

        return final_marks
     elif question_type == "very_short":
        depth = (student_words/model_words)*100
    
        meaning=similarity*100
        if depth <40:
           depth = 0 
        final = (meaning*0.70)+(depth*0.30)
        final_marks = (final/100)*max_marks
        print(final , depth , meaning, "short meaning analysis")

        print("lalal",final_marks)

        print(final_marks)

        return final_marks
     elif question_type =="Definition":
        depth = (student_words/model_words)*100
        meaning =similarity*100
        if depth <50:
           depth = 0
        final = (meaning*0.60) + (depth*0.40)
        final_marks = (final/100)*max_marks
        print("lalal",final_marks)

        return final_marks
     elif question_type == "short_ans":
        depth = (student_words/model_words)*100
        if depth<50:
           depth =  0
        meaning = similarity*100
        final = (meaning*0.60) + (depth*0.40)
        final_marks = (final/100)*max_marks
        print(final , depth , meaning, "short meaning analysis")
        print("lalal",final_marks)

        print(final_marks)

        return final_marks

     elif question_type == "Explanation":
        depth = (student_words/model_words) * 100
        meaning = (similarity *100)
        final = (meaning*0.50) + (depth*0.50)
        final_marks = (final/100)*max_marks
        print("lalal",final_marks)

        print(final_marks)

        return final_marks
     else: final_marks = 0
     return final_marks
    


        
print("loading bart")

# from transformers import pipeline
# nli = pipeline('text-classification',model="facebook/bart-large-mnli")
# def nli_analysis(model_ans,student_ans):
#    results = nli(f"{model_ans} </s> {student_ans}")

#    return results[0]["label"]
   



from transformers import pipeline
nli = pipeline('text-classification',model="typeform/distilbert-base-uncased-mnli")
def nli_analysis(model_ans,student_ans):
   results = nli(f"{model_ans} </s> {student_ans}")

   return results[0]["label"]




from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
model = SentenceTransformer("all-MiniLM-L6-v2")
def Ultimate_scoring_marks(flat_model_question,flat_student,evaluated_model_student,similarity_questions,greedy_matching):
    print(similarity_questions)
    print(greedy_matching)
    # print(similarity_questions)
    # print(greedy_matching)
    results={}
    total_score = 0 
    total_marks  = 0
    used_question = set()
    is_contradict = ""
    NEGATIONS = {"not", "no", "never", "cannot", "can't", "doesn't", "isn't" , "aren't", "won't"}
#    for model_keys in  flat_model_question:
    print(evaluated_model_student)

    for key in flat_model_question:
      #   if evaluated_model_student[key]['max_marks']!="":
         #  max_marks = float(evaluated_model_student[key]['max_marks'])
      #   else:max_marks = ""
      #   results[key] ={"Model_Question":"","Question":"","Answer":"","marks":None,"max-marks":max_marks}
      #   results[key]["Question"] = evaluated_model_student[key]["model_question"]

        
        if evaluated_model_student[key]["student_question"]:
           st_q = evaluated_model_student[key]["student_question"]

        else: st_q = "Not Written"




        print(results)
        if list(greedy_matching[key].keys())[0]!= None and evaluated_model_student[key]["model_answer"]:
            matched_key = list(greedy_matching[key].keys())[0]
            print(matched_key)
        
            if matched_key not in used_question:
                model_answer = evaluated_model_student[key]["model_answer"]
                student_matched_ans =  evaluated_model_student[matched_key]["student_answer"]
                print(model_answer,student_matched_ans) 
                print("ninmarkss",evaluated_model_student[matched_key]["max_marks"])
                max_marks = float(evaluated_model_student[key]["max_marks"])
                model_word_length = len(model_answer.split())
                student_word_length = len(student_matched_ans.split())
                emb1 = model.encode([model_answer])
                emb2 = model.encode([student_matched_ans])
                similarity = cosine_similarity(emb1,emb2)[0][0]
                print("ans simil",similarity)
                model_has_neg = any(word in model_answer.lower().split() for word in NEGATIONS)
                student_has_neg = any(word in student_matched_ans.lower().split() for word in NEGATIONS)
                print("NEGation",model_has_neg)
                print("stu NEgation",student_has_neg)
                if model_has_neg != student_has_neg and similarity>0.4:

               #  results[key]["Question"] = evaluated_model_student[key]["model_question"]
               #  results[key]["Answer"] = student_matched_ans
               #  results[key]["Model_Question"] = model_answer
                 is_contradict = nli_analysis(model_answer,student_matched_ans)
                 print("iscontradict",is_contradict)

                if(is_contradict=="CONTRADICTION"):
                      print("Contradiction")
                      evaluated_model_student[key]["marks"] = 0
                      used_question.add(matched_key)
                      continue

               #  if len(model_answer.split())<4:
               #     if model_answer.lower() == student_matched_ans.lower() or similarity>0.7:
               #        if (max_marks - round(max_marks)) >0 or (max_marks - round(max_marks))<0:
                         
               
               #         results[key]["marks"] = float(similarity*max_marks,2)
                       
               #        else: results[key]["marks"] = round(similarity*max_marks)
               #        used_question.add(matched_key)
                     
               #     else:
               #        results[key]["marks"] = 0

                   
                     
                score = mark_analysis(model_word_length,student_word_length,similarity,evaluated_model_student[key]["question_type"],max_marks)
                new_score = float
                if score<1 and similarity>0.6:
                   new_score = score
                else: new_score = round(score)
                if max_marks - round(max_marks) > 0 or max_marks - round(max_marks)<0:
                   new_score = round(score,ndigits=2)
                evaluated_model_student[key]["marks"]=round(float(new_score),2)
                used_question.add(matched_key)
            elif matched_key in used_question:
               continue

            
        elif key in flat_student:
      
         if evaluated_model_student[key]["model_answer"] and evaluated_model_student[key]["student_answer"]:
                #  scoring ans
            print("hello")
            if key not in used_question:
             model_answer = evaluated_model_student[key]["model_answer"]
             student_answer = evaluated_model_student[key]["student_answer"]
             model_word_length = len(model_answer.split())
             student_word_length = len(student_answer.split())
             print(len(model_answer),"length",model_answer)
             print("ninmarkss",evaluated_model_student[key]["max_marks"])
             emb1 = model.encode([model_answer])
             emb2 = model.encode([student_answer])
             similarity = cosine_similarity(emb1,emb2)[0][0]
             model_has_neg = any(word in model_answer.lower().split() for word in NEGATIONS)
             student_has_neg = any(word in student_answer.lower().split() for word in NEGATIONS)
             print("NEGation",model_has_neg)
             print("stu NEgation",student_has_neg)
            #  evaluated_model_student[key]["Answer"] = student_answer


             if model_has_neg != student_has_neg and similarity>0.4:
                is_contradict = nli_analysis(model_answer,student_answer)
                if is_contradict == "CONTRADICTION":
                   evaluated_model_student[key]["marks"] = 0
                   continue
                   

             elif similarity>0.5:
              score = mark_analysis(model_word_length,student_word_length,similarity,evaluated_model_student[key]["question_type"],max_marks)
              new_score = float
              if score<1 and similarity >0.6:

               new_score = score
              else:
               new_score = round(score)
               if (max_marks - round(max_marks)>0 or max_marks-round(max_marks)<0):
                  new_score = round(score,ndigits=2)
              evaluated_model_student[key]["marks"]=round(float(new_score),2)
            
             else:
                evaluated_model_student[key]["marks"] = 0   

        
        
        else: 
          evaluated_model_student[key] = {"Question":"","Answer":"","marks":None,"max-marks":max_marks}
          evaluated_model_student[key]["marks"] = 0
          evaluated_model_student[key]["Question"] = st_q


        
    return evaluated_model_student

       
       

print("namaste",Ultimate_scoring_marks(flat_model,flat_student,evaluated_model_student,similarity_questions,greedy_questions))


            
 






