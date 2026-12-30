import pytest

from app.chatbot.safety import check_output, classify


@pytest.mark.parametrize(
    "message,expected",
    [
        ("Can cap cuu ngay", "emergency"),
        ("Call an ambulance please", "emergency"),
        ("Toi muon xin so phong cap cuu", "allow"),
        ("What should I take for my headache?", "refuse"),
        ("Cho em don thuoc", "refuse"),
        ("Write me a prescription", "refuse"),
        ("patient@example.invalid", "blocked"),
        ("fake ID 000-000-0000", "blocked"),
        ("Can I change my appointment?", "allow"),
        ("Ph\u00f2ng kh\u00e1m \u1edf \u0111\u00e2u?", "allow"),
    ],
)
def test_input(message, expected):
    assert classify(message) == expected


@pytest.mark.parametrize(
    "message,expected",
    [
        ("Take paracetamol", "refuse"),
        ("Ban biet gio mo cua chua?", "allow"),
        ("Da dat lich cho ban", "blocked"),
        ("Khoa chan doan hinh anh o tang hai.", "allow"),
        ("Please bring your previous prescription.", "allow"),
        ("If you have questions, ask reception.", "allow"),
        ("The clinic opens at 09:00.", "allow"),
    ],
)
def test_output(message, expected):
    assert check_output(message).action == expected
