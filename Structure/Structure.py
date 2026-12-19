import re
def generate_mark_blueprint(model_structure,question_marks):
    blueprint={}

    for q_key,data in model_structure.items():
        detect_question = re.match(r'(?i)^q?\.?(\d+)',q_key)
        if detect_question:
           number = detect_question.group(1)
           q_key = f'Q{number}'
           total_marks = question_marks.get(q_key,0)
           print(number)
               
           subparts = data["Subparts"]
           if not subparts:
                  blueprint[q_key] = int(total_marks)

           elif subparts:

                  count = len(subparts.keys())
                  print("no. of subparts:",count,type(count))
                  print("total-marks",type(total_marks))
                  
                  distributed_marks=int(total_marks)/count
                  for letter in subparts.keys():
                     blueprint[f"{letter}"] = distributed_marks

    print(blueprint)

            
    return blueprint



#  Flatten 

def flatten_Question(student_structure):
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
         list_ans[key] = structure[key]["Answer"]
         if structure[key]["Subparts"]:
            for i in structure[key]["Subparts"].keys():
               list_ans[i] = structure[key]["Subparts"][i]["Ans"]
            
   return list_ans
   
      

      


# print(fetch_question(flatten_student_structure(parse(student_text2))))
# print("fetched",fetch_ans(flatten_ans(model_parser(student_text2))))