# Screenshots: reading a message from a picture

`scripts/eval_screenshots.py` draws each test message as a chat bubble (Latin script only), reads it back offline with RapidOCR, and checks the text Satark reads. These are clean, generated screenshots; real phone screenshots with other fonts, dark mode or cropping may read worse.

| Set | Same verdict as the typed text | Median character error rate | Scams flagged: typed / screenshot |
|---|---:|---:|---:|
| Blind set 2 (46 messages) | 43 of 46 | 2.0% | 22 of 25 / 19 of 25 |
| Real alerts (17 scams) | 16 of 17 | 1.5% | 17 of 17 / 16 of 17 |

Reading from a screenshot loses some scams (3 of 25 on blind set 2, 1 of 17 on the real alerts), mostly where a misread letter breaks a key word or a link. Hindi screenshots are not tested: the bubble renderer only draws Latin script.
