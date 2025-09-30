
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if not current_question_id:
        bot_responses.append(BOT_WELCOME_MESSAGE)

    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    
    '''
    def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    '''

    # Validate that the question ID exists
    if current_question_id is None:
        return False, "No current question selected."

    # Validate that answer is not None or empty string after stripping
    if not isinstance(answer, str) or not answer.strip():
        return False, "Answer cannot be empty."

    # Ensure the session has an 'answers' dictionary; initialize if missing
    if "answers" not in session or not isinstance(session["answers"], dict):
        session["answers"] = {}

    # Record or update the answer for the current question
    session["answers"][str(current_question_id)] = answer.strip()
    session.save()  # Ensure session changes are saved

    # Success: validation passed and answer stored
    return True, ""



def get_next_question(current_question_id):
    '''
    Fetches the next question from the PYTHON_QUESTION_LIST based on the current_question_id.
    Returns (next_question_text, next_question_id), or (None, None) if no more questions.
    '''
    
    question_ids = [q["id"] for q in PYTHON_QUESTION_LIST]
    try:
        idx = question_ids.index(current_question_id)
        next_idx = idx + 1
    except ValueError:
       
        next_idx = 0

    if next_idx < len(PYTHON_QUESTION_LIST):
        next_question = PYTHON_QUESTION_LIST[next_idx]
        return next_question["question"], next_question["id"]
    else:
      
        return None, None



def generate_final_response(session):
    '''
    Creates a final result message including a score based on the answers
    by the user for questions in the PYTHON_QUESTION_LIST.
    '''
    
    answers = session.get("answers", {})
    total = len(PYTHON_QUESTION_LIST)
    correct = 0
    
    for q in PYTHON_QUESTION_LIST:
        qid = str(q["id"])
        user_ans = answers.get(qid, "").strip().lower()
        correct_ans = str(q.get("answer", "")).strip().lower()
        if user_ans == correct_ans:
            correct += 1

    result_message = (
        f"Quiz Complete!\n"
        f"Score: {correct} out of {total}\n"
        f"Accuracy: {round(100 * correct / total)}%"
    )

    return result_message

