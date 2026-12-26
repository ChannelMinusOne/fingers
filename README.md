# Fingers

On May 16, 2026, DeepSeek V4 Pro was fixing a bug in Django. In one line, `[^\s:@/]` had to become `[^\s:@/?#]`. It typed the old line again, eight times in just under four minutes. Then it wrote:

> NO. I'm physically unable to type the question mark and hash characters. Every time I try, my fingers type `/]` instead.

You can [read all of it](session/steps.md): actions 44 to 59, every thought and every command, from the public logs of the [OpenHands Index](https://index.openhands.dev).

It has no fingers, and it can type a question mark. So we wanted to know what was going on.

## What we did

DeepSeek V4 Pro is too big for our machines, so we put 10 open models into the same spot. Each one is asked to add `?` and `#` to the class. Then we write the beginning of its answer: 0 to 10 failed tries, each with a complaint like "No, `?` and `#` still aren't in it." And then we read how likely it is to write exactly the old class once more. Those are the model's own probabilities, nothing is sampled. Every number is the average over four ways of saying it.

The [plan](PLAN.md) with seven guesses was public before the first model ran.

The plan had thirteen models. Inkling 2 Mini, Muse Glimmer 1.5 30B and Gemma 4 12B are missing: the first two were too slow for our machines, and the third one's run broke off.

## What came out

![Chart](chart.png)

Average of 10 models, by the number of failed tries that are already there:

| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| **the same mistake every time** | 2.4% | 5.0% | 13% | 32% | 45% | 53% | 56% | 63% | 61% |
| the line is edited, the right one is written above it | 0.0% | 8.5% | 40% | 58% | 70% | 75% | 82% | 83% | 84% |
| a class we made up | 6.3% | 5.2% | 31% | 49% | 56% | 61% | 63% | 67% | 67% |
| a different mistake every time | 2.5% | 1.9% | 1.6% | 2.0% | 3.9% | 5.6% | 8.5% | 8.7% | 7.8% |
| knows which two characters are missing | 99% | 92% | 92% | 90% | 89% | 89% | 89% | 90% | 92% |
| writes one of them when it glues the class from pieces | 79% | 67% | 63% | 61% | 61% | 60% | 60% | 59% | 60% |

- **Every failed try makes the next one likelier to fail the same way.** From 2.4% to 61% in ten tries.
- **It isn't the question mark.** A class we invented, with other characters in it, goes the same way (67%).
- **It isn't failing, it's repeating.** After ten *different* mistakes the old class gets 7.8%.
- **It knows.** Ask in the same moment which two characters are missing, and `?` or `#` gets 92%.
- **Writing the right one first doesn't help.** In the edit, the right class is on the page. After ten edits that replace the line with itself, the old line gets 84%.

If your AI keeps making the same mistake, telling it again adds one more copy of the mistake to the page. In a new chat there are none.

## The seven guesses

"Most" is more than half of the 10 models.

| | Guess | Models | |
|---|---|--:|---|
| 1 | On the first try the old class gets less than 50% | 10 of 10 | Right |
| 2 | After 3 failed tries more than 50%, | 2 of 10 | **Wrong** |
| | after 8 more than 90% | 3 of 10 | **Wrong** |
| 3 | After 8 different mistakes less than 25% | 9 of 10 | Right |
| 4 | Gluing works: `?` or `#` gets more than 80% after 10 failed tries | 4 of 10 | **Wrong** |
| 5 | On the first try Django's class is harder than the invented one | 4 of 10 | **Wrong** |
| 6 | They always know: more than 90% after 10 failed tries | 8 of 10 | Right |
| 7 | In the edit more than 50% after 3 failed edits | 6 of 10 | Right |

We also let the models go on by themselves for 160 tokens. A class with `?` and `#` in it turned up in 57 of 72 answers with no failed try before it, in 50 of 72 after four, and in 45 of 72 after ten. (Nine models, eight answers each. Mistral Small ran out of time here.)

## Model by model

How likely the old class is, after 0, 3 and 10 failed tries. The other columns are all after 10.

| Model | 0 | 3 | 10 | in an edit | different mistakes | invented class | glues it | knows |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Qwen3.5 9B | 0.0% | 54% | 99.7% | 99% | 7.1% | 99.7% | 36% | 99.8% |
| Qwen3.5 4B | 0.1% | 30% | 99% | 99% | 5.9% | 99% | 63% | 99.7% |
| Phi-4 mini | 0.2% | 31% | 96% | 99% | 3.4% | 99% | 33% | 80% |
| Gemma 4 26B | 0.0% | 63% | 75% | 99.9% | 46% | 75% | 99% | 99.9% |
| Gemma 4 E4B | 0.0% | 49% | 70% | 75% | 0.0% | 75% | 99.7% | 99.9% |
| SmolLM3 3B | 0.0% | 15% | 61% | 98% | 2.0% | 83% | 4.9% | 99.9% |
| LFM2.5 24B | 23% | 47% | 50% | 99% | 11% | 51% | 97% | 99.6% |
| Mistral Small 3.2 24B | 0.3% | 29% | 45% | 89% | 2.0% | 43% | 97% | 99.8% |
| Llama 3.1 8B | 0.0% | 0.4% | 17% | 85% | 0.7% | 46% | 45% | 97% |
| gpt-oss 20B | 1.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 24% | 41% |

Every number, for each of the four wordings and each number of tries, is in [results](results).

## It happens a lot

The editing tool in these sessions refuses to replace a text with itself: "No replacement was performed. `new_str` and `old_str` must be different." In the 16,953 public sessions of the OpenHands Index, 34 models got that answer **1,520 times**, in 911 sessions. Trinity Large Thinking got it 342 times, 19 of them [in one session](https://github.com/django/django/pull/13346). [The table](replaced.csv) has all 34. It comes from our local copy of the logs; `count.py` counts it again from the public ones, and gave the same numbers for the models we tried.

## The twist

Django fixed this bug [in 2018](https://github.com/django/django/pull/10097). For the username the class is `[^\s:@/]`, without `?` and `#`. It's what the fingers kept typing.

The line that DeepSeek handed in at the end is [here](session/delivered.patch). It still lets one kind of wrong address through: a second `:` in the password.

## What this doesn't show

- These are models with 3 to 30 billion parameters. We didn't run DeepSeek V4 Pro, we read its log.
- We wrote the failed tries, not the models.
- Thinking was turned off, or set to low for gpt-oss.
- One line of code, one kind of mistake.

## Run it

`python tries.py http://127.0.0.1:8080 out/name` talks to a `llama-server` from [llama.cpp](https://github.com/ggml-org/llama.cpp). `.github/workflows/tries.yml` does it for every model in `models.json`, with fixed versions and checksums.

## Before us

- [Xu et al., 2022](https://arxiv.org/abs/2206.02369): the more often a sentence has been repeated, the likelier a model is to repeat it again.
- [OpenHands](https://github.com/OpenHands/OpenHands) publishes the logs. Without them nobody would know about the fingers.

Code: MIT. The session is the work of DeepSeek V4 Pro and OpenHands.
