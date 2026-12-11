from app.nlp.preprocessing import preprocess_description


def test_preprocess_normal_input() -> None:
    text = (
        "Users must be able to sign up with email. "
        "They should not share accounts, and admins can only view audit logs."
    )
    result = preprocess_description(text)

    assert result["original_text"] == text
    assert result["cleaned_text"] == text
    assert result["sentences"] == [
        "Users must be able to sign up with email.",
        "They should not share accounts, and admins can only view audit logs.",
    ]


def test_preprocess_extra_whitespace() -> None:
    text = "   Build   a   dashboard\t\twithout   login.   It   cannot   be   slow.   "
    result = preprocess_description(text)

    assert result["original_text"] == text
    assert result["cleaned_text"] == "Build a dashboard without login. It cannot be slow."
    assert result["sentences"] == [
        "Build a dashboard without login.",
        "It cannot be slow.",
    ]


def test_preprocess_multiple_line_breaks() -> None:
    text = "First requirement.\n\n\n\n   Second requirement.\r\n\r\nThird item\n\n"
    result = preprocess_description(text)

    assert result["original_text"] == text
    assert result["cleaned_text"] == "First requirement.\nSecond requirement.\nThird item"
    assert result["sentences"] == [
        "First requirement.",
        "Second requirement.",
        "Third item",
    ]


def test_preprocess_excessive_punctuation() -> None:
    text = "We need a fast portal!!! Can it export PDFs??? Wait...... yes,, please:: now;;"
    result = preprocess_description(text)

    assert result["original_text"] == text
    assert result["cleaned_text"] == "We need a fast portal! Can it export PDFs? Wait... yes, please: now;"
    assert result["sentences"] == [
        "We need a fast portal!",
        "Can it export PDFs?",
        "Wait... yes, please: now;",
    ]


def test_preprocess_double_dot_typo() -> None:
    text = "Support mobile view.. Desktop is optional..."
    result = preprocess_description(text)

    assert result["cleaned_text"] == "Support mobile view. Desktop is optional..."
    assert result["sentences"] == [
        "Support mobile view.",
        "Desktop is optional...",
    ]


def test_preprocess_empty_and_whitespace_only_input() -> None:
    empty_result = preprocess_description("")
    assert empty_result == {
        "original_text": "",
        "cleaned_text": "",
        "sentences": [],
    }

    whitespace_text = "   \n\t\r\n  "
    whitespace_result = preprocess_description(whitespace_text)
    assert whitespace_result == {
        "original_text": whitespace_text,
        "cleaned_text": "",
        "sentences": [],
    }
