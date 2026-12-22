# Satark evaluation

Real-world set: 71 messages (45 scam, 26 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/realworld.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 0.90 | 0.84 | 0.87 | 7 of 45 | 4 of 26 |
| Text model only | 0.75 | 0.89 | 0.82 | 5 of 45 | 13 of 26 |
| Satark (rules + text model) | 0.91 | 0.87 | 0.89 | 6 of 45 | 4 of 26 |

At the stricter **Likely scam** level alone: precision 1.00, recall 0.71, 0 genuine messages flagged.

Scams Satark missed:

- (task_job, score 44) Dear you have passed our interview, wage is Rs 8000/ day. Please contact discuss detail: wa.me/91XXXXXXXX78 SSBO.
- (courier_customs, score 20) Your package is currently processing at our facility. For the most up-to-date information on import charges, please visit our website:..
- (upi_refund, score 37) Kindly acknowledge that your account is to be credited with Rs. 3000. Enter your information and check now (a bogus short link will be provi
- (cc_due, score 28) Dear Customer, please pay your missed total amount due of Rs 2,786.74 or minimum amount due of Rs 140 on your ICICI Bank credit card ending 
- (romance, score 19) Are you Feeling Alone in your life… a sweet call can achieve your dreams, friendship -dating-partner is waiting for you. Call Neha (a fake n
- (lottery, score 42) Your mobile no. has won Rs 1.85 crore and a car in awards by Hyundai Motor USA. To Claim send your names, mobile no, Address, JOB Reply to (

Genuine messages Satark flagged:

- (govt_tax, score 55) Dear AAXXXXXX1R, AVOID LAST DAY RUSH. Stay ahead. File your ITR early on the e-Filing portal. Due date: 31st July 2026. Ignore if already fi
- (govt_tax, score 59) प्रिय BRXXXXXXXK, आपके डी.एस.सी. की वैधता की त्वरित जाँच करने का समय है। यदि आपको डी.एस.सी. का उपयोग करते समय कोई त्रुटि संदेश मिले, तो नवीन
- (bank_alert, score 70) You have added/modified a beneficiary Kyc update to HDFC bank netbanking, for online transfer funds through NEFT/RTGS/IMPS.
- (telecom_advisory, score 72) ऐसे किसी भी धोखाधड़ी वाले मैसेज से सावधान रहें जो आपको अतिरिक्त मोबाइल डेटा का फायदा लेने के लिए किसी लिंक पर क्लिक करने के लिए कहें. ईमेल य

## 2. Disguised scams

Each of the 45 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 87% | 87% |
| Look-alike letters | 49% | 87% |
| Invisible characters | 47% | 87% |
| Digits for letters | 49% | 87% |
| Spaced-out letters | 38% | 76% |
| All tricks mixed | 42% | 87% |
| Emoji inside words* | 49% | 87% |
| Small capital letters* | 49% | 87% |
| Accent marks on letters* | 47% | 87% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns. The first five disguises use the same letter tables as the clean-up step, so they show the step works rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.

