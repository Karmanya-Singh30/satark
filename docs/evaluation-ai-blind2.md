# Satark evaluation

Real-world set: 46 messages (25 scam, 21 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/blind2.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 0.88 | 0.88 | 0.88 | 3 of 25 | 3 of 21 |
| Text model only | 0.74 | 0.92 | 0.82 | 2 of 25 | 8 of 21 |
| Satark (rules + text model) | 0.96 | 0.88 | 0.92 | 3 of 25 | 1 of 21 |

At the stricter **Likely scam** level alone: precision 1.00, recall 0.64, 0 genuine messages flagged.

Scams Satark missed:

- (job_scam_fake_company, score 29) Welcome to jio relaince sms job (Mumbai) Jio reliance office address Pt no: rg1a, g block, bandra kurla complex, bandra east, mumbai, mahara
- (echallan_apk, score 39) Your vehicle challan has been generated. Download the receipt from the link below.
- (fake_beneficiary_alert, score 37) Dear XXX customer, you recently added a nominee to your account named XXXXX. You will be able to send funds to this nominee after 30 mins

Genuine messages Satark flagged:

- (bank_mobile_number_verification, score 71) Dear Customer,
TRAI has informed that your Mobile number ********** stands discontinued. If the number is still linked to your account, kind

## 2. Disguised scams

Each of the 25 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 84% | 88% |
| Look-alike letters | 68% | 92% |
| Invisible characters | 64% | 92% |
| Digits for letters | 76% | 92% |
| Spaced-out letters | 40% | 84% |
| All tricks mixed | 68% | 92% |
| Emoji inside words* | 68% | 92% |
| Small capital letters* | 68% | 92% |
| Accent marks on letters* | 64% | 92% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns. The first five disguises use the same letter tables as the clean-up step, so they show the step works rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.

## 3. With the local AI

Model: `qwen2.5:3b` through Ollama, temperature 0.

The AI answered 46 of 46 messages.

| Detector | Precision | Recall | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|
| Local AI alone (zero-shot) | 0.65 | 0.88 | 3 of 25 | 12 of 21 |
| Satark without AI | 0.96 | 0.88 | 3 of 25 | 1 of 21 |
| Satark with AI | 0.74 | 1.00 | 0 of 25 | 9 of 21 |

The AI quoted 51 pieces of evidence; 2 failed the check (not in the message, too short to prove anything, or an unknown tactic) and were thrown away.
Median time per answer: 1.5 s.

Genuine messages the AI pushed into a warning: 8
- (govt_tax_nudge) ATTENTION PAN:
It was noticed that a claim of refund has been made in the Income-Tax Return for PAN: , for AY: 2025-26 filed by you.

Proces
- (bank_rekyc_reminder) Your Axis Bank Savings A/c XX1234 is nearing the Re-KYC due date. Please check and update your details by clicking here: https://www.axisban
- (debt_registry_nesl) .Dear User, a debt information has been submitted to NESL-IU. In order to get register/login and authenticate the information click the belo
- (bank_mandate_alert) Alert!HDFC Bank Mandate reference no: XYZ  issued to NJ INDIA INVEST PVT LTD with value Rs. 1000000.00 and frequency ADHO is received today 
- (bank_kyc_reminder) Dear Cardholder, pursuant to RBI guidelines on KYC, we require valid KYC document of your current address for your SBI Credit Card ending XX
- (bank_kyc_reminder) Dear Customer,Your account is due for KYC updation.Please visit the branch and submit copy of your ID proof with PAN Card or Form 60 immedia
- (telecom_recharge_reminder) Alert: Your Airtel number 9XXXXXXXXX may be suspended because you have not recharged. To keep this number active, recharge now with a pack w
- (bank_collection_lok_adalat) legal notice has been sent you for attending lok adalat camp at state legal service authority, high court campus, chennai-600104 on 18-aug-1
Scams the AI newly caught: 3
- (job_scam_fake_company) Welcome to jio relaince sms job (Mumbai) Jio reliance office address Pt no: rg1a, g block, bandra kurla complex, bandra east, mumbai, mahara
- (echallan_apk) Your vehicle challan has been generated. Download the receipt from the link below.
- (fake_beneficiary_alert) Dear XXX customer, you recently added a nominee to your account named XXXXX. You will be able to send funds to this nominee after 30 mins
Genuine messages the AI pushed up to Likely scam: 1
- (bank_mobile_number_verification) Dear Customer,
TRAI has informed that your Mobile number ********** stands discontinued. If the number is still linked to your account, kind
"Likely scam" without AI: right 16 of 16 times.
"Likely scam" with AI: right 20 of 21 times.
