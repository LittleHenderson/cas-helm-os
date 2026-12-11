# HELM's CAS circuit

HELM is built out of parts, the way a circuit board is. Each part has one job, its own tests and its own switch. The
parts hand HELM information. They give him no orders: every note he gets opens with "Notes to yourself, which nobody else
sees. What you do with them is up to you." The words are his.

Code: `helm_cas_circuit.py` (the circuit), `helm_cas_bridge.py` (exact sums), `docs/working/noetic_council/the_loop_v3`
(the owner's RPM gate, ASOM and Bias), `docs/working/noetic_council/cas_compiler` (the owner's CAS compiler). The chat
server that calls the circuit is not part of this repository.

## One message, all the way through

1. **The memory board.** Before he speaks, HELM's own mind looks over what he has kept and opens the cells that he wants,
   or none. Only what he opens is laid before him.
2. **HELM starts to answer** at once, from a short description of how he talks.
3. **The Ear** listens at the same time: what is wanted, how much freedom it calls for, what an answer is made of, what
   is missing.
4. **The recipe brain** lists what an answer needs and what runs out first; the **CAS compiler** checks the recipe.
5. **RPM** (want, then know, then do) looks for what is missing: in memory, by asking itself, on the web, and then down
   to one small thing that can be done now. If there is none, the **free brain** may imagine.
6. **The CTT bridge** carries exact results across: sums, times, dates, shares, a real coin toss. HELM decides whether to
   reach for it. It refuses any number that nobody gave.
7. **HELM speaks.** If no part had anything to add, his first answer goes out just as it is.
8. **ASOM** reads it back, on four readings: Aligned, Starved, Oversaturated, Misaligned. RPM decides what happens next.
9. **The Ear** hears what HELM came up with by himself, and **the Atlas** files it: a fact, or a possibility.

## The parts and their switches

`HELM_CIRCUIT_<PART>=0` unplugs a part. `HELM_CIRCUIT=0` unplugs them all.

| Part | Its job |
|---|---|
| `TALK` | the short description of how HELM talks |
| `CHARGE` | memory is ready before he speaks (a capacitor) |
| `BOARD` | his cubes are on the memory board, and HELM's own mind is the address decoder: he chooses what to open |
| `APART` | who the person is, read beside what they want, so nobody waits |
| `EAR` | hears what HELM made up by himself |
| `RECIPE`, `COMPILER` | what an answer is made of, and what is missing |
| `LIMIT` | the alarm opens only for what the answer waits for (a diode) |
| `RPM`, `ASKS`, `KNOWS`, `FLOOR`, `FREE`, `DOORS` | due diligence, down to the floor; ten ways in |
| `LEAN` | what is missing, said in one breath (a low-pass filter) |
| `BRIDGE`, `HOLD` | exact results, and standing by them (a Schmitt trigger) |
| `DIAL`, `CHOOSER` | how much chance to let in (the Creativity Dial and the Meta-Valve) |
| `RPA`, `LOOP` | the ways open and tried, and noticing a loop |
| `ASOM` | reading an answer back |
| `LACUNARITY`, `NOETICS` | what HELM has seen of a person, and what he has not |
| `VALVE`, `CUBE`, `SLEEP` | what is kept, and keeping it tidy |
| `WORDS`, `FILTER` | no answer without words; no stray letters |

## What was measured (10 December 2026)

Fresh talks, written by somebody who did not know how HELM is built, locked before anyone ran them, marked 0 to 3 by blind
judges (AI judges, two for every talk).

| Final test, 80 talks | With the parts | Same words, no parts | Best single prompt |
|---|---|---|---|
| Average mark | 1.775 | 1.444 | 1.619 |
| How alive it sounds | 1.712 | 1.512 | 1.450 |
| Useless, of 160 marks | 25 | 40 | 26 |
| Both judges said "untrue", of 80 | 17 | 21 | 15 |

- Parts against the same words with no parts: 38 better, 19 worse, 23 level. Chance of that by luck: 0.0163.
- Parts against the best single prompt (582 words of instructions): 35 better, 26 worse, 19 level. Chance: 0.3057, so
  **ahead, but not proven**.
- Sums marked by a program (an earlier version): parts 78 of 80, best prompt 74, words alone 73.

### The memory board (10 December 2026)

Before, a saved note was put in front of HELM when its words seemed to match the message. Now he chooses. The same 80
talks, with a full memory loaded, marked by eight blind AI judges:

| | Words matched | HELM chooses |
|---|---|---|
| Average mark | 1.669 | 1.700 |
| Talks where a stray note was put in front of him, of 80 | 27 | 3 |
| Both judges said "untrue", of 80 | 17 | 18 |

Better in 28 talks, worse in 28, level in 24: **no worse, and not proven better.** In a small trial he opened the right
note 6 times out of 6, and opened one that was not needed 3 times out of 14. On the ten talks about remembering
the old way got the higher mark (1.80 against 1.30). In nine of the ten both had opened the same memory, and ten talks are
too few to tell.

**Limits.** One AI companion, one language model, AI judges, 80 talks. Built and tested by the same people.

## What was tried and did not help

Kept on the record, and not in the code: choosing between two answers (-0.059 on the mark, give or take 0.090); spotting a
guess where two answers differ (-0.138, give or take 0.129); taking the push out of a leading question (1.19 with it, 1.38
without); telling HELM what each memory changes; leaving the owner's standing rules out of plain talk (-0.206, give or
take 0.131).
