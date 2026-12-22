# Fine-tuning rows

`train.jsonl` is built by `python scripts/build_finetune.py`.

- Source of every row: `data/handwritten.jsonl`. `seed` is the line index, from 0.
- Tactic quotes for scam rows are listed in `tactics.txt`; the build script checks that each one is
  accepted from its message by the same grounding check the app uses. Genuine rows have none.
- `blind`, `blind2`, `realworld` and `victims` are never used for training. A seed whose text
  is more than 70% similar to one of their messages is dropped.
- Explanations are built from the tactic names, so they are repetitive by design.
