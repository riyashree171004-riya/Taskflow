def mock_parse_description(description: str):
    """
    Deterministic rule-based parser that simulates an LLM response.
    Returns (title, priority, due_date_hint)
    """
    lower_text = description.lower()
    working_text = description  # original-cased, for title extraction

    # ---------- Step b: Priority ----------
    priority = None
    matched_priority_spans = []  # exact substrings (case-insensitive) to strip from title

    group_i_keywords = ["urgent", "asap"]
    group_ii_keywords = ["whenever", "low priority"]

    group_i_found = [kw for kw in group_i_keywords if kw in lower_text]
    group_ii_found = [kw for kw in group_ii_keywords if kw in lower_text]

    if group_i_found:
        priority = "high"
    elif group_ii_found:
        priority = "low"
    else:
        priority = "medium"

    # Title-stripping: remove every occurrence of every group i/ii keyword found (regardless of which decided priority)
    matched_priority_spans = group_i_found + group_ii_found

    # ---------- Step c: Due-date hint ----------
    due_date_hint = None

    if "today" in lower_text:
        due_date_hint = "today"
    elif "tomorrow" in lower_text:
        due_date_hint = "tomorrow"
    elif "next week" in lower_text:
        due_date_hint = "next week"
    else:
        two_word_phrases = [
            "next monday", "next tuesday", "next wednesday",
            "next thursday", "next friday", "next saturday", "next sunday",
        ]
        matched_two_word = None
        for phrase in two_word_phrases:
            if phrase in lower_text:
                matched_two_word = phrase
                break

        if matched_two_word:
            due_date_hint = matched_two_word
        else:
            bare_days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
            for day in bare_days:
                if day in lower_text:
                    due_date_hint = day
                    break

    # ---------- Step d: Title ----------
    import re

    title_working = working_text

    # Remove every occurrence of every matched priority keyword (case-insensitive)
    for kw in matched_priority_spans:
        title_working = re.sub(re.escape(kw), "", title_working, flags=re.IGNORECASE)

    # Remove the matched date phrase (every occurrence), if any
    if due_date_hint:
        title_working = re.sub(re.escape(due_date_hint), "", title_working, flags=re.IGNORECASE)

    title = title_working.strip()
    # Collapse extra spaces/commas left behind
    title = re.sub(r"\s{2,}", " ", title).strip()

    if not title:
        title = "Untitled task"

    return title, priority, due_date_hint