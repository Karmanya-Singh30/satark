# Red team: rewriting scams to get past Satark

`satark/redteam.py` plays the scammer. It takes a scam Satark catches, tries small rewrites that a human would still read the same way (it never touches the link, number or request), and keeps the ones that lower the score most, until the verdict is "No scam signs found" or 5 edits are used. Reproduce with `python scripts/redteam.py --data data/<set>.jsonl --families ...`. The same attacker, with a smaller search, runs live behind the app's **Try to fool Satark** button.

Each time an attack style got through, the fix was a general one (for example, repairing misspelt key words), not a list of the attacker's exact rewrites. Once a style was used to build a fix, its later numbers no longer count as a held-out test; the table says which.

Before any hardening, the first attack fooled 21 of 22 caught scams on blind set 2 within 5 edits (95%). Before their repairs, round 1 fooled 17 of 22 (77%) and round 2 fooled 16 of 22 (73%).

| Scams | Attack styles | Fooled with 1 edit | Fooled within 5 edits | Median edits when fooled |
|---|---|---|---|---|
| Blind set 2 | Edits the defence was built against (synonyms, Hinglish, vowel drops, filler, fake safety lines, hidden links, dropped urgency) | 3 of 22 | 13 of 22 | 3 |
| Blind set 2 | Hinglish and hidden links only (rules cover these phrases and formats, so not truly unseen) | 0 of 22 | 0 of 22 | None |
| Blind set 2 | Round 1: partial vowel drops, letter swaps, split words (unseen until the review; repaired after) | 4 of 22 | 13 of 22 | 2 |
| Blind set 2 | Round 2: dots inside words, doubled letters (unseen until round 1; repaired after) | 4 of 22 | 15 of 22 | 3 |
| Blind set 2 | Round 3, still unseen: spaces inside words, a second synonym list | 8 of 22 | 19 of 22 | 2 |
| Real alerts (17) | Edits the defence was built against | 4 of 17 | 10 of 17 | 2.0 |
| Real alerts (17) | Round 3, still unseen | 8 of 17 | 15 of 17 | 1 |

What this shows: hardening works against the styles it was built for (from 73–95% down to 59–68%), but the newest styles tried still get through more than four times in five. A keyword-and-model checker will always trail scammers who rewrite; shipping the attacker is how Satark keeps finding its own holes. Blind set 2 was used to pick fixes during this work, so it is no longer blind.
