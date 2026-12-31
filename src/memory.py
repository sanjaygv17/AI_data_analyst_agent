from src.llm import ask_llm


def rewrite_question(history, new_question):
    """
    Convert a follow-up question into a complete standalone question.

    history = [(question, sql), ...]
    """

    # If there is no previous conversation,
    # return the new question directly.
    if not history:
        return new_question

    # Get the last 5 questions and SQL queries.
    past = "\n".join(
        "Q: %s\nSQL: %s" % (q, s)
        for q, s in history[-5:]
    )

    system = (
        "Rewrite the user's latest message as ONE standalone question "
        "that can be understood without the history. "
        "If it is already standalone, return it unchanged. "
        "Return only the question."
    )

    prompt = (
        "History:\n%s\n\nLatest message: %s"
        % (past, new_question)
    )

    return ask_llm(
        system,
        [{"role": "user", "content": prompt}]
    ).strip()