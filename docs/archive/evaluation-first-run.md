# Satark evaluation

Real-world set: 71 messages (45 scam, 26 genuine), each quoted verbatim on a public news, government, bank or fact-check page. None of them is used for training. Sources are listed in `data/realworld.jsonl`.

## 1. Real-world messages

A message counts as flagged when Satark says **Be careful** or **Likely scam**.

| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |
|---|---:|---:|---:|---:|---:|
| Rules only | 0.81 | 0.58 | 0.68 | 19 of 45 | 6 of 26 |
| Text model only | 0.74 | 0.89 | 0.81 | 5 of 45 | 14 of 26 |
| Satark (rules + text model) | 0.77 | 0.67 | 0.71 | 15 of 45 | 9 of 26 |

At the stricter **Likely scam** level alone: precision 0.94, recall 0.36, 1 genuine messages flagged.

Scams Satark missed:

- (it_refund, score 31) You have been approved a tax refund of Rs 15,490 and the amount will be credited to your account number 5xxxxx6755. If this is not correct p
- (task_job, score 24) Dear you have passed our interview, wage is Rs 8000/ day. Please contact discuss detail: wa.me/91XXXXXXXX78 SSBO.
- (cc_points, score 18) Dear customer your SBI CREDIT CARD point worth Rs6897 expired by 05/08/2018. Kindly convert your points into cash by click here
- (cc_points, score 22) Dear customer your INDUSIND Credit Card point worth Rs8897 expired by 05/08/2018. Kindly convert your points into cash by click here
- (pm_scheme, score 22) Under Free Mobile Recharge Scheme by Prime Minister Narendra Modi all Indian users have been promised to give free recharge of Rs 239 for 28
- (pm_scheme, score 25) सभी नागरिकों को PM योजना के तहत दो हज़ार रुपए का भत्ता प्रदान किया गया है अपने bank खाते में प्राप्त करने के लिए click करें.
- (pm_scheme, score 8) Dear Customer, your A/C*7865 credited for Rs Rs 2,67,000 under Govt Yojana
- (courier_customs, score 0) Your package is currently processing at our facility. For the most up-to-date information on import charges, please visit our website:..
- (upi_refund, score 28) Kindly acknowledge that your account is to be credited with Rs. 3000. Enter your information and check now (a bogus short link will be provi
- (cc_due, score 14) Dear Customer, please pay your missed total amount due of Rs 2,786.74 or minimum amount due of Rs 140 on your ICICI Bank credit card ending 
- (romance, score 0) Are you Feeling Alone in your life… a sweet call can achieve your dreams, friendship -dating-partner is waiting for you. Call Neha (a fake n
- (lottery, score 31) Your mobile no. has won Rs 1.85 crore and a car in awards by Hyundai Motor USA. To Claim send your names, mobile no, Address, JOB Reply to (
- (giveaway, score 19) This event will give out 3000 gifts, everyone who participates in the event will have to opportunity to get…
- (kyc_block, score 21) Dear Customer, Your SBI bank documents have expired, please click here to update it.
- (it_refund, score 0) Dear XXX ,lncome Tax e-filling requires you to click xxx in-order to submit a formal request for your approved refund of Rs 47,322.89 which 

Genuine messages Satark flagged:

- (govt_tax, score 36) Dear AAXXXXXXIA, Urgent: Your AY 2026-27 ITR is pending for verification. e-Verify now to avoid any impact on return processing. Ignore if e
- (govt_tax, score 40) Dear AAXXXXXX1R, AVOID LAST DAY RUSH. Stay ahead. File your ITR early on the e-Filing portal. Due date: 31st July 2026. Ignore if already fi
- (govt_tax, score 35) प्रिय BRXXXXXXXK, आपके डी.एस.सी. की वैधता की त्वरित जाँच करने का समय है। यदि आपको डी.एस.सी. का उपयोग करते समय कोई त्रुटि संदेश मिले, तो नवीन
- (govt_tax, score 99) प्रिय BRXXXXXXXK , नि.व.25-26 के लिए आपका आई.टी.आर. सत्यापन लम्बित है, आधार-ओ.टी.पी./नेट-बैंकिंग इत्यादि के इस्तेमाल से पोर्टल पर आई.टी.आर. 
- (bank_alert, score 47) You have added/modified a beneficiary Kyc update to HDFC bank netbanking, for online transfer funds through NEFT/RTGS/IMPS.
- (bank_alert, score 35) Money transferred INR 15,975 from HDFC Bank account number to account number ****3920,
- (telecom_advisory, score 45) IMPORTANT: Beware of the fraudulent messages asking to you call any number for verification/download any app to update your KYC/Aadhaar deta
- (telecom_advisory, score 50) ऐसे किसी भी धोखाधड़ी वाले मैसेज से सावधान रहें जो आपको अतिरिक्त मोबाइल डेटा का फायदा लेने के लिए किसी लिंक पर क्लिक करने के लिए कहें. ईमेल य
- (bank_alert, score 40) IDBI Bank thanks you for participating in the Debit Card Usage campaign. Congratulations for receiving Rs 5,000

## 2. Disguised scams

Each of the 45 real scams is rewritten with a trick scammers use to slip past keyword filters, applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.

| Disguise | Clean-up step off | Clean-up step on |
|---|---:|---:|
| Original text | 67% | 67% |
| Look-alike letters | 31% | 67% |
| Invisible characters | 29% | 67% |
| Digits for letters | 42% | 67% |
| Spaced-out letters | 24% | 58% |
| All tricks mixed | 29% | 67% |

With the clean-up step off, the rules and the text model both read the raw text, as a plain keyword filter would. The text model was trained once, on cleaned text, and is the same in both columns.

