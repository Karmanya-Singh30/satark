# Satark evaluation

Real-world set: 40 messages (20 scam, 20 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/blind.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 1.00 | 0.65 | 0.79 | 7 of 20 | 0 of 20 |
| Text model only | 0.75 | 0.60 | 0.67 | 8 of 20 | 4 of 20 |
| Satark (rules + text model) | 0.94 | 0.75 | 0.83 | 5 of 20 | 1 of 20 |

At the stricter **Likely scam** level alone: precision 1.00, recall 0.25, 0 genuine messages flagged.

Scams Satark missed:

- (stock_tips, score 31) DEAR STOCK MARKET TRADER TODAY LOSS IN YOUR ACCOUNT STOP TRADE FOR YOUR SELF JUST LOW INVEST PROFT 60/80K DAILY https:/ api.whatsapp.com/sen
- (telecom_sim_upgrade, score 19) Vi 5G network is live. Click on the link below or call on XXXXXX number to upgrade
- (stock_tips, score 38) LOOK
EXPIRY SPECIAL HEDGING STRATEGY
BN CE 31800 HIGH 176 BUY 85
HOLD BN PE 31800.
Dear Traders,
PAY 24,999/- GET 1 YEAR SERVICE.
HURRY UP C
- (job_scam, score 31) Your resume is reviewed in our company and the salary is 9700 RS.
- (free_subscription_offer, score 21) Due to the CoronaVirus pandemic worldwide, Netflix is giving some free pass for their platform during the period of isolation. Run on the si

Genuine messages Satark flagged:

- (bank_upi_link_alert, score 50) HDFC Bank: Dear Customer, we got a request for linking your account for UPI 652. Do not share your Credit card details/One time password or 

## 2. Disguised scams

Each of the 20 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 75% | 75% |
| Look-alike letters | 65% | 75% |
| Invisible characters | 65% | 75% |
| Digits for letters | 65% | 75% |
| Spaced-out letters | 65% | 75% |
| All tricks mixed | 65% | 75% |
| Emoji inside words* | 65% | 75% |
| Small capital letters* | 65% | 75% |
| Accent marks on letters* | 65% | 75% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns. The first five disguises use the same letter tables as the clean-up step, so they show the step works rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.

