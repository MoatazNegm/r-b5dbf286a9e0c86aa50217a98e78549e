"""What must stay as it is: these cases pass before and after the change (read only)."""
import asyncio

import standins as S
from offers import announce, listing, tick


def fresh(name):
    S.KEPT.pop(name, None)
    return S.Service(name)


def test_a_repeat_every_ten_minutes():
    v = fresh("a")
    S.offer("a", "j-1", "sorting", "t1")
    S.CLOCK[0] += 599
    asyncio.run(tick(v))
    assert v.sent == []
    S.CLOCK[0] += 1
    asyncio.run(tick(v))
    asyncio.run(tick(v))
    assert [x["data"] for x in v.sent] == [{"job_id": "j-1", "type": "received", "code": "re:sorting:t1"}] and v.logs == []


def test_64_characters_fit():
    v = fresh("b")
    S.offer("b", "j-1", "full-inspection", "x" * 45)
    S.CLOCK[0] += 600
    asyncio.run(tick(v))
    assert len(v.sent) == 1 and len(v.sent[0]["data"]["code"]) == 64 and v.logs == []


def test_a_job_the_hub_forgot_is_put_again():
    v = fresh("c")
    S.offer("c", "j-1", "check", "t1", forgot=True)
    S.CLOCK[0] += 600
    asyncio.run(tick(v))
    assert [x["kind"] for x in v.sent] == ["job"]


def test_what_is_not_open_is_not_repeated():
    v = fresh("d")
    S.offer("d", "j-1", "check", "t1", winner="w2", state="granted")
    S.offer("d", "j-2", "check", "t2", unpushed=True)
    S.offer("d", "j-3", "check", "t3", state="cancelled")
    S.CLOCK[0] += 600
    announce("d")
    assert S.load("d")["out"] == []


def test_listing():
    fresh("e")
    S.offer("e", "j-1", "check", "t1")
    S.offer("e", "j-2", "check", "t2", state="closed")
    got = listing("e", S.now() + 5)
    assert got == {"ok": True, "won_here": [], "waiting_for_the_hub": 0, "asked_here": [
        {"id": "j-1", "stage": "check", "item": "t1", "state": "offered", "winner": None, "at": S.now(), "age_s": 5,
         "last_note": None}]}, got
