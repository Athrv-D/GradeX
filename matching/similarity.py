
from sklearn.metrics.pairwise import cosine_similarity

from scoring.model_loader import get_embedding_model


def similarity_matrix_func(model_questions, student_questions):
    # Only consider matches when question similarity > 0.5
    similarity_questions = {}

    model_q_list = list(model_questions.values())
    student_q_list = list(student_questions.values())

    if not model_q_list or not student_q_list:
        return similarity_questions

    model = get_embedding_model()
    model_embeddings = model.encode(model_q_list)
    student_embeddings = model.encode(student_q_list)

    similarity_matrix = cosine_similarity(model_embeddings, student_embeddings)

    model_keys = list(model_questions.keys())
    student_keys = list(student_questions.keys())

    for i, m_keys in enumerate(model_keys):
        similarity_questions[m_keys] = {}
        for j, s_key in enumerate(student_keys):
            score = similarity_matrix[i][j]
            similarity_questions[m_keys][s_key] = f"{score:.3f}"

    return similarity_questions

   


# print(similarity_matrix_func(fetch_question(flatten_student_structure(parse(student_text2))),fetch_question(flatten_student_structure(parse(student_text2)))))