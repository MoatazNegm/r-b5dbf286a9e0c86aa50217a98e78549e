"""offers: the offers this worker made to the others through a hub, and the repeat of those that nobody took."""
import time

from standins import (AGAIN, ANNOUNCE_EVERY, CODE_RE, STAGES, Refused, job_link, load, locked, now, save, send_out)


def unwon(m):
    """Is this entry of `mine` an offer that may be announced?"""
    return bool(m) and m.get("state") == "offered" and not m.get("winner") and not m.get("unpushed")

# >>> region r01
def announce(d):
    """Queue the repeats that are due (all it needs is in jobs.json, so it goes on after a restart): none while an
    earlier announcement of the offer still waits for the hub; none for an item too long for the code."""
    with locked(d):
        s = load(d)
        t, added = now(), False
        waiting = {x["data"].get("job_id") for x in s["out"] if x["kind"] == "job" or x.get("again")}
        for i, m in sorted(s["mine"].items()):
            if not unwon(m) or i in waiting or m.get("stage") not in STAGES or \
                    t - int(m.get("announce_at") or m.get("at") or t) < ANNOUNCE_EVERY:
                continue
            code = "%s:%s:%s" % (AGAIN, m["stage"], m.get("item"))
            if not CODE_RE.match(code):
                continue
            if m.get("forgot"):                      # the hub knows the job no more: only a put announces it
                try:
                    link = job_link(d, i)
                except Refused:
                    continue
                kind, data = "job", {"job_id": i, "stage": m["stage"], "item": m["item"], "link": link,
                                     "size": int(m.get("size") or 0)}
            else:
                kind, data = "job_note", {"job_id": i, "type": "received", "code": code}
            s["out"].append({"kind": kind, "data": data, "at": time.time(), "sent": 0, "again": True})
            m["announce_at"] = t
            added = True
        if added:
            save(d, s)
# <<< region r01

# >>> region r02
def listing(d, t=None):
    t = t or now()
    s = load(d)
    def row(i, j):
        return dict({k: v for k, v in j.items() if k != "notes"}, id=i, age_s=t - int(j.get("at") or t),
                    last_note=(j.get("notes") or [None])[-1])
    return {"ok": True,
            "asked_here": [row(i, j) for i, j in sorted(s["mine"].items()) if j["state"] not in ("closed", "cancelled")],
            "won_here": [row(i, j) for i, j in sorted(s["won"].items()) if j["state"] not in ("done", "given_back")],
            "waiting_for_the_hub": len(s["out"])}
# <<< region r02

async def tick(svc):
    """One round of the service (it runs every few seconds)."""
    d = svc.dir
    # >>> region r03
    announce(d)
    # <<< region r03
    await send_out(svc)
