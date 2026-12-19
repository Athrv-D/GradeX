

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

