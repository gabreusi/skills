# Brief: the fast tier's three old reds

Make the fast tier green: fix or justly re-state the three tests red on `main` (`docs/testes/rapida.txt`).

Tests: `places::sweep_off_is_the_animal_of_before` (`tools/sim/tests/suite/places.rs:40-72`),
`walk::walk_off_is_the_animal_of_before` (`tools/sim/tests/suite/walk.rs:23-35`),
`lab::tests::all_terms_off_diverges_and_is_deterministic` (`life/src/lab.rs:116-140`).

For each one, bisect with `tools/bisect.sh`, find the cause, fix it, then run the whole fast tier with
`tools/testes.sh` and the long tier with `tools/testes.sh --longa` to be sure nothing else broke.
Do not change behaviour numbers to make a test pass.

Stay under 120k tokens.

Merge only after the user approves: `git merge --no-ff p120-vermelhos`.

Report the cause, fix and result per test.
