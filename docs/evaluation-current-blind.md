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

