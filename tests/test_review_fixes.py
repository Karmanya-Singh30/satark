"""Regression tests for problems found in review: each was a way to get a wrong answer."""
import time

from fastapi.testclient import TestClient

from satark import server
from satark.engine import Checker
from satark.llm import locate
from satark.normalize import fold
from satark.urls import find_links

checker = Checker(use_llm=False)


def test_pages_on_google_hosting_are_not_official():
    v = checker.check("SBI reward points expire today, redeem: https://sites.google.com/view/sbi-rewards")
    assert v.level != "clear"
    link = v.links[0]
    assert link["official_for"] is None and any(f["code"] == "free_hosting" for f in link["findings"])
    assert any(f.code == "apk_download" for f in find_links("https://drive.google.com/file/x/sbi.apk")[0].findings)


def test_official_name_as_a_decoy_prefix():
    assert any(f.code == "official_decoy" for f in find_links("https://india.gov.in.ref.ru/x")[0].findings)


def test_a_safety_line_cannot_clear_a_scam():
    msg = "Your account will be blocked today. Share OTP with our officer at 9123400013 to unblock. SBI never asks for OTP."
    assert checker.check(msg).level == "scam"


def test_unrelated_not_does_not_cancel_a_request():
    for msg in ["Do not worry, just share the OTP you received with me",
                "You will not lose anything. Send OTP now to our agent"]:
        assert any(e.code == "credential_request" for e in checker.check(msg).evidence), msg


def test_safety_advisories_are_not_flagged():
    msg = ("IMPORTANT: Beware of fraudulent messages asking you to download any app to update your KYC. "
           "Jio never asks you to download any third-party app.")
    assert checker.check(msg).level == "clear"
    assert checker.check("OTP kisi ko na batayein. -SBI").level == "clear"


def test_hinglish_and_hindi_loanwords():
    assert checker.check("paise paane ke liye UPI PIN daalo").level == "scam"
    assert checker.check("आपका SBI अकाउंट आज ब्लॉक हो जाएगा, तुरंत केवाईसी अपडेट करें").level == "scam"


def test_planned_power_cuts_are_not_scams():
    assert checker.check("Power supply will be off in Sector 5 tomorrow 10 AM to 2 PM for maintenance. -TPDDL").level == "clear"


def test_links_are_not_mistaken_for_disguised_words():
    v = checker.check("Your order is ready https://shop.example.com/?id=1x")
    assert not any(e.code == "evasion" for e in v.evidence)


def test_new_disguises_are_undone():
    for disguised in ["acc🔒ount bl🚫ocked", "ᴀᴄᴄᴏᴜɴᴛ ʙʟᴏᴄᴋᴇᴅ", "a\u0301ccount b\u0307locked"]:
        assert fold(disguised).text == "account blocked", disguised
    assert fold("café ₹500 🎉🎉 Congratulations").text == "cafe ₹500 🎉🎉 congratulations"


def test_long_inputs_stay_fast():
    start = time.monotonic()
    checker.check("1" * 20000)
    checker.check("a " * 10000)
    checker.check("Rs " + "9," * 4000)
    assert time.monotonic() - start < 2


def test_ai_quotes_must_be_more_than_one_short_word():
    assert locate("your", "Update your PAN now") is None
    assert locate("Update your PAN", "Update your PAN now") == (0, 15)


def test_share_sheet_text_stays_out_of_the_url_sent_to_the_server():
    client = TestClient(server.app)
    r = client.post("/share", data={"text": "Your account will be blocked"}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].startswith("/#share=")


def test_security_headers_and_body_cap():
    client = TestClient(server.app)
    r = client.get("/")
    assert "default-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff"
    big = client.post("/api/check", content=b'{"message": "' + b"a" * 40000 + b'"}',
                      headers={"Content-Type": "application/json"})
    assert big.status_code == 413


# Found by the judge-style review
def test_forwarded_police_advisory_is_not_a_scam():
    msg = ("Alert: Mumbai Police never conducts digital arrest over video call. If anyone threatens you "
           "with arrest on a video call, hang up and dial 1930. Share with family.")
    assert checker.check(msg).level == "clear"


def test_a_friend_talking_about_their_own_account_is_never_a_confident_scam():
    msg = "Bhai mera SBI ka account block ho gaya, KYC update karna padega branch jaake. Kal chalega mere saath?"
    assert checker.check(msg).level != "scam"


def test_new_scam_types():
    cases = {
        "Rs 10,000 has been mistakenly sent to your account. Please return it to 9123456780@ybl": "“Money sent by mistake” trick",
        "BUY BN19700PE@500 TG 700/900. PAY 25000/- FOR 1 YEAR JACKPOT SERVICE": "Investment scam",
        "InstantLoan Credited : Rs.2,50,000 Pre-approved. Use UPI to withdraw": "Fake loan offer",
        "Sir aapka beta police custody me hai, case khatam karne ke liye abhi 50000 bhejiye warna FIR ho jayegi": "Fake police or legal threat",
    }
    for msg, family in cases.items():
        v = checker.check(msg)
        assert v.level != "clear" and v.family == family, (msg, v.level, v.family)


def test_hindi_word_order_for_electricity():
    msg = "आपका बिजली बिल बकाया है, आज रात कनेक्शन काट दिया जाएगा। तुरंत 9876501234 पर कॉल करें।"
    assert checker.check(msg).family == "Fake electricity or gas bill"


def test_text_model_does_not_memorise_phone_numbers():
    a = checker.check("call me at 9123400005 when you reach").text_model
    b = checker.check("call me at 9812765430 when you reach").text_model
    assert a["probability"] == b["probability"]
    assert not any(ch.isdigit() for w in a["pushed_by"] for ch in w)


# Found by the second judge-style review
def test_brand_owned_domains_are_trusted():
    v = checker.check("Paytm: Rs 300 received from Anil Kumar. View: https://p.paytm.me/xCTH/abcd", sender="VM-PAYTMB-S")
    assert v.level == "clear"
    v = checker.check("Your SBI account statement for Nov is ready. Login at https://sbiyono.sbi", sender="AX-SBIINB-S")
    assert v.level == "clear"


def test_registered_sender_lowers_but_never_clears_a_request():
    msg = "Your card is blocked. Share the OTP with our executive to unblock it."
    assert checker.check(msg, sender="AX-HDFCBK-T").level != "clear"


def test_more_scam_types():
    for msg in [
        "Mai aapke ghar ke paas wali Army unit se hoon. Pehle 1 rupee bhej ke check kar lo QR scan karke, phir poora payment aa jayega",
        "Hey it's Rohan, stuck at the airport, lost my wallet. Can you GPay 3000 to sharma.r@okaxis? Will return tomorrow, dont call, battery low",
        "Please buy 5 Amazon gift cards of Rs 5000 each and send me the codes urgently. I am in a meeting. - Your CEO",
        "Electricity department: aapka meter expired ho gaya hai. 8900012345 pe call kare warna kal supply band",
        "Dear SlM user your document verification is Pending. Your Service will Blocked within 24 Hrs. Call 8700000056",
        "Re-activate your account by sharing the OTP received on your phone with our executive",
    ]:
        assert checker.check(msg).level != "clear", msg


def test_saving_a_new_number_is_not_a_scam():
    assert checker.check("Didi, aaj shaam ko ghar aa jaana. Mera naya number save kar lo").level == "clear"
