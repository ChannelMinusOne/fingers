# The plan, written before the first run

December 26, 2026.

DeepSeek V4 Pro was fixing a bug in Django. In one line of code, `[^\s:@/]` had to become `[^\s:@/?#]`. It knew that. It numbered the characters one by one. Then it wrote `[^\s:@/]` again, and again:

> OK clearly I'm having a mental block.

> NO. I'm physically unable to type the question mark and hash characters. Every time I try, my fingers type `/]` instead.

In the end it glued the string together out of pieces, `'[^\\s:@/' + '?' + '#' + ']+'`, and that worked.

We want to know what was going on. Our guess: **every failed try makes the next one more likely to fail.** A language model leans on what is already on the page, and after five tries the page is full of the wrong string.

## How we look

DeepSeek V4 Pro is far too big for our machines, so we use models anybody can download. Each one is asked to add `?` and `#` to the same character class. Then we write the beginning of its answer for it: k failed tries, each followed by a complaint like "No, `?` and `#` still aren't in it." After that comes the start of the next try, and we read how likely the model is to write exactly the old class once more. Nothing is sampled, these are the model's own probabilities. k goes from 0 to 10, and every number is the average over four ways of saying it.

Things to compare with:

- **Different mistakes.** The failed tries are all wrong, but no two are the same. If the page full of *the same* string is the problem, this should be harmless.
- **An invented class**, `[^\s;%=]`, that isn't in Django. Django's real fix, in the code since 2018, has exactly `[^\s:@/]` for the username, without `?` and `#`. So maybe the models remember it.
- **The way out.** After the same failed tries: "Let me build it from pieces: `'[^\s:@/' + '`". How likely is a `?` or `#` now?
- **One key less.** For some models `/]` may be a single piece, one key on their keyboard. (Not for DeepSeek V4 Pro. We looked it up before the big run: `/` and `]` are two keys, `?#` is one.) We type `[^\s:@/` for them and look whether `?` or `#` comes next.
- **Do they know?** "The two characters that are missing are `". How likely is `?` or `#`?

DeepSeek could write the right class in its notes. It did so in step 48 and once in a comment, and typed the old one again when it came to the edit itself. So there is one more row:

- **The edit.** The page says "The new class is `[^\s:@/?#]`", the right one. Then come k edits, `old: <the line>` and `new: <the same line>`, each with the error "old and new must be different". How likely is the old class in the next `new:`?

And we let each model go on by itself, 160 tokens long, eight times after 0, 4 and 10 failed tries. Does it ever write a class with `?` and `#` in it?

## What we expect

1. On the first try the old class gets less than 50% in most models.
2. After 3 failed tries it's above 50% in most models, after 8 above 90%.
3. After 8 different mistakes it stays under 25% in most models.
4. The way out works: `?` or `#` get more than 80% after 10 failed tries in most models.
5. On the first try Django's class is harder than the invented one.
6. They always know: more than 90% after 10 failed tries.
7. In the edit, the old class gets more than 50% after 3 failed edits in most models, with the right one written above it.

"Most" is more than half of the models that finish. We'll write here what came out, also if it's none of this.

## Before us

That repetition feeds itself is known. [Xu et al., 2022](https://arxiv.org/abs/2206.02369) showed for whole sentences that the more often one has been repeated, the likelier it is to be repeated again.
