import io
import re


def model_parser(model_text):
    current_main = None
    result = {}

    lines = model_text.split("\n")

    for line in lines:
        line = line.strip()

        if not line:
            continue

        main_question = re.match(r'(?i)^(?:q\s*[.):-]?\s*(\d+)[.):-]?|(\d+)[.)])\s*(.*)', line)

        if main_question:
            number = main_question.group(1) or main_question.group(2)
            current_main = f"Q{number}"
            if current_main not in result:
                result[current_main] = {"Question": "", "Answer": "", "Subparts": {}}
            inline_text = main_question.group(3).strip()
            if inline_text:
                if result[current_main]["Question"]:
                    result[current_main]["Question"] += " " + inline_text
                else:
                    result[current_main]["Question"] = inline_text
            continue

        only_question = re.match(r'(?i)^q\s*[.):-]?\s*(\d+)$', line)
        if only_question:
            number = only_question.group(1)
            current_main = f"Q{number}"
            if current_main not in result:
                result[current_main] = {"Question": "", "Answer": "", "Subparts": {}}
            continue

        ans_only_detection = re.match(r'(?i)^(?:Answer|Ans)\s*\.?\s*(\d*)\s*[:.-]?\s*(.*)', line)

        if ans_only_detection:
            ans_num = ans_only_detection.group(1)
            inline_ans = ans_only_detection.group(2).strip()

            if ans_num and (not current_main or not result.get(current_main, {}).get("Subparts")):
                current_main = f"Q{ans_num}"
                if current_main not in result:
                    result[current_main] = {"Question": "", "Answer": "", "Subparts": {}}
                result[current_main]["Answer"] = inline_ans
                continue

            if current_main and current_main in result:
                if result[current_main]["Subparts"]:
                    letter = next(reversed(result[current_main]["Subparts"]))
                    if result[current_main]["Subparts"][letter]["Ans"]:
                        result[current_main]["Subparts"][letter]["Ans"] += " " + inline_ans
                    else:
                        result[current_main]["Subparts"][letter]["Ans"] = inline_ans
                else:
                    if result[current_main]["Answer"]:
                        result[current_main]["Answer"] += " " + inline_ans
                    else:
                        result[current_main]["Answer"] = inline_ans
            continue

        subpart_detection = re.match(r'^([a-z])[.)\]]\s*(.*)', line)

        if subpart_detection and current_main and result:
            last_key = next(reversed(result))
            letter = f"{last_key}{subpart_detection.group(1).lower()}"
            inline_text = subpart_detection.group(2).strip()

            result[last_key]["Subparts"][letter] = {"text": inline_text, "Ans": ""}
            continue

        if not result:
            # Ignore document title/header lines appearing before the first question
            continue

        last_key = next(reversed(result))

        if result[last_key]["Subparts"]:
            letter = next(reversed(result[last_key]["Subparts"]))
            if result[last_key]["Subparts"][letter]["Ans"]:
                result[last_key]["Subparts"][letter]["Ans"] += " " + line
            else:
                result[last_key]["Subparts"][letter]["Ans"] = line
        elif result[last_key]["Answer"]:
            result[last_key]["Answer"] += " " + line
        else:
            result[last_key]["Answer"] = line

    return result


def parse_sheet_docx(file_bytes):
    from docx import Document

    doc_file = io.BytesIO(file_bytes)
    doc = Document(doc_file)

    lines = []
    for para in doc.paragraphs:
        if not para.text.strip():
            continue
        lines.append(para.text)
    return "\n".join(lines) + ("\n" if lines else "")