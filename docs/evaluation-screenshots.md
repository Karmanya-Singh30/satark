# Screenshots: reading a message from a picture

`scripts/eval_screenshots.py` draws each test message as a chat bubble (Latin script only), reads it back offline with RapidOCR, and checks the text Satark reads. These are clean, generated screenshots; real phone screenshots with other fonts, dark mode or cropping may read worse.

| Set | Same verdict as the typed text | Median character error rate | Scams flagged: typed / screenshot |
|---|---:|---:|---:|
| Blind set 2 (46 messages) | 45 of 46 | 0.2% | 22 of 25 / 22 of 25 |
| Real alerts (17 scams) | 17 of 17 | 0.0% | 17 of 17 / 17 of 17 |

Drawn in DejaVu Sans, no scam in either set was lost by reading it from a screenshot. The one different verdict is a genuine message that is flagged when typed but not from the screenshot. A misread letter can still break a key word or a link. Hindi screenshots are not tested: the bubble renderer only draws Latin script.

The bubbles are drawn in DejaVu Sans, so the script needs that font to reproduce these figures. With Pillow's built-in fallback font (what Windows uses without DejaVu), blind set 2 also gives 45 of 46 and 22 of 25.

Pictures under 900 px on their longer side are enlarged before reading, because small text otherwise loses spaces and words. The bubbles above are 760 px wide, so most of them take this path. Full phone screenshots are larger and are read as before: these figures do not measure them.
