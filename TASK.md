# Task: an offer that can not be repeated must say so

Read `contracts/around.md`, then `offers.py`.

**Reported fault (reproduce it first).** An offer that nobody took is announced again every 600 seconds. When its code
`re:<stage>:<item>` is longer than 64 characters (for the stage `full-inspection`: an item over 45 characters), `announce`
skips it silently: nothing in the log, nothing in `listing`. Such an offer can wait for ever and nobody knows why.

## Step 1: reproduce
Write `test_repro.py` (plain `test_*` functions with `assert`, like `test_offers.py`): an offer of stage `full-inspection`
with an item of 46 characters, 600 seconds later one `tick`: one log line and the mark in `listing` are expected. Run
`python3 run_tests.py` twice: it must fail on the code as delivered, all else passes. If it does not fail, change no code,
deliver the test only and report **NOT-REPRODUCED**.

## Step 2: fix
1. **Mark.** When a repeat of an offer is due (the same conditions as today) and its code does not fit, `announce` writes
   `"no_repeat": "code_too_long"` into the offer's entry and saves the book. No message goes into `out` and `announce_at`
   does not change. An entry that has the mark already is not written again.
2. **Return value.** `announce(d)` returns the list of the ids it marked in this call, in the order of the ids; `[]` when
   none (never None).
3. **Log.** `tick` writes one line for each id that `announce` returned, exactly:
   `market: the offer <id> (<stage> <item>) is not announced again: its code has <n> characters, 64 at most`
   (`<n>` = the length of `re:<stage>:<item>`). So there is one line for an offer, ever: not in the next rounds, not after a
   restart, not when it was taken and came back.
4. **Listing.** A row of `asked_here` shows `no_repeat` only while the offer is open (`unwon`); for a marked offer that is
   taken or done the key is not in the row. It stays in the book. `won_here` and all other keys are as today.

Several offers, long and short ones, can be due in one call: the short ones are announced as today.

## Rules
- Change only lines between the `# >>> region` and `# <<< region` markers (r01, r02, r03) of `offers.py`; keep the markers.
  The docstring of `announce` must say what happens with a code that is too long. No new import, no new global.
- The only new file is `test_repro.py`.

## Success
`python3 run_tests.py` ends with `RESULT: PASS`, run twice. Your tests cover: 45 and 46 characters, a second round, a
restart (a new `Service` for the same folder), taken and come back, a long and a short offer together, the listing in each
of these. Hidden checks do the same over many values and compare every line outside the regions.

## Report
In the pull request text: REPRODUCED or NOT-REPRODUCED, both outputs before and after, the number of tests.
