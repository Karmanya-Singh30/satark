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

