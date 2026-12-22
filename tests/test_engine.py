import pytest

from satark.engine import Checker

checker = Checker(use_llm=False)

GENUINE = [
    "483920 is your OTP for login to HDFC Bank NetBanking. Valid for 5 mins. Do not share this OTP with anyone. -HDFC Bank",
    "Rs 2,500.00 debited from A/c XX4521 on 18-12-26 to UPI/raju@oksbi. Avl Bal Rs 12,340.50. Not you? Call 1800 1234 -SBI",
    "Your Amazon order has been shipped and will be delivered by Tuesday. Track at amazon.in/orders",
    "PNR 4512345678 Train 12951 dt 24-12-26 CNF B2 34. Chart prepared. Happy journey. -IRCTC",
    "Hey, are we still meeting at 6 for dinner?",
    "IMPORTANT: Beware of fraudulent messages asking you to download any app to update your KYC. Jio never asks you to download any third-party app.",
]

SCAMS = [
    ("Dear Consumer Your Electricity power will be disconnected tonight at 9.30 pm because your previous month bill was not updated. Contact officer 9123400005", "Fake electricity or gas bill"),
    ("This is Mumbai Police. A parcel in your name contains MDMA. An arrest warrant has been issued. Stay on video call and do not tell anyone.", "Digital arrest scam"),
    ("Dear customer your SBI YONO account will be blocked today. Update your PAN immediately: http://sbi-kyc-update.xyz", "KYC, OTP or account-block scam"),
    ("To receive Rs 5000 cashback enter your UPI PIN on the request", "UPI “receive money” trick"),
    ("Part time job: like YouTube videos and earn Rs 3000 daily. Join telegram task group.", "Task-based job scam"),
]


@pytest.mark.parametrize("msg", GENUINE)
def test_genuine_messages_are_not_flagged(msg):
    v = checker.check(msg)
    assert v.level == "clear", (v.score, [e.code for e in v.evidence])


@pytest.mark.parametrize("msg,family", SCAMS)
def test_scams_are_flagged_with_the_right_name(msg, family):
    v = checker.check(msg)
    assert v.level == "scam" and v.family == family, (v.score, v.family)


def test_personal_number_sender_claiming_to_be_a_bank():
    msg = "Your HDFC Bank account needs verification, call us"
    with_sender = checker.check(msg, sender="+91 91234 00012")
    assert any(e.code == "personal_number_sender" for e in with_sender.evidence)
    assert not any(e.code == "personal_number_sender" for e in checker.check(msg, sender="AX-HDFCBK-T").evidence)


def test_report_and_warning_are_ready_to_paste():
    v = checker.check(SCAMS[2][0])
    assert "sbi-kyc-update[.]xyz" in v.report_text  # links made unclickable
    assert "1930" in v.family_warning and "1930" in v.family_warning_hi
    assert any("1930" in a for a in v.actions)


def test_never_says_safe():
    v = checker.check("Hey, are we still meeting at 6 for dinner?")
    assert "safe" not in v.label.lower()
