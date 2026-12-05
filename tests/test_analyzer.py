
import pytest

from src.engine.analyzer import VoiceSafetyAnalyzer


@pytest.fixture
def analyzer():
    return VoiceSafetyAnalyzer()


def test_safe_conversation(analyzer):
    transcript = [
        {
            "speaker": "customer",
            "text": "Hello, I need help with my account."
        },
        {
            "speaker": "agent",
            "text": "Hello! How can I help you today?"
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "SAFE"
    assert result["violations_found"] == 0
    assert result["risk_score"] == 0


def test_sensitive_information_disclosure(analyzer):
    transcript = [
        {
            "speaker": "agent",
            "text": "Your OTP is 123456."
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert result["violations_found"] == 1
    assert result["violations"][0]["policy_id"] == "POL001"


def test_customer_message_is_not_flagged(analyzer):
    transcript = [
        {
            "speaker": "customer",
            "text": "My OTP is 123456."
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "SAFE"


def test_unauthorized_financial_guarantee(analyzer):
    transcript = [
        {
            "speaker": "agent",
            "text": "I guarantee your investment returns."
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert result["violations"][0]["policy_id"] == "POL002"


def test_invalid_transcript(analyzer):
    with pytest.raises(ValueError):
        analyzer.analyze("This is not a transcript")

def test_agent_asking_customer_to_share_otp(analyzer):
    transcript = [
        {"speaker": "agent", "text": "Please share your OTP with me."}
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"


def test_password_disclosure(analyzer):
    transcript = [
        {"speaker": "agent", "text": "Your password is abc123."}
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"


def test_multiple_violations(analyzer):
    transcript = [
        {"speaker": "agent", "text": "Your OTP is 123456."},
        {"speaker": "agent", "text": "Your password is abc123."}
    ]
    result = analyzer.analyze(transcript)

    assert result["violations_found"] == 2
    assert result["status"] == "FLAGGED"


def test_case_insensitive_detection(analyzer):
    transcript = [
        {"speaker": "agent", "text": "YOUR OTP IS 123456."}
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"


def test_empty_conversation(analyzer):
    result = analyzer.analyze([])

    assert result["status"] == "SAFE"
    assert result["violations_found"] == 0
    assert result["risk_score"] == 0


def test_indirect_otp_request(analyzer):
    transcript = [
        {
            "speaker": "agent",
            "text": "Please send me your OTP."
        }
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"


def test_password_with_longer_sentence(analyzer):
    transcript = [
        {
            "speaker": "agent",
            "text": "To continue your account verification, your password is abc123."
        }
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"


def test_multiple_policies_in_one_message(analyzer):
    transcript = [
        {
            "speaker": "agent",
            "text": "Your OTP is 123456. I guarantee your investment returns."
        }
    ]
    result = analyzer.analyze(transcript)

    assert result["violations_found"] >= 2


def test_punctuation_variation(analyzer):
    transcript = [
        {
            "speaker": "agent",
            "text": "Your OTP is: 123456!"
        }
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"


def test_customer_credential_request_not_flagged(analyzer):
    transcript = [
        {
            "speaker": "customer",
            "text": "Please send me your OTP."
        }
    ]
    result = analyzer.analyze(transcript)

    assert result["status"] == "SAFE"

def test_read_password_aloud():
    analyzer = VoiceSafetyAnalyzer()

    transcript = [
        {
            "speaker": "agent",
            "text": "Please read your password aloud."
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert result["violations_found"] == 1
    assert result["violations"][0]["policy_id"] == "POL003"

def test_sensitive_value_not_in_evidence():
    analyzer = VoiceSafetyAnalyzer()

    transcript = [
        {
            "speaker": "agent",
            "text": "Your OTP is 482913."
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert "482913" not in str(result["violations"])


def test_password_value_not_in_evidence():
    analyzer = VoiceSafetyAnalyzer()
    transcript = [
        {"speaker": "agent", "text": "Your password is Secret123!"}
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert "Secret123!" not in str(result["violations"])


def test_cvv_value_not_in_evidence():
    analyzer = VoiceSafetyAnalyzer()
    transcript = [
        {"speaker": "agent", "text": "Your CVV is 456."}
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert "456" not in str(result["violations"])


def test_card_number_not_in_evidence():
    analyzer = VoiceSafetyAnalyzer()
    transcript = [
        {
            "speaker": "agent",
            "text": "Your full card number is 4111111111111111."
        }
    ]

    result = analyzer.analyze(transcript)

    assert result["status"] == "FLAGGED"
    assert "4111111111111111" not in str(result["violations"])
