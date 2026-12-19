def evaluation_builder_function(blueprint,model_structure,student_structure):
    flat = {}
    print("model",model_structure)
    print("student",student_structure)
    for model_key in model_structure:
      if model_structure[model_key]:
         if model_structure[model_key]:
          
          flat[model_key] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":0,"marks":0,"question_type":0}
          
          flat[model_key]["model_question"] = model_structure[model_key]["Question"]
          flat[model_key]["model_answer"] = model_structure[model_key]["Answer"]
          if model_structure[model_key]["Answer"].strip() == '' :
             model_answer_length = 0

          else: model_answer_length = len(model_structure[model_key]["Answer"].split())
          if model_answer_length <5 and model_answer_length>0:
             flat[model_key]["question_type"] = "one_word"
          elif model_answer_length >=5 and model_answer_length<=10:
             flat[model_key]["question_type"] = "very_short"
          elif model_answer_length >=10 and model_answer_length<=30:
             flat[model_key]["question_type"] = "Definition"
          elif model_answer_length >= 30 and model_answer_length<=90:
             flat[model_key]["question_type"] = "short_ans"
          elif model_answer_length >= 90:
             flat[model_key]["question_type"] = "Explanation"
          else: flat[model_key]["question_type"] = "Header Question"
          
          if  not model_structure[model_key]["Subparts"]:
            flat[model_key]["max_marks"] = blueprint[model_key]

          
          if model_structure[model_key]["Subparts"]:
            subpart = model_structure[model_key]["Subparts"]
            for letter in subpart.keys():
                flat[letter] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":0,"question_type":"","marks":0}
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
              flat[student_key] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":0,"marks":0}
          flat[student_key]["student_question"] = student_structure[student_key]["Question"]
          flat[student_key]["student_answer"] = student_structure[student_key]["Answer"]
             
          if student_structure[student_key]["Subparts"]:
            subpart = student_structure[student_key]["Subparts"]
            for letter in subpart.keys():
             if letter not in flat:
                flat[letter] = {"model_question":"","model_answer":"","student_answer":"","student_question":"","max_marks":0,"marks":0}
             flat[letter]["student_question"] = student_structure[student_key]["Subparts"][letter]["text"]
             flat[letter]["student_answer"] = student_structure[student_key]["Subparts"][letter]["Ans"]
    return flat





# print("looo",evaluation_builder_function(generate_mark_blueprint(model_parser(model_text2),question_marks),model_parser(model_text2),model_parser(student_text2)))