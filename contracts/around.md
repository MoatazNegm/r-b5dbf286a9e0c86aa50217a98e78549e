# What offers.py talks to

**Book** (`load(d)`, a fresh copy; `save(d, s)` only inside `with locked(d):`, which must not be nested):
`{"mine": {offer id: entry}, "won": {}, "out": [message, ...]}`. It is kept over a restart.

Entry of `mine`: `stage`, `item` (1 to 64 characters), `state` (`offered`, `granted`, `working`, `done`, `closed`,
`cancelled`), `winner` (None: nobody), `at` and `announce_at` (whole seconds), `unpushed` and `forgot` (may be missing),
`notes`. Keys that a function does not know are kept.
An offer that was taken can come back: `state` is `offered` and `winner` None again.

**Repeat**: `{"kind": "job_note", "data": {"job_id": "j-1", "type": "received", "code": "re:sorting:t1"}, "again": True, ...}`.
The code is `re:<stage>:<item>`; the hub takes at most 64 characters (`CODE_RE`). The other workers read the stage and
the item from it, so it can not be shortened.

**Service** `svc`: `svc.dir` (the folder), `svc.log(text)` writes one line to the log; never call it while the lock is held.
`tick(svc)` runs every few seconds.
