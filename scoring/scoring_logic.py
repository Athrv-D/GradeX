import re

from sklearn.metrics.pairwise import cosine_similarity

from scoring.model_loader import get_embedding_model, get_nli_pipeline

NEGATIONS = {
    "no",
    "not",
    "can't",
    "aren't",
    "doesn't",
    "isn't",
    "shouldn't",
    "hasn't",
    "won't",
    "cannot",
    "never",
    "don't",
    "didn't",
    "wasn't",
    "weren't",
    "neither",
    "nor",
}

MIN_SEMANTIC_THRESHOLD = 0.40


def has_negation(text: str) -> bool:
    tokens = set(re.findall(r"[a-z']+", (text or "").lower()))
    return bool(tokens & NEGATIONS)


def classify_question_type(word_count: int) -> str:
    if word_count <= 0:
        return "Header Question"
    if word_count <= 4:
        return "one_word"
    if word_count <= 10:
        return "very_short"
    if word_count <= 30:
        return "Definition"
    if word_count <= 90:
        return "short_ans"
    return "Explanation"


def nli_analysis(model_ans: str, student_ans: str) -> str:
    if not (model_ans or "").strip() or not (student_ans or "").strip():
        return "NEUTRAL"
    nli = get_nli_pipeline()
    results = nli(
        {"text": model_ans, "text_pair": student_ans},
        truncation=True,
        max_length=512,
    )
    if isinstance(results, list) and results:
        return str(results[0].get("label", "NEUTRAL")).upper()
    if isinstance(results, dict):
        return str(results.get("label", "NEUTRAL")).upper()
    return "NEUTRAL"


def mark_analysis(model_words, student_words, similarity, question_type, max_marks):
    max_marks = float(max_marks or 0.0)
    if max_marks <= 0 or model_words <= 0 or student_words <= 0:
        return 0.0

    similarity = max(0.0, min(1.0, float(similarity)))
    # Hard semantic relevance gate: prevent irrelevant/gibberish answers from earning depth marks
    if similarity < MIN_SEMANTIC_THRESHOLD:
        return 0.0

    depth = min(student_words / model_words, 1.0) * 100.0
    meaning = similarity * 100.0

    if question_type == "one_word":
        if depth < 40:
            depth = 0.0
        if meaning < 50:
            return 0.0
        final = (meaning * 0.80) + (depth * 0.20)
    elif question_type == "very_short":
        if depth < 40:
            depth = 0.0
        if meaning < 50:
            return 0.0
        final = (meaning * 0.70) + (depth * 0.30)
    elif question_type == "Definition":
        if depth < 50:
            depth = 0.0
        if meaning < 50:
            return 0.0
        final = (meaning * 0.65) + (depth * 0.35)
    elif question_type == "short_ans":
        if depth < 50:
            depth = 0.0
        if meaning < 55:
            return 0.0
        final = (meaning * 0.65) + (depth * 0.35)
    elif question_type == "Explanation":
        if depth < 40:
            depth = 0.0
        if meaning < 45:
            return 0.0
        final = (meaning * 0.65) + (depth * 0.35)
    else:
        return 0.0

    final_marks = (final / 100.0) * max_marks
    return max(0.0, min(max_marks, final_marks))


def score_single_subjective_answer(
    model_answer: str,
    student_answer: str,
    max_marks: float,
) -> dict:
    max_marks = float(max_marks or 0.0)
    model_clean = (model_answer or "").strip()
    student_clean = (student_answer or "").strip()

    model_words = len(model_clean.split())
    student_words = len(student_clean.split())
    question_type = classify_question_type(model_words)

    if max_marks <= 0 or model_words == 0 or student_words == 0:
        return {
            "marks": 0.0,
            "similarity": 0.0,
            "question_type": question_type,
            "is_contradiction": False,
            "needs_review": False,
        }

    embed_model = get_embedding_model()
    embeddings = embed_model.encode([model_clean, student_clean])
    raw_sim = float(cosine_similarity([embeddings[0]], [embeddings[1]])[0][0])
    similarity = max(0.0, min(1.0, raw_sim))

    is_contradiction = False
    if similarity >= MIN_SEMANTIC_THRESHOLD:
        nli_label = nli_analysis(model_clean, student_clean)
        if nli_label == "CONTRADICTION":
            is_contradiction = True
            return {
                "marks": 0.0,
                "similarity": round(similarity, 4),
                "question_type": question_type,
                "is_contradiction": True,
                "needs_review": True,
            }

    raw_score = mark_analysis(
        model_words=model_words,
        student_words=student_words,
        similarity=similarity,
        question_type=question_type,
        max_marks=max_marks,
    )
    clamped_marks = round(max(0.0, min(max_marks, raw_score)), 2)
    needs_review = is_contradiction or (0.35 <= similarity <= 0.65)

    return {
        "marks": clamped_marks,
        "similarity": round(similarity, 4),
        "question_type": question_type,
        "is_contradiction": is_contradiction,
        "needs_review": needs_review,
    }


def Ultimate_scoring_marks(
    flat_model_question,
    flat_student,
    evaluated_model_student,
    similarity_questions,
    greedy_matching,
):
    used_question = set()
    embed_model = get_embedding_model()

    for key in flat_model_question:
        if list(greedy_matching[key].keys())[0] is not None and evaluated_model_student[key]["model_answer"]:
            matched_key = list(greedy_matching[key].keys())[0]

            if matched_key not in used_question:
                model_answer = evaluated_model_student[key]["model_answer"]
                student_matched_ans = evaluated_model_student[matched_key]["student_answer"]
                max_marks = float(evaluated_model_student[key]["max_marks"])
                model_word_length = len(model_answer.split())
                student_word_length = len(student_matched_ans.split())

                if model_word_length == 0 or student_word_length == 0:
                    evaluated_model_student[key]["marks"] = 0.0
                    used_question.add(matched_key)
                    continue

                emb1 = embed_model.encode([model_answer])
                emb2 = embed_model.encode([student_matched_ans])
                similarity = float(cosine_similarity(emb1, emb2)[0][0])

                if has_negation(model_answer) != has_negation(student_matched_ans) and similarity > 0.4:
                    is_contradict = nli_analysis(model_answer, student_matched_ans)
                    if is_contradict == "CONTRADICTION":
                        evaluated_model_student[key]["marks"] = 0.0
                        used_question.add(matched_key)
                        continue

                score = mark_analysis(
                    model_word_length,
                    student_word_length,
                    similarity,
                    evaluated_model_student[key]["question_type"],
                    max_marks,
                )
                if score < 1 and similarity > 0.6:
                    new_score = score
                else:
                    new_score = round(score)
                if max_marks - round(max_marks) != 0:
                    new_score = round(score, ndigits=2)
                evaluated_model_student[key]["marks"] = round(max(0.0, min(max_marks, float(new_score))), 2)
                used_question.add(matched_key)
            else:
                continue

        elif (
            key in flat_student
            and evaluated_model_student[key]["model_answer"]
            and evaluated_model_student[key]["student_answer"]
        ):
            if key not in used_question:
                model_answer = evaluated_model_student[key]["model_answer"]
                student_answer = evaluated_model_student[key]["student_answer"]
                max_marks = float(evaluated_model_student[key]["max_marks"])
                model_word_length = len(model_answer.split())
                student_word_length = len(student_answer.split())

                if model_word_length == 0 or student_word_length == 0:
                    evaluated_model_student[key]["marks"] = 0.0
                    continue

                emb1 = embed_model.encode([model_answer])
                emb2 = embed_model.encode([student_answer])
                similarity = float(cosine_similarity(emb1, emb2)[0][0])

                if has_negation(model_answer) != has_negation(student_answer) and similarity > 0.4:
                    is_contradict = nli_analysis(model_answer, student_answer)
                    if is_contradict == "CONTRADICTION":
                        evaluated_model_student[key]["marks"] = 0.0
                        continue

                if similarity > 0.5:
                    score = mark_analysis(
                        model_word_length,
                        student_word_length,
                        similarity,
                        evaluated_model_student[key]["question_type"],
                        max_marks,
                    )
                    if score < 1 and similarity > 0.6:
                        new_score = score
                    else:
                        new_score = round(score)
                    if max_marks - round(max_marks) != 0:
                        new_score = round(score, ndigits=2)
                    evaluated_model_student[key]["marks"] = round(max(0.0, min(max_marks, float(new_score))), 2)
                else:
                    evaluated_model_student[key]["marks"] = 0.0
        else:
            evaluated_model_student[key]["marks"] = 0.0

    return evaluated_model_student

       
# print("namaste",Ultimate_scoring_marks(flat_model,flat_student,evaluated_model_student,similarity_questions,greedy_questions))


            






