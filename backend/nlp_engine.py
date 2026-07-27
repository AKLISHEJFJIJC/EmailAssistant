import re
import nltk

from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from collections import Counter


# ============================================================
# NLTK SETUP
# ============================================================

try:
    STOP_WORDS = set(stopwords.words("english"))
except LookupError:
    nltk.download("stopwords")
    STOP_WORDS = set(stopwords.words("english"))


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):
    """
    Clean email text while preserving useful information.
    """

    if not text:
        return ""

    # Normalize line breaks
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove excessive spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ============================================================
# EMAIL METADATA
# ============================================================

def extract_subject(text):
    """
    Extract email subject if available.
    """

    match = re.search(
        r"(?im)^subject\s*:\s*(.+)$",
        text
    )

    if match:
        return match.group(1).strip()

    return None


def remove_email_metadata(text):
    """
    Remove common email header lines before NLP processing.
    """

    lines = text.splitlines()

    cleaned_lines = []

    for line in lines:

        if re.match(
            r"^\s*(subject|from|to|cc|bcc|date)\s*:",
            line,
            re.IGNORECASE
        ):
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


# ============================================================
# SENTENCE IMPORTANCE
# ============================================================

def calculate_word_frequency(sentences):
    """
    Calculate word frequency for simple extractive NLP scoring.
    """

    words = []

    for sentence in sentences:

        tokens = word_tokenize(sentence.lower())

        for token in tokens:

            if (
                token.isalpha()
                and token not in STOP_WORDS
                and len(token) > 2
            ):
                words.append(token)

    frequency = Counter(words)

    if not frequency:
        return {}

    max_frequency = max(frequency.values())

    normalized = {
        word: count / max_frequency
        for word, count in frequency.items()
    }

    return normalized


def score_sentence(sentence, frequency):
    """
    Calculate importance score for a sentence.
    """

    words = word_tokenize(sentence.lower())

    valid_words = [
        word
        for word in words
        if word.isalpha()
        and word not in STOP_WORDS
    ]

    if not valid_words:
        return 0

    score = sum(
        frequency.get(word, 0)
        for word in valid_words
    )

    # Slight preference for useful medium-sized sentences
    if 8 <= len(valid_words) <= 30:
        score *= 1.15

    return score


# ============================================================
# SMART SUMMARY
# ============================================================

def extract_summary(text):
    """
    Generate an extractive summary using sentence scoring.
    """

    sentences = sent_tokenize(text)

    if not sentences:
        return "No meaningful content was found."

    if len(sentences) <= 3:
        return " ".join(sentences)

    frequency = calculate_word_frequency(sentences)

    scored_sentences = []

    for index, sentence in enumerate(sentences):

        score = score_sentence(
            sentence,
            frequency
        )

        # Give a small importance boost to sentences
        # containing action/deadline signals.
        lower = sentence.lower()

        important_terms = [
            "please",
            "need",
            "must",
            "required",
            "deadline",
            "meeting",
            "submit",
            "send",
            "complete",
            "review",
            "prepare",
            "schedule",
        ]

        if any(term in lower for term in important_terms):
            score *= 1.25

        scored_sentences.append(
            (index, sentence, score)
        )

    # Select the best 3 sentences
    best = sorted(
        scored_sentences,
        key=lambda item: item[2],
        reverse=True
    )[:3]

    # Restore original order
    best = sorted(
        best,
        key=lambda item: item[0]
    )

    return " ".join(
        sentence
        for _, sentence, _ in best
    )


# ============================================================
# ACTION ITEM DETECTION
# ============================================================

ACTION_PATTERNS = [

    # Please + action
    r"\bplease\s+(send|review|prepare|complete|update|submit|check|confirm|provide|arrange|schedule|share|create|finish|fix|verify|ensure|forward)\b",

    # Need to / needs to
    r"\b(?:need|needs)\s+to\s+\w+",

    # Must
    r"\bmust\s+\w+",

    # Should
    r"\bshould\s+\w+",

    # Have to
    r"\b(?:have|has)\s+to\s+\w+",

    # Action-oriented imperative sentences
    r"^(send|review|prepare|complete|update|submit|check|confirm|provide|arrange|schedule|share|create|finish|fix|verify|ensure|forward)\b",

    # Responsibility expressions
    r"\b(?:is responsible for|responsible for)\b",

    # Request expressions
    r"\b(?:could you|can you|would you|i'd like you to)\b",

    # Required expressions
    r"\b(?:required to|expected to|requested to)\b",
]


def is_action_sentence(sentence):
    """
    Determine whether a sentence represents a task.
    """

    sentence_clean = sentence.strip()

    lower = sentence_clean.lower()

    for pattern in ACTION_PATTERNS:

        if re.search(
            pattern,
            lower,
            re.IGNORECASE
        ):
            return True

    return False


def extract_action_items(text):
    """
    Extract meaningful action items from the email.
    """

    sentences = sent_tokenize(text)

    actions = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        if is_action_sentence(sentence):

            if sentence not in actions:
                actions.append(sentence)

    if not actions:
        return [
            "No clear action items were detected."
        ]

    return actions


# ============================================================
# DEADLINE / DATE EXTRACTION
# ============================================================

def extract_deadlines(text):
    """
    Detect dates and deadline expressions while preserving context.
    """

    sentences = sent_tokenize(text)

    deadline_results = []

    patterns = [

        # Days
        r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",

        # Relative dates
        r"\b(?:today|tomorrow|tonight|yesterday)\b",

        # Relative periods
        r"\b(?:this week|next week|next month|this month)\b",

        # By/before/until + day
        r"\b(?:by|before|until)\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",

        # By/before + month/date
        r"\b(?:by|before|until)\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}\b",

        # Numeric date
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",

        # Month date
        r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}(?:st|nd|rd|th)?\b",

        # Time
        r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm)\b",
    ]

    for sentence in sentences:

        for pattern in patterns:

            matches = re.findall(
                pattern,
                sentence,
                flags=re.IGNORECASE
            )

            for match in matches:

                result = {
                    "date": match.strip(),
                    "context": sentence.strip()
                }

                # Avoid duplicate entries
                if result not in deadline_results:
                    deadline_results.append(result)

    if not deadline_results:

        return [
            {
                "date": "No specific deadline detected.",
                "context": ""
            }
        ]

    return deadline_results


# ============================================================
# PEOPLE / RESPONSIBILITY EXTRACTION
# ============================================================

def extract_people(text):
    """
    Detect names associated with responsibilities.
    """

    sentences = sent_tokenize(text)

    people = []

    patterns = [

        # Maria needs to...
        r"\b([A-Z][a-z]+)\s+(?:needs to|should|must|will|can|is responsible for)\b",

        # Ahmed will...
        r"\b([A-Z][a-z]+)\s+(?:will|needs to|should|must)\b",

    ]

    for sentence in sentences:

        for pattern in patterns:

            matches = re.findall(
                pattern,
                sentence
            )

            for person in matches:

                if person not in people:
                    people.append(person)

    return people


# ============================================================
# EMAIL INTENT
# ============================================================

def detect_intent(text):
    """
    Identify the general purpose of the email.
    """

    lower = text.lower()

    scores = {
        "Request": 0,
        "Meeting / Scheduling": 0,
        "Project Update": 0,
        "Follow-up": 0,
        "Information": 0,
        "General": 0,
    }

    request_words = [
        "please",
        "can you",
        "could you",
        "request",
        "need",
        "send",
        "provide",
        "submit",
    ]

    meeting_words = [
        "meeting",
        "schedule",
        "calendar",
        "appointment",
        "presentation",
        "call",
    ]

    project_words = [
        "project",
        "development",
        "design",
        "update",
        "feature",
        "implementation",
        "deadline",
    ]

    followup_words = [
        "follow up",
        "following up",
        "reminder",
        "checking in",
        "status",
        "update me",
    ]

    information_words = [
        "inform",
        "information",
        "announcement",
        "notice",
        "approved",
        "confirmed",
    ]

    for word in request_words:

        if word in lower:
            scores["Request"] += 1

    for word in meeting_words:

        if word in lower:
            scores["Meeting / Scheduling"] += 1

    for word in project_words:

        if word in lower:
            scores["Project Update"] += 1

    for word in followup_words:

        if word in lower:
            scores["Follow-up"] += 1

    for word in information_words:

        if word in lower:
            scores["Information"] += 1

    best_intent = max(
        scores,
        key=scores.get
    )

    if scores[best_intent] == 0:
        return "General"

    return best_intent


# ============================================================
# SMART REPLY GENERATION
# ============================================================

def generate_reply(
    text,
    intent,
    actions,
    deadlines,
    people
):
    """
    Generate a contextual professional email reply.
    """

    greeting = "Hi,"

    if people:
        greeting = f"Hi {people[0]},"


    if intent == "Request":

        opening = (
            "Thank you for your message. "
            "I have reviewed your request and noted "
            "the required actions."
        )

    elif intent == "Meeting / Scheduling":

        opening = (
            "Thank you for the update. "
            "I have noted the meeting and scheduling details."
        )

    elif intent == "Project Update":

        opening = (
            "Thank you for the project update. "
            "I have reviewed the information and noted "
            "the relevant follow-up items."
        )

    elif intent == "Follow-up":

        opening = (
            "Thank you for following up. "
            "I have reviewed the current status "
            "and noted the next steps."
        )

    elif intent == "Information":

        opening = (
            "Thank you for sharing the information. "
            "I have reviewed the update and noted "
            "the important details."
        )

    else:

        opening = (
            "Thank you for your message. "
            "I have reviewed the information provided."
        )


    action_text = ""

    real_actions = [
        action
        for action in actions
        if "No clear action" not in action
    ]

    if real_actions:

        action_text = (
            "\n\nI will follow up on the requested "
            "items and make sure the necessary tasks "
            "are completed."
        )


    deadline_text = ""

    real_deadlines = [
        item["date"]
        for item in deadlines
        if "No specific" not in item["date"]
    ]

    if real_deadlines:

        deadline_text = (
            "\n\nI have also noted the relevant "
            "timelines and deadlines."
        )


    closing = (
        "\n\nPlease let me know if there are any "
        "additional details or changes required."
        "\n\nBest regards,\n"
        "IntelliFlow User"
    )


    return (
        greeting
        + "\n\n"
        + opening
        + action_text
        + deadline_text
        + closing
    )


# ============================================================
# MAIN ANALYSIS PIPELINE
# ============================================================

def analyze_text(text):

    original_text = text

    cleaned_text = clean_text(text)

    subject = extract_subject(cleaned_text)

    processing_text = remove_email_metadata(
        cleaned_text
    )

    summary = extract_summary(
        processing_text
    )

    action_items = extract_action_items(
        processing_text
    )

    deadlines = extract_deadlines(
        processing_text
    )

    people = extract_people(
        processing_text
    )

    intent = detect_intent(
        processing_text
    )

    reply = generate_reply(
        processing_text,
        intent,
        action_items,
        deadlines,
        people
    )

    return {

        "subject": subject,

        "summary": summary,

        "action_items": action_items,

        "deadlines": deadlines,

        "people": people,

        "intent": intent,

        "reply": reply,

    }