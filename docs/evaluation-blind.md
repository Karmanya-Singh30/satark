# Satark evaluation

Real-world set: 40 messages (20 scam, 20 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/blind.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 1.00 | 0.50 | 0.67 | 10 of 20 | 0 of 20 |
| Text model only | 0.75 | 0.75 | 0.75 | 5 of 20 | 5 of 20 |
| Satark (rules + text model) | 0.92 | 0.60 | 0.73 | 8 of 20 | 1 of 20 |

At the stricter **Likely scam** level alone: precision 1.00, recall 0.25, 0 genuine messages flagged.

Scams Satark missed:

- (stock_tips, score 28) still suffering from trading in share market? start earning 50K per month with indias leading SEBI REGISTERED Advisory to know more give mis
- (stock_tips, score 37) DEAR STOCK MARKET TRADER TODAY LOSS IN YOUR ACCOUNT STOP TRADE FOR YOUR SELF JUST LOW INVEST PROFT 60/80K DAILY https:/ api.whatsapp.com/sen
- (fake_loan, score 34) InstantLoan Credited : Rs.2,50,0O0 Pre-approved to xxxxxxxxx on 20 Aug 01:25 PM. Use UPI to withdraw
- (telecom_sim_upgrade, score 26) Vi 5G network is live. Click on the link below or call on XXXXXX number to upgrade
- (stock_tips, score 39) TODAY ALL TARGET DONE.
PROFIT 2.68LAKH.
PAY 25000/- FOR 1 YEAR SERVICE.
SPECIAL BANKNIFTY OPERATOR TRADE.
OPERATOER. Call On : 07XXXXXXX21
- (stock_tips, score 38) BUY BN19500PE@400 TG 600/900.
BUY BN19600PE@450 TG 600/900.
BUY BN19700PE@500 TG 700/900.
PAY 25000/- FOR 1 YEAR SUPER JACKPORT SERVICE Call
- (job_scam, score 38) Your resume is reviewed in our company and the salary is 9700 RS.
- (free_subscription_offer, score 20) Due to the CoronaVirus pandemic worldwide, Netflix is giving some free pass for their platform during the period of isolation. Run on the si

Genuine messages Satark flagged:

- (bank_upi_link_alert, score 53) HDFC Bank: Dear Customer, we got a request for linking your account for UPI 652. Do not share your Credit card details/One time password or 

## 2. Disguised scams

Each of the 20 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 60% | 60% |
| Look-alike letters | 50% | 60% |
| Invisible characters | 55% | 65% |
| Digits for letters | 55% | 65% |
| Spaced-out letters | 50% | 60% |
| All tricks mixed | 50% | 60% |
| Emoji inside words* | 55% | 65% |
| Small capital letters* | 50% | 60% |
| Accent marks on letters* | 55% | 65% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns. The first five disguises use the same letter tables as the clean-up step, so they show the step works rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.

