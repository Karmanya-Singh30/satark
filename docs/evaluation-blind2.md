# Satark evaluation

Real-world set: 46 messages (25 scam, 21 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/blind2.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 0.74 | 0.56 | 0.64 | 11 of 25 | 5 of 21 |
| Text model only | 0.70 | 0.84 | 0.76 | 4 of 25 | 9 of 21 |
| Satark (rules + text model) | 0.80 | 0.64 | 0.71 | 9 of 25 | 4 of 21 |

At the stricter **Likely scam** level alone: precision 1.00, recall 0.20, 0 genuine messages flagged.

Scams Satark missed:

- (job_scam_fake_company, score 36) Welcome to jio relaince sms job (Mumbai) Jio reliance office address Pt no: rg1a, g block, bandra kurla complex, bandra east, mumbai, mahara
- (echallan_apk, score 14) Your vehicle challan has been generated. Download the receipt from the link below.
- (fake_beneficiary_alert, score 39) Dear XXX customer, you recently added a nominee to your account named XXXXX. You will be able to send funds to this nominee after 30 mins
- (kyc_whatsapp_malware_file, score 42) URGENTLY REQUIRED:- Your Bank of Maharashtra ReKYC pending for Bank of Maharashtra CustId XXXX.Complete ReKYC Last 13.may2025.to avoid A/c b
- (govt_scheme_free_money, score 33) Considering the financial crisis faced by Indian citizens, the Finance Ministry has decided to provide Rs 46,715 to each individual to ease 
- (sim_kyc_block, score 45) Dear SlM user your document verification is Pending Please call our customer Service at 8700000056 Your Service will Blocked within 24 Hrs. 
- (fake_credit_card_dispatch, score 22) Hello User Your credit card XXXX5969 can be dispatched. Fill your detail to check the status. Tnc apply
- (fake_credit_card_dispatch, score 37) Notification : Your credit card XXX55905 of limit 400000 Rs can be ready to dispatch. Please confirm your few details now.
- (fake_credit_card_dispatch, score 11) Out for delivery – Credit card with ID FNWUEXXXXXX Will be delivered by tomorrow. Please verify few details now.

Genuine messages Satark flagged:

- (govt_advisory_rbi, score 62) Don't pay fees or charges to get large sums in return.
RBI/RBI Governor/Government never sends such email/SMS/call,
- (bank_rekyc_reminder, score 55) Your Axis Bank Savings A/c XX1234 is nearing the Re-KYC due date. Please check and update your details by clicking here: https://www.axisban
- (telecom_advisory_dot, score 73) Never respond to emails/embedded links in messages/calls asking your User ID/password/debit card number/PIN/CVV/OTP etc. to update or verify
- (bank_mobile_number_verification, score 72) Dear Customer,
TRAI has informed that your Mobile number ********** stands discontinued. If the number is still linked to your account, kind

## 2. Disguised scams

Each of the 25 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 60% | 64% |
| Look-alike letters | 44% | 72% |
| Invisible characters | 44% | 72% |
| Digits for letters | 48% | 72% |
| Spaced-out letters | 28% | 64% |
| All tricks mixed | 44% | 72% |
| Emoji inside words* | 48% | 72% |
| Small capital letters* | 44% | 72% |
| Accent marks on letters* | 44% | 72% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns. The first five disguises use the same letter tables as the clean-up step, so they show the step works rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.

