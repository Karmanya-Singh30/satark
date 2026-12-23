# Satark: full results

Current figures are reproduced by the script named next to them, except where a section says otherwise. First-run and before-hardening figures came from earlier versions of the code, and git history cannot prove which sets were unseen. The README has the short version.

## Results

Every test message is quoted word for word on a public page: news reports, police and government advisories, bank warnings and fact-checks. None is used for training. The scripts named below reproduce the numbers, except in the fine-tuning section.

**Real scam alerts collected last** (`data/victims.jsonl`, `evaluation-victims.md`). After everything else was built, 17 scam messages were gathered from police, bank and PIB Fact Check alerts that quote the exact text and say people were targeted or lost money (one cost a tribunal employee ₹25,515, another a chartered accountant ₹9.16 lakh). Satark flagged **17 of 17**. Most reuse templates already in the earlier sets; of the 7 that don't, it flagged 7, and of the 4 unlike anything earlier, 4. This set has no genuine messages, so it shows catches, not false alarms.

**Blind results** (first run, before any fix they led to):

| Blind set | Scams caught | Genuine messages flagged | Report |
|---|---:|---:|---|
| Set 1 (40 messages) | 12 of 20 | 1 of 20 | `evaluation-blind.md` |
| Set 2 (46 messages) | 16 of 25 | 4 of 21 | `evaluation-blind2.md` |
| **Both** | **28 of 45 (62%)** | **5 of 41 (12%)** | |

On blind set 1, the first run reported 14 caught. Two were caught for a wrong reason (masked phone numbers such as `07XXXXXXX21` read as disguised letters); after fixing that bug it was 12, and 12 is the number above.

**Now, without the local AI** (`scripts/evaluate.py`; these sets were used to find fixes, so they are no longer blind):

| Set | Scams caught | Genuine flagged |
|---|---:|---:|
| Development (71) | 39 of 45 | 3 of 26 |
| Set 1 (40) | 14 of 20 | 0 of 20 |
| Set 2 (46) | 22 of 25 | 1 of 21 |

**How much each warning level means** (`scripts/eval_explain.py`, both blind sets together, current version, without the local AI, 95% Wilson intervals):

| Satark said | Really a scam |
|---|---|
| Likely scam | 23 of 23 (86% to 100%) |
| Be careful | 13 of 14 (69% to 99%) |
| No scam signs found | 9 of 49 were scams (10% to 31%) |

About half of these messages are scams. In a real inbox, where most messages are genuine, each warning level would be right less often. On the first run on the real-world messages (a set used for development since), one genuine message (a police "digital arrest" awareness post) did reach "Likely scam"; a later fix taught Satark that a message made mostly of safety advice isn't a threat.

**With the local AI** (`python scripts/evaluate.py --data data/blind.jsonl --llm`, and the same for `blind2.jsonl`; `qwen2.5:3b`, temperature 0, one run; `evaluation-ai-blind.md`, `evaluation-ai-blind2.md`):

| Both blind sets, no longer blind (45 scams, 41 genuine) | Without the local AI | With the local AI |
|---|---:|---:|
| Scams caught | 36 of 45 | 44 of 45 |
| Genuine messages flagged | 1 of 41 | 14 of 41 |
| "Likely scam" that really was a scam | 23 of 23 (86% to 100%) | 30 of 31 (84% to 99%) |
| "Be careful" that really was a scam | 13 of 14 (69% to 99%) | 14 of 27 (34% to 69%) |
| "No scam signs found" that was a scam | 9 of 49 (10% to 31%) | 1 of 28 (1% to 18%) |

**The local AI (`qwen2.5:3b`) is a trade-off, not an upgrade.** It caught 8 more scams (stock tips, a SIM "upgrade", a free-subscription offer and others) but pushed 13 more genuine messages into a warning: bank KYC, card and mandate alerts, CERT-In advisories and similar official messages. It also raised one already-flagged genuine message to "Likely scam". It threw away 5 of its own 85 quotes because they failed the check, but a quote that passes only proves the words are in the message, not that the AI read them correctly. And since the AI can only raise a score, it can add false alarms and never remove one. A typical answer took 1.5 seconds on a laptop GPU (RTX 4050).

**Rules, text model and both together** (blind set 2, first run): rules alone caught 14 of 25 and flagged 5 of 21 genuine; the text model alone caught 21 of 25 but flagged 9 of 21; Satark caught 16 and flagged 4. The text model finds more scams but raises far more false alarms, so on its own it can never raise more than "Be careful", and only when it is very sure; every stronger warning comes with a reason you can see.

**Do the highlights explain the verdict?** For each flagged scam, Satark re-checks the message with the highlighted words blanked out ("If the highlighted parts were removed", under How Satark decided). 74 of 75 flagged scams fall to "No scam signs found"; blanking the same amount of other words does so for 1%. The rules are built from those very words, so the honest test is the text model alone: blanking the highlights lowers its scam score by 13 points on average, blanking other words by about 0.

**Disguised scams.** Each scam was rewritten with tricks scammers use against keyword filters and checked with the clean-up step off and on. On blind set 2 (current version), the clean-up step lifts catches from 40–76% to 84–92%. These are the tricks the clean-up step was built for.

| Disguise | Clean-up off | Clean-up on |
|---|---:|---:|
| None | 84% | 88% |
| Look-alike letters | 68% | 92% |
| Invisible characters | 64% | 92% |
| Digits for letters | 76% | 92% |
| Spaced-out letters | 40% | 84% |
| Emoji inside words | 68% | 92% |
| Small capital letters | 68% | 92% |
| Accent marks on letters | 64% | 92% |

Disguised messages can score higher than plain ones because the disguise is itself evidence. These disguises use the same letter tables as the clean-up step, so they show the step works, not that it covers every trick. The red team below tests tricks it wasn't built for.

**Red team: can a scammer reword past it?** (`satark/redteam.py`, `evaluation-redteam.md`). An attacker rewrites a caught scam a few words at a time, the way a scammer would (synonyms, Hinglish, vowels dropped, polite filler, a fake "we never ask for your OTP" line, a hidden link), keeping the link, number and request intact, until Satark says "No scam signs found". The same attacker runs live in the app: press **Try to fool Satark** under any warning.

| Attack | Fooled within 5 edits |
|---|---:|
| First attack, before any hardening (blind set 2) | 21 of 22 (95%) |
| Same attack styles now | 13 of 22 (59%) |
| New styles found in review (partial vowel drops, letter swaps, split words), before their repair | 17 of 22 (77%) |
| Same styles now | 13 of 22 (59%) |
| Second batch found in review (dots inside words, doubled letters), before their repair | 16 of 22 (73%) |
| Same styles now | 15 of 22 (68%) |
| Styles still never seen by the defence (spaces inside words, a different synonym list) | 19 of 22 (86%) |
| Same unseen styles on the real alerts | 15 of 17 (88%) |

Each repair was general (for example, fixing misspelt key words), not a list of the attacker's rewrites, and once a style was used to build a repair its later number stops counting as a held-out test. The last two rows are the honest picture: new rewording tricks usually get through. That is why the attacker ships with the app, and why Satark's advice is to treat any message asking for money, codes or an app with care whatever the verdict says.

**Reported before** (`satark/provenance.py`, `evaluation-provenance.md`). When a warning's wording closely matches a scam already published by a fact-checker or the police, Satark names the source and date and links to the report. This never changes the score. Tested with each set left out of the index, it found a match for 7 of 90 scams; with the full index the app uses, no genuine message reaches the threshold (the closest scores 0.51 against a cut-off of 0.55), but that cut-off was tuned on these same sets.

**Screenshots.** Satark can read a screenshot of a message offline (RapidOCR). On generated chat-bubble screenshots of blind set 2, drawn in DejaVu Sans, it gave the same verdict as the typed text for 45 of 46 messages and flagged the same 22 of 25 scams; a misread letter can still break a key word (`evaluation-screenshots.md`).

**Limits of these numbers.**

- The sets are small (45 blind scams, 17 real alerts) and almost all English, because public pages rarely quote Hindi scam texts word for word.
- Blind set 2 was the main set for the red-team work, and the development and blind sets are in the "Reported before" index, so none of them is blind any more. The real alerts set is the only one collected after the last change.
- The text model is trained only on `data/handwritten.jsonl`: 188 messages written for this project, plus rewritten copies made by the attacker's first set of edit styles. Phone numbers, links, UPI IDs and amounts become placeholders before it learns. I wrote the corpus because the best-known public set, the UCI SMS Spam Collection, is general promotional spam rather than Indian scams, and the dataset sites couldn't be reached from the build environment.
- The local AI's numbers come from one run per model, both small. Another model, or another run, can differ.

## Fine-tuning trial with Adaption: no model trained

The aim was to fine-tune `Qwen3.5-0.8B` on [Adaption](https://adaptionlabs.ai) and use it in place of `qwen2.5:3b` if it missed fewer scams without raising more false alarms. It did not get that far, so there are no fine-tuned results and the default is still `qwen2.5:3b`.

**What stopped it.** `scripts/build_finetune.py` builds 188 training rows from `data/handwritten.jsonl`; Adaption's training for that model asks for at least 1,000. Two dataset-expansion jobs on Adaption returned 995 new rows that could not be used:

| Check on the 995 new rows | Result |
|---|---|
| Could not be parsed (no message in the expected place, or a broken answer) | 89 |
| Duplicates, or too close to a test message | 7 |
| Rows labelled genuine | 0 (993 scam, 2 suspicious) |
| Hindi / Hinglish among the 988 left after removing duplicates, by a rough word check | 0 / 2 |
| Different tactic codes in rows with a readable message, against the app's own 28 | 146, of which 145 are not the app's |
| Rows with tactics whose codes are all the app's, of the 899 left after both checks | 0 of 892 (7 more list no tactics) |
| Rows with tactics whose quotes are all found in the message | 888 of 892 |

The likely cause, not tested, is how the data was uploaded: whole chat messages including the system prompt, so the instructions and labels were rewritten along with the messages. This is one trial, not a judgement of the service.

**Starting point measured for the comparison.** Satark with each model on both blind sets (no longer blind), one run at temperature 0:

| Satark with AI (45 scams, 41 genuine) | Scams caught | Genuine messages flagged |
|---|---:|---:|
| `qwen2.5:3b` | 44 of 45 | 14 of 41 |
| `qwen3.5:0.8b`, not fine-tuned | 39 of 45 | 9 of 41 |

The sets hold 1 Hindi and 1 Hinglish scam, and Satark warned on both with either model. They hold no genuine Hindi or Hinglish message, so no false-alarm rate can be given for those languages.

The downloaded Adaption rows are not in this repository. The `qwen3.5:0.8b` run also needed `think: false` added to the Ollama request, which Satark does not send, so `scripts/evaluate.py` alone does not reproduce it.
