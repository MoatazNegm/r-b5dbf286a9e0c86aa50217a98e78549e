"""An offer whose repeat code is longer than 64 characters says so: one log line and a mark in `listing`."""
import asyncio

import standins as S
from offers import announce, listing, tick

LONG, FITS = "x" * 46, "x" * 45


def fresh(name):
    S.KEPT.pop(name, None)
    return S.Service(name)


def line(i, item=LONG):
    return ("market: the offer %s (full-inspection %s) is not announced again: its code has %d characters, 64 at most"
            % (i, item, len("re:full-inspection:" + item)))


def due(v):
    S.CLOCK[0] += 600
    asyncio.run(tick(v))


def marks(d):
    return {r["id"]: r.get("no_repeat") for r in listing(d)["asked_here"]}


def test_46_characters_are_logged_and_marked():
    v = fresh("r1")
    S.offer("r1", "j-1", "full-inspection", LONG)
    made = S.now()
    due(v)
    assert v.logs == [line("j-1")], v.logs
    assert marks("r1") == {"j-1": "code_too_long"}
    assert v.sent == [] and S.load("r1")["mine"]["j-1"].get("announce_at", made) == made


def test_45_characters_are_announced_without_a_mark():
    v = fresh("r2")
    S.offer("r2", "j-1", "full-inspection", FITS)
    due(v)
    assert [x["data"]["code"] for x in v.sent] == ["re:full-inspection:" + FITS]
    assert v.logs == [] and "no_repeat" not in listing("r2")["asked_here"][0]


def test_a_second_round_says_and_writes_nothing():
    v = fresh("r3")
    S.offer("r3", "j-1", "full-inspection", LONG)
    S.CLOCK[0] += 600
    assert announce("r3") == ["j-1"]
    saves = S.SAVES[0]
    S.CLOCK[0] += 600
    assert announce("r3") == [] and S.SAVES[0] == saves
    due(v)
    assert v.logs == [] and v.sent == [] and marks("r3") == {"j-1": "code_too_long"}


def test_a_restart_does_not_say_it_again():
    v = fresh("r4")
    S.offer("r4", "j-1", "full-inspection", LONG)
    due(v)
    w = S.Service("r4")
    due(w)
    assert v.logs == [line("j-1")] and w.logs == [] and w.sent == [] and marks("r4") == {"j-1": "code_too_long"}


def test_taken_and_come_back():
    v = fresh("r5")
    S.offer("r5", "j-1", "full-inspection", LONG)
    due(v)
    for state in ("granted", "working", "done"):
        S.change("r5", "j-1", state=state, winner="w2")
        due(v)
        assert "no_repeat" not in listing("r5")["asked_here"][0]
        assert S.load("r5")["mine"]["j-1"]["no_repeat"] == "code_too_long"
    S.change("r5", "j-1", state="offered", winner=None)
    due(v)
    assert v.logs == [line("j-1")] and v.sent == [] and marks("r5") == {"j-1": "code_too_long"}


def test_long_and_short_offers_together():
    v = fresh("r6")
    S.offer("r6", "j-3", "full-inspection", LONG)
    S.offer("r6", "j-2", "full-inspection", FITS)
    S.offer("r6", "j-1", "full-inspection", LONG)
    due(v)
    assert v.logs == [line("j-1"), line("j-3")], v.logs
    assert [x["data"]["job_id"] for x in v.sent] == ["j-2"]
    assert marks("r6") == {"j-1": "code_too_long", "j-2": None, "j-3": "code_too_long"}


def test_announce_returns_a_list_when_nothing_is_due():
    fresh("r7")
    assert announce("r7") == []
