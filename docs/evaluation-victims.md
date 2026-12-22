# Real scam messages from police, bank and fact-check alerts

Collected 22 Dec 2026, after the other sets, and never used for training or tuning. Each text is quoted word for word by its source; some sources left out the link or number (see notes in data/victims.jsonl). Scams only, so this measures catches, not false alarms.

| Satark said | Score | Closest earlier message | Scam type | Source |
|---|---|---|---|---|
| Be careful | 71 | 0.40 | reward_points | [Free Press Journal](https://www.freepressjournal.in/amp/mumbai/fpj-cyber-secure-chartered-accountant-duped-of-916-lakh-in-reward-points-scam) |
| Likely scam | 84 | 0.71 | electricity | [Free Press Journal](https://www.freepressjournal.in/amp/mumbai/fpj-cyber-secure-elderly-mumbai-resident-swindled-of-173-lakh-in-cyber-fraud-case) |
| Likely scam | 88 | 1.00 | kyc_block | [The Tribune](https://www.tribuneindia.com/news/jalandhar/fraudsters-on-prowl-sbi-warns-customers-of-sms-scam-431536) |
| Likely scam | 96 | 0.46 | sim_kyc | [Zee News (Delhi Police cyber cell warning)](https://zeenews.india.com/technology/kyc-verification-delhi-police-warns-users-against-these-fake-messages-here-s-how-to-avoid-the-trap-2363706.html/amp) |
| Likely scam | 86 | 0.65 | courier_india_post | [The Statesman (PIB Fact Check / India Post notice)](https://www.thestatesman.com/india/india-post-your-package-has-arrived-this-viral-sms-is-stealing-your-data-1503438389.html) |
| Likely scam | 96 | 1.00 | tax_refund | [India TV News fact check (PIB Fact Check / Income Tax Dept warning)](https://www.indiatvnews.com/fact-check/fact-check-income-tax-refund-of-rs-15490-approved-for-taxpayers-viral-message-2023-08-04-884766) |
| Likely scam | 95 | 1.00 | wallet_kyc_block | [BOOM Live](https://www.boomlive.in/fake-news/paytm-kyc-suspended-how-a-phishing-scam-can-empty-your-wallet-6190) |
| Be careful | 67 | 0.99 | tax_refund | [BOOM Live (I-T Dept phishing warning)](https://www.boomlive.in/fake-news/received-it-refund-message-on-sms-beware-of-phishing-says-it-dept-6154) |
| Likely scam | 84 | 0.99 | lottery_kbc | [BOOM Live](https://www.boomlive.in/viral-fake-kbc-lottery-promising-rs-25-lakhs-traced-to-pakistan) |
| Likely scam | 92 | 1.00 | electricity_cut | [Zee News (Maharashtra Cyber Cell warning)](https://zeenews.india.com/technology/whatsapp-electricity-bill-scam-alert-fraudsters-asking-you-to-clear-your-bill-read-the-message-again-2496316.html) |
| Likely scam | 90 | 0.48 | job_task | [Newschecker Scam Watch](https://newschecker.in/scam-watch/fraud-terror-and-trail-of-death-the-telegram-task-scam-spreading-fast-in-india) |
| Likely scam | 97 | 0.42 | kyc_pan_block_apk | [Microsoft Threat Intelligence blog](https://www.microsoft.com/en-us/security/blog/2023/11/20/social-engineering-attacks-lure-indian-users-to-install-android-banking-trojans/) |
| Be careful | 78 | 0.88 | kyc_pan_block | [India.com (PIB Fact Check post, Aug 19 2024)](https://www.india.com/business/fake-sms-alert-govt-issues-urgent-warning-on-fake-india-post-pan-card-messages-7189984/) |
| Likely scam | 94 | 1.00 | kyc_account_block | [Outlook Business (PIB Fact Check, May 18 2022)](https://www.outlookbusiness.com/news/govt-alerts-about-fake-sms-fraud-targeting-sbi-customers-know-what-to-do-if-you-are-a-victim-news-198037) |
| Likely scam | 98 | 1.00 | kyc_pan_block | [Free Press Journal (Mumbai Cyber Safe)](https://www.freepressjournal.in/amp/mumbai/mumbai-cyber-safe-how-scammers-are-committing-online-banking-fraud-with-fake-kyc-update-smses) |
| Likely scam | 96 | 0.58 | gas_connection_cut | [Free Press Journal (Mumbai police case)](https://www.freepressjournal.in/mumbai/mumbai-maharashtra-administrative-tribunal-employee-duped-of-25515-after-fake-gas-bill-message-accused-under-lens) |
| Likely scam | 80 | 0.95 | reward_points_apk | [LatestLY (PIB Fact Check)](https://www.latestly.com/social-viral/fact-check/did-sbi-ask-customers-to-redeem-reward-points-worth-inr-9980-via-message-pib-fact-check-calls-it-fake-7073674.html) |

- Flagged (all): 17 of 17
- Flagged (not the same template): 7 of 7
- Flagged (unlike anything earlier): 4 of 4

"Not the same template" is below 0.85 similarity to every message in the earlier sets; "unlike anything earlier" is below 0.55, the cut-off the app uses for "Reported before".
