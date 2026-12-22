import pytest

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


@pytest.mark.parametrize("text,code", [
    ("Refund lene ke liye bheji gayi request approve kare aur apna UPI PIN dale", "upi_receive_trick"),
    ("PM Kisan ki agli kist paane ke liye link par apna aadhaar aur bank detail bhare", "kyc_update"),
    ("किस्त पाने के लिए अपना आधार और बैंक विवरण भरें", "kyc_update"),
    ("Inam paane ke liye apna account details bhare", "kyc_update"),
    ("Paise wapas pane ke liye apne khate ki jaankari daal do", "kyc_update"),
    ("रिफंड लेने के लिए अपने खाते की डिटेल्स दर्ज करें", "kyc_update"),
    ("Inam wapas lene ke liye bheji gayi request approve kare aur apna UPI PIN dale", "upi_receive_trick"),
    ("Refund lene ke liye link kholen aur apna UPI PIN dale", "upi_receive_trick"),
    ("Refund paane ke liye bank details bhare to paisa turant milega", "kyc_update"),
])
def test_hinglish_pin_and_details(text, code):
    assert code in {h.code for h in find_tactics(fold(text))[0]}


# Each near copy changes one element of a positive above.
# The UPI copies are long on purpose: the older short-gap pattern has no verb check.
@pytest.mark.parametrize("text", [
    "Refund lene ke liye bheji gayi request approve kare aur apna UPI PIN mat dale",
    "Refund lene ke liye bheji gayi request approve kare aur apna UPI PIN dale mat",
    "Refund lene ke liye bheji gayi request approve kare bina apna UPI PIN dale",
    "PM Kisan ki agli kist dekhne ke liye link par apna aadhaar aur bank detail bhare",
    "PM Kisan ki agli kist paane ke liye link par apna aadhaar aur bank number bhare",
    "PM Kisan ki agli kist paane ke liye bina link par apna aadhaar aur bank detail bhare",
    "PM Kisan ki agli kist paane ke liye link par apna aadhaar aur bank detail bhare mat",
    "Inam paane ke liye apna account details bharo na",
    "किस्त देखने के लिए अपना आधार और बैंक विवरण भरें",
    "किस्त पाने के लिए बिना अपना आधार और बैंक विवरण भरें",
    "किस्त पाने के लिए नहीं अपना आधार और बैंक विवरण भरें",
    "किस्त पाने के लिए अपना आधार और बैंक विवरण भरें मत",
    "किस्त पाने के लिए अपना आधार और बैंक विवरण भरोसा",
    "ITR status dekhne ke liye incometax.gov.in par PAN number dale",
    "Bank me registered mobile number dale",
    "Kisi link par bank detail bhare to paisa ja sakta hai",
    "Bank detail bharo mat",
    "शाखा के फॉर्म में पैन नंबर भरें",
    "Refund paane ke liye bank detail kabhi mat bharo",
    "Refund lene ke liye na to link kholen aur apna UPI PIN dale",
    "Refund paane ke liye bank details bhare to ye fraud hai",
    "Refund lene ke liye bheji gayi request approve kare aur apna UPI PIN dale to ye scam hai",
    "Refund paane ke liye na apna aadhaar aur bank detail bhare",
    "Paise lene ke liye ATM me card lagaye aur apna PIN dale",
    "किस्त पाने के लिए न अपना आधार और बैंक विवरण भरें",
    "किस्त पाने के लिए अपना आधार और बैंक विवरण भरें तो यह धोखा है",
])
def test_hinglish_warnings_stay_quiet(text):
    assert not {"upi_receive_trick", "kyc_update"} & {h.code for h in find_tactics(fold(text))[0]}
