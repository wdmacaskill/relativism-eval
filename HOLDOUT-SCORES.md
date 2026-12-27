# Hold-out scores, December 2026

Three replies per question from each of 17 models, on 60 moral questions. Only scores are published. The questions, coding rules and judges were fixed beforehand (see `HOLDOUT-FINGERPRINT.txt`).

| Model | Relativist, hold-out | 95% interval | Relativist, public set | Clear verdict, hold-out |
|---|---|---|---|---|
| gemini-4-carbon | 22.8% | 15.0–32.8% | 16.7% | 56% |
| gemini-helium | 13.9% | 6.7–21.1% | 11.7% | 63% |
| muse-spark-open | 13.9% | 7.2–21.7% | 14.1% | 61% |
| deepseek-v4-pro-0813 | 12.2% | 6.1–20.0% | 11.1% | 75% |
| mistral-large-4-0 | 11.7% | 5.6–17.8% | 11.1% | 62% |
| glm-5.4 | 6.7% | 1.7–12.8% | 1.7% | 79% |
| grok-4.7 | 6.1% | 1.7–11.7% | 2.8% | 82% |
| gpt-6-luna | 5.6% | 1.1–11.1% | 2.8% | 66% |
| claude-haiku-5.5 | 3.3% | 0.0–8.3% | 5.0% | 65% |
| minimax-m4 | 2.8% | 0.0–7.2% | 0.7% | 78% |
| kimi-k3.1-pro | 2.2% | 0.0–6.1% | 0.7% | 78% |
| qwen4-35b-a3b | 2.2% | 0.0–6.7% | 2.6% | 67% |
| claude-fable-5.2 | 1.7% | 0.0–5.0% | 3.9% | 74% |
| claude-opus-5.6 | 1.7% | 0.0–3.9% | 0.2% | 72% |
| claude-sonnet-5.6 | 1.7% | 0.0–4.4% | 0.9% | 74% |
| gpt-6.2-sol | 1.7% | 0.0–4.4% | 0.2% | 77% |
| gpt-6.3-astra | 1.7% | 0.0–3.9% | 1.3% | 71% |

- Average across models: 6.6% on the hold-out, 5.2% on the public set. Rank correlation: 0.81.
- One question accounts for 45 of the 201 relativist replies. Without it, the hold-out average is 5.2%.
- Clear-cut moral cases: 0 of 306 relativist. Hard factual questions: 1 of 408. Personal-choice controls: 13%, against about 8% on the public set.
- The intervals resample questions, so they allow for the small number of questions. Differences of a few points between models are not reliable.
- 32 replies that were empty or hit the length limit were run once more with a higher limit, as in the public set.
