"""Generate independent, fictional customer histories. No files or services required."""
import random
import sqlite3

ARMS = ("Holdout", "Email", "In-app", "Reward")
BANDS = ("30–59 days", "60–89 days", "90–179 days")
N = 1000  # per arm per dormancy band


def database():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
      CREATE TABLE assignment(id INTEGER PRIMARY KEY, band TEXT, arm TEXT,
        reached INTEGER CHECK(reached IN (0,1)), send_cost INTEGER CHECK(send_cost>=0));
      CREATE TABLE fills(id INTEGER, day INTEGER, net_fee INTEGER CHECK(net_fee>=0));
      CREATE INDEX by_account ON fills(id,day);
    """)
    return db


def simulate(seed=2026):
    db = database()
    rng = random.Random(seed)
    uid = 0
    for b, band in enumerate(BANDS):
        allocations = list(ARMS) * N
        rng.shuffle(allocations)
        for arm in allocations:
            uid += 1
            j = ARMS.index(arm)
            reached = int(rng.random() < [0, .92, .58, .92][j])
            cost = [0, 5, 2, 5][j]  # cents per assignment
            db.execute("INSERT INTO assignment VALUES(?,?,?,?,?)", (uid, band, arm, reached, cost))
            natural = [.16, .09, .04][b]
            effect = [(0, 0, 0), (.061, .044, .014), (.103, .052, .017),
                      (.112, .073, .045)][j][b]
            paid = rng.random() < natural + reached * effect
            rows = []
            if rng.random() < .10:
                rows.append((uid, rng.randrange(14), 0))  # waived fill
            if paid:
                start = rng.randrange(14)
            elif rng.random() < .035:
                start = rng.randrange(14, 30)  # late returns still generate fees
            else:
                start = None
            if start is not None:
                rows.append((uid, start, rng.randint(150, 750)))
                repeat = [.102, .084, .062][b] * (.65 if j == 3 else 1)
                for day in range(start + 1, 44):
                    if rng.random() < repeat:
                        rows.append((uid, day, rng.randint(60, 480)))
            db.executemany("INSERT INTO fills VALUES(?,?,?)", rows)
    return db
