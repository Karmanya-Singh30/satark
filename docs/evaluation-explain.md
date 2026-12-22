## Deletion test

Flagged scams with highlights: 75
- Highlights blanked: falls to 'No scam signs found' in 74 of 75 (99%); score drops by 59 points on average
- Up to the same amount of other, random words blanked: 0.6 of 75 (1%); score drops by -0 points on average
- Text model alone (the rules are built from the highlights, so only this part is a real test): blanking the highlights lowers its scam probability by 13 points, blanking random other words by -1

## Calibration: Development set (71 messages)

| Satark said | Really scams |
|---|---|
| Likely scam | 33 of 33 (100%, 95% CI 90 to 100%) |
| Be careful | 6 of 9 (67%, 95% CI 35 to 88%) |
| No scam signs found | 6 of 29 (21%, 95% CI 10 to 38%) |

Expected calibration error (5 bins): 0.079 (bootstrap 95% interval 0.064 to 0.152). Brier score: 0.089. About 63% of these messages are scams; with fewer scams in a real inbox, each warning level would be right less often.

## Calibration: Blind sets 1 and 2 together (86 messages)

| Satark said | Really scams |
|---|---|
| Likely scam | 23 of 23 (100%, 95% CI 86 to 100%) |
| Be careful | 13 of 14 (93%, 95% CI 69 to 99%) |
| No scam signs found | 9 of 49 (18%, 95% CI 10 to 31%) |

Expected calibration error (5 bins): 0.102 (bootstrap 95% interval 0.074 to 0.177). Brier score: 0.101. About 52% of these messages are scams; with fewer scams in a real inbox, each warning level would be right less often.

