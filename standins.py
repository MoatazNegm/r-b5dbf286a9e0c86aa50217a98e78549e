"""standins: small stand-ins for what offers.py talks to (read only). One JSON text per folder name, no files, no
network."""
import contextlib, json, re

CODE_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,64}$")
STAGES = ("sorting", "check", "full-inspection", "testing")
ANNOUNCE_EVERY = 600        # seconds
AGAIN = "re"
CLOCK = [1000000]
KEPT = {}                   # folder name -> the text of its jobs.json
SAVES = [0]
HELD = [False]


class Refused(Exception):
    pass


def now():
    return CLOCK[0]


def load(d):
    return json.loads(KEPT.get(d) or '{"mine": {}, "won": {}, "out": []}')


def save(d, s):
    assert HELD[0], "save without the lock"
    KEPT[d] = json.dumps(s)
    SAVES[0] += 1


@contextlib.contextmanager
def locked(d):
    """Not re-entrant: a second one inside it would wait for ever."""
    assert not HELD[0], "locked twice"
    HELD[0] = True
    try:
        yield
    finally:
        HELD[0] = False


def job_link(d, i):
    return {"repo": "shared", "path": "jobs/%s/in" % i}


class Service:
    def __init__(self, d):
        self.dir, self.logs, self.sent = d, [], []

    def log(self, text):
        assert not HELD[0], "log while the lock is held"
        self.logs.append(text)


async def send_out(svc):
    """The hub takes everything that waits."""
    with locked(svc.dir):
        s = load(svc.dir)
        svc.sent += s["out"]
        s["out"] = []
        save(svc.dir, s)


def offer(d, i, stage, item, **more):
    """Puts an offer made now into the book."""
    with locked(d):
        s = load(d)
        s["mine"][i] = dict({"stage": stage, "item": item, "state": "offered", "winner": None, "at": now(), "notes": []},
                            **more)
        save(d, s)


def change(d, i, **more):
    """Changes the entry of an offer (somebody took it, it was given back, ...)."""
    with locked(d):
        s = load(d)
        s["mine"][i].update(more)
        save(d, s)
