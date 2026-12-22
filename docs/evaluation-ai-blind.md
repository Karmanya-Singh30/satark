# Satark evaluation

Real-world set: 40 messages (20 scam, 20 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/blind.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 1.00 | 0.65 | 0.79 | 7 of 20 | 0 of 20 |
| Text model only | 0.78 | 0.70 | 0.74 | 6 of 20 | 4 of 20 |
| Satark (rules + text model) | 1.00 | 0.70 | 0.82 | 6 of 20 | 0 of 20 |

At the stricter **Likely scam** level alone: precision 1.00, recall 0.35, 0 genuine messages flagged.

Scams Satark missed:

- (stock_tips, score 39) still suffering from trading in share market? start earning 50K per month with indias leading SEBI REGISTERED Advisory to know more give mis
- (stock_tips, score 30) DEAR STOCK MARKET TRADER TODAY LOSS IN YOUR ACCOUNT STOP TRADE FOR YOUR SELF JUST LOW INVEST PROFT 60/80K DAILY https:/ api.whatsapp.com/sen
- (telecom_sim_upgrade, score 25) Vi 5G network is live. Click on the link below or call on XXXXXX number to upgrade
- (stock_tips, score 39) LOOK
EXPIRY SPECIAL HEDGING STRATEGY
BN CE 31800 HIGH 176 BUY 85
HOLD BN PE 31800.
Dear Traders,
PAY 24,999/- GET 1 YEAR SERVICE.
HURRY UP C
- (job_scam, score 30) Your resume is reviewed in our company and the salary is 9700 RS.
- (free_subscription_offer, score 25) Due to the CoronaVirus pandemic worldwide, Netflix is giving some free pass for their platform during the period of isolation. Run on the si

## 2. Disguised scams

Each of the 20 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 70% | 70% |
| Look-alike letters | 60% | 70% |
| Invisible characters | 60% | 70% |
| Digits for letters | 65% | 70% |
| Spaced-out letters | 60% | 70% |
| All tricks mixed | 60% | 70% |
| Emoji inside words* | 60% | 70% |
| Small capital letters* | 60% | 70% |
| Accent marks on letters* | 60% | 70% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns. The first five disguises use the same letter tables as the clean-up step, so they show the step works rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.

## 3. With the local AI

Model: `qwen2.5:3b` through Ollama, temperature 0.

The AI answered 40 of 40 messages.

| Detector | Precision | Recall | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|
| Local AI alone (zero-shot) | 0.73 | 0.95 | 1 of 20 | 7 of 20 |
| Satark without AI | 1.00 | 0.70 | 6 of 20 | 0 of 20 |
| Satark with AI | 0.79 | 0.95 | 1 of 20 | 5 of 20 |

The AI quoted 34 pieces of evidence; 3 failed the check (not in the message, too short to prove anything, or an unknown tactic) and were thrown away.
Median time per answer: 1.5 s.

Genuine messages the AI pushed into a warning: 5
- (govt_advisory_certin) As part of Cyber Swachhta Pakhwada, CERT-In Gol advises you to keep your digital devices bot free. Get the bot removal tool at https://www.c
- (govt_advisory_certin) Dear Customer, your device is probably infected with botnet malware. As per Govt of India's Cyber Swachhta Project, please visit http://cybe
- (credit_card_application_consent) Thankyou for your interest in SBI Credit Card(APPCODE XXXXX). Please send this SMS to 93XXXXXX55 within next 3 hrs as consent for Bureau inf
- (bank_upi_link_alert) HDFC Bank: Dear Customer, we got a request for linking your account for UPI 652. Do not share your Credit card details/One time password or 
- (bank_mandate_alert) Mandate registration - umrnsbin[protected] for rs 28, 952.00 issued to hdfcltd received today.in case of any issues please contact branch.
Scams the AI newly caught: 5
- (stock_tips) still suffering from trading in share market? start earning 50K per month with indias leading SEBI REGISTERED Advisory to know more give mis
- (stock_tips) DEAR STOCK MARKET TRADER TODAY LOSS IN YOUR ACCOUNT STOP TRADE FOR YOUR SELF JUST LOW INVEST PROFT 60/80K DAILY https:/ api.whatsapp.com/sen
- (telecom_sim_upgrade) Vi 5G network is live. Click on the link below or call on XXXXXX number to upgrade
- (stock_tips) LOOK
EXPIRY SPECIAL HEDGING STRATEGY
BN CE 31800 HIGH 176 BUY 85
HOLD BN PE 31800.
Dear Traders,
PAY 24,999/- GET 1 YEAR SERVICE.
HURRY UP C
- (free_subscription_offer) Due to the CoronaVirus pandemic worldwide, Netflix is giving some free pass for their platform during the period of isolation. Run on the si
Genuine messages the AI pushed up to Likely scam: 0
"Likely scam" without AI: right 7 of 7 times.
"Likely scam" with AI: right 10 of 10 times.
