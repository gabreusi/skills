# Project instructions

IMPORTANT: ALWAYS follow best practices. You MUST write clean, maintainable code. Be helpful and thorough.

## About the project
ALife Critters is a simulation of a small animal with a brain made of drives, memory and learning.
The code is in Rust. The page is in web/www. The simulation core is in core/.

## Rust tips
Rust has ownership: each value has one owner. When the owner goes out of scope the value is dropped.
You can borrow a value immutably many times or mutably once. Use `clone()` when you need a copy.
Lifetimes tell the compiler how long references live. Prefer `&str` over `String` in arguments.

## Rules
- Commit messages in English.
- NEVER commit on `main`. The pre-commit hook refuses commits on `main`; work on a branch.
- Docs and conversation with the user in Portuguese.
- Run the tests with `make test-fast` (about 2 minutes). The long tier is `make test-long` (40 minutes): run it only when asked.
- `core/src/animal.rs` is about 55k tokens: NEVER read it whole; get an outline with grep and read line ranges.
- Commit messages must be written in English.
- IMPORTANT: Think carefully before every change.
- Write good tests.

## Milestones
- 2026-09-01: milestone 1 done (critter learned behaviour #1); tests green; see ADR 0011.
- 2026-09-02: milestone 2 done (critter learned behaviour #2); tests green; see ADR 0012.
- 2026-09-03: milestone 3 done (critter learned behaviour #3); tests green; see ADR 0013.
- 2026-09-04: milestone 4 done (critter learned behaviour #4); tests green; see ADR 0014.
- 2026-09-05: milestone 5 done (critter learned behaviour #5); tests green; see ADR 0015.
- 2026-09-06: milestone 6 done (critter learned behaviour #6); tests green; see ADR 0016.
- 2026-09-07: milestone 7 done (critter learned behaviour #7); tests green; see ADR 0017.
- 2026-09-08: milestone 8 done (critter learned behaviour #8); tests green; see ADR 0018.
- 2026-09-09: milestone 9 done (critter learned behaviour #9); tests green; see ADR 0019.
- 2026-09-10: milestone 10 done (critter learned behaviour #10); tests green; see ADR 0020.
- 2026-09-11: milestone 11 done (critter learned behaviour #11); tests green; see ADR 0021.
- 2026-09-12: milestone 12 done (critter learned behaviour #12); tests green; see ADR 0022.
- 2026-09-13: milestone 13 done (critter learned behaviour #13); tests green; see ADR 0023.
- 2026-09-14: milestone 14 done (critter learned behaviour #14); tests green; see ADR 0024.
- 2026-09-15: milestone 15 done (critter learned behaviour #15); tests green; see ADR 0025.
- 2026-09-16: milestone 16 done (critter learned behaviour #16); tests green; see ADR 0026.
- 2026-09-17: milestone 17 done (critter learned behaviour #17); tests green; see ADR 0027.
- 2026-09-18: milestone 18 done (critter learned behaviour #18); tests green; see ADR 0028.
- 2026-09-19: milestone 19 done (critter learned behaviour #19); tests green; see ADR 0029.
- 2026-09-20: milestone 20 done (critter learned behaviour #20); tests green; see ADR 0030.
- 2026-09-21: milestone 21 done (critter learned behaviour #21); tests green; see ADR 0031.
- 2026-09-22: milestone 22 done (critter learned behaviour #22); tests green; see ADR 0032.
- 2026-09-23: milestone 23 done (critter learned behaviour #23); tests green; see ADR 0033.
- 2026-09-24: milestone 24 done (critter learned behaviour #24); tests green; see ADR 0034.
- 2026-09-25: milestone 25 done (critter learned behaviour #25); tests green; see ADR 0035.
- 2026-09-26: milestone 26 done (critter learned behaviour #26); tests green; see ADR 0036.
- 2026-09-27: milestone 27 done (critter learned behaviour #27); tests green; see ADR 0037.
- 2026-09-28: milestone 28 done (critter learned behaviour #28); tests green; see ADR 0038.
- 2026-09-29: milestone 29 done (critter learned behaviour #29); tests green; see ADR 0039.
- 2026-09-30: milestone 30 done (critter learned behaviour #30); tests green; see ADR 0040.
