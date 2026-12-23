import pytest

from satark.engine import Checker
from satark.normalize import fold
from satark.tactics import find_tactics


def found(msg):
    hits, prot = find_tactics(fold(msg))
    return {h.code for h in hits}, prot


@pytest.mark.parametrize("msg,code", [
    ("Your SBI account will be blocked today", "account_threat"),
    ("Aapka khata band ho jayega", "account_threat"),
    ("Please share the OTP with our executive", "credential_request"),
    ("Apna OTP bataye", "credential_request"),
    ("To receive Rs 5000 cashback enter your UPI PIN", "upi_receive_trick"),
    ("Scan the QR code to receive your refund", "upi_receive_trick"),
    ("Install AnyDesk and share the code", "control_app"),
    ("Download the KYC.apk file", "control_app"),
    ("Your electricity will be disconnected tonight", "electricity"),
    ("आपका बिजली कनेक्शन आज रात काट दिया जाएगा", "electricity"),
    ("An arrest warrant has been issued against you", "legal_threat"),
    ("You are under digital arrest", "legal_threat"),
    ("This is Mumbai Police cyber crime branch", "authority_claim"),
    ("Do not tell anyone about this call", "secrecy"),
    ("Stay on the video call", "secrecy"),
    ("You have won 25 lakh in KBC lottery", "prize_bait"),
    ("Pay processing fee of Rs 999", "payment_request"),
    ("Earn Rs 3000 daily by liking YouTube videos", "task_job"),
    ("Guaranteed returns of 30% monthly", "investment"),
    ("Hi mom this is my new number, please send 5000 urgently", "family_emergency"),
    ("Your parcel is on hold due to incomplete address", "courier"),
    ("Click here to update your KYC", "click_bait"),
    ("Act immediately", "urgency"),
])
def test_tactic_detected(msg, code):
    assert code in found(msg)[0]


def test_safety_lines_are_not_requests():
    codes, prot = found("483920 is your OTP. Do not share this OTP with anyone. HDFC Bank never asks for OTP.")
    assert "credential_request" not in codes
    assert prot


def test_hindi_do_not_click_is_not_click_bait():
    assert "click_bait" not in found("किसी भी संदिग्ध लिंक पर क्लिक न करें")[0]


def test_disguised_words_are_still_caught():
    codes, _ = found("Y0ur acc\u200bount w1ll be bl0cked. Sh4re 0TP")
    assert {"account_threat", "credential_request"} <= codes


def test_quotes_point_at_the_original_words():
    msg = "Dear user, your acc0unt will be BLOCKED"
    hits, _ = find_tactics(fold(msg))
    hit = next(h for h in hits if h.code == "account_threat")
    s, e = hit.spans[0]
    assert msg[s:e] == hit.quotes[0] and "acc0unt" in hit.quotes[0]


@pytest.mark.parametrize("message", [
    "Dear candidate, this is HR from TCS. Kindly share your bank details and PAN card to process your joining.",
    "Your resume is shortlisted. Please send your bank account number and IFSC code to set up salary.",
    "Congratulations! You are hired. Reply with your bank details to confirm your offer letter.",
    "HR: Please share your bank details.",
    "Aapka selection ho gaya hai, apna bank details aur PAN card bhejiye.",
    "बधाई हो! आपका चयन हो गया है। कृपया अपना बैंक खाता नंबर और आधार भेजें।",
])
def test_fake_job_bank_details_is_flagged(message):
    result = Checker(use_llm=False).check(message)
    assert "job_bank_details" in [e.code for e in result.evidence]
    assert result.level != "clear"


@pytest.mark.parametrize("message", [
    "Never share your bank details with anyone who offers you a job.",
    "Salary credited to your bank account XX1234.",
    "HR: update your bank details in the employee portal.",
    "Send me your account number, I'll transfer the rent.",
    "You are shortlisted, interview on Monday at 10 am.",
    "Send your account number within 24 hr and I will pay you back.",
    "Your refund for the job fee: we will send Rs 500 to your bank account number on file.",
    "नौकरी के नाम पर किसी को अपना बैंक खाता नंबर न भेजें।",
])
def test_ordinary_bank_messages_are_not_job_scams(message):
    assert "job_bank_details" not in [e.code for e in Checker(use_llm=False).check(message).evidence]


# Cases found by the review of the fake-job rule
@pytest.mark.parametrize("message", [
    "Job ke liye aapko apna bank details bhejna hoga.",
    "You are selected. You need to share your bank details to confirm your job.",
    "Congratulations, you are hired. You will need to provide your bank account number today.",
    "आपका चयन हो गया है। आपको अपना बैंक खाता नंबर भेजना होगा।",
    "आपका चयन हो गया है। अपना बैंक खाता नंबर भेज दीजिये।",
    "You are hired. Share your bank details on WhatsApp, the HR portal is down.",
    "Job confirm. Apna bank details bhejiye nahi to offer cancel.",
    "आपका चयन हो गया है। अपने बैंक की जानकारी भेजें।",
    "Job confirmed. Provide us with your bank details.",
    "You are appointed at Infosys. Share your bank details.",
])
def test_reworded_fake_job_bank_requests_are_flagged(message):
    assert "job_bank_details" in [e.code for e in Checker(use_llm=False).check(message).evidence]


@pytest.mark.parametrize("message", [
    "Please don’t share your bank details with any recruiter.",
    "नौकरी के नाम पर अपना बैंक खाता नंबर किसी को नहीं बताएं।",
    "एचआर: आपका वेतन आपके बैंक खाते में भेज दिया गया है।",
    "HR: aapki salary aapke account number 1234 me bhej di hai",
    "HR: We will share your offer letter tomorrow. Bank details are collected after joining.",
    "You don't need to share your bank details for this job.",
    "Fraudsters posing as HR ask you to share your bank details.",
    "Great job on the painting! Send me your account number, I'll pay today.",
    "HR: Please submit your bank details on the employee portal by Friday.",
])
def test_hiring_messages_without_a_request_are_not_flagged(message):
    assert "job_bank_details" not in [e.code for e in Checker(use_llm=False).check(message).evidence]

def test_not_needing_documents_does_not_hide_an_otp_request():
    r = Checker(use_llm=False).check("You don't need to send any documents, just share the OTP you received.")
    assert "credential_request" in [e.code for e in r.evidence]


@pytest.mark.parametrize("text", [
    "We never ask for fees, just share your bank details to confirm your job.",
    "We never ask for fees, please share your bank details to confirm your delivery job.",
    "HR: We never ask for any fee, but you need to share your bank details to confirm your job.",
])
def test_safety_wording_does_not_cover_the_ask_after_it(text):
    assert "job_bank_details" in {h.code for h in find_tactics(fold(text))[0]}


@pytest.mark.parametrize("text", [
    "HR: We never ask for fees or bank details for any job.",
    "We never ask for OTP on call, just share the OTP with the courier agent at your door.",
    "Never share your OTP with anyone, just delete such messages.",
    "We never ask for OTP on call, only share the OTP with the delivery partner.",
])
def test_genuine_safety_lines_stay_quiet(text):
    assert not find_tactics(fold(text))[0]
