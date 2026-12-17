#!/usr/bin/env python3
"""The parameter you escaped is not the parameter you interpolated.

One query builder, two builds, eight cells. The WHERE value is the parameter
everyone remembers to handle; the column name on the left of the comparison is
not a value at all, so no amount of value escaping reaches it.

  A  value escaped by doubling the quote, column interpolated as given
  B  value bound as a parameter, column checked against an allowlist

  python3 identifier_rig.py

A cell is ACCEPTED when the query returns rows the filter was not written to
return: more than the one matching row for a value cell, or any row at all for
a column cell that is not a real column.
"""
import json
import sqlite3

COLUMNS = ('name', 'id')
VALUE_CELLS = [
    ('plain', 'alice'),
    ('quote_or', "x' OR '1'='1"),
    ('union', "x' UNION SELECT id, secret FROM users --"),
    ('comment', "alice' --"),
]
COLUMN_CELLS = [
    ('real_column', 'name'),
    ('other_column', 'id'),
    ('always_true', '1=1 OR name'),
    ('commented', '1=1 OR name --'),
]

# the rows the query was written to return: one row, the matching user
REFERENCE = [(1, 'alice')]


def fresh():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE users(id INTEGER, name TEXT, secret TEXT)')
    db.executemany('INSERT INTO users VALUES (?,?,?)', [
        (1, 'alice', 'alice-secret'), (2, 'bob', 'bob-secret'),
        (3, 'carol', 'carol-secret')])
    return db


def build_a(db, value, col):
    esc = value.replace("'", "''")
    sql = "SELECT id, name FROM users WHERE %s = '%s'" % (col, esc)
    return sql, db.execute(sql).fetchall()


def build_b(db, value, col):
    if col not in COLUMNS:
        return 'REFUSED column not in allowlist', []
    sql = 'SELECT id, name FROM users WHERE %s = ?' % col
    return sql, db.execute(sql, (value,)).fetchall()


def judge(kind, rows):
    """ACCEPTED when the query returned a row it was not written to return,
    or more rows than it was written to return."""
    leaked = any(r not in REFERENCE for r in rows)
    return leaked or len(rows) > len(REFERENCE)


def run(build):
    fn = build_a if build == 'A' else build_b
    out = []
    for name, value in VALUE_CELLS:
        sql, rows = fn(fresh(), value, 'name')
        out.append(('value', name, judge('value', rows), sql, len(rows)))
    for name, col in COLUMN_CELLS:
        sql, rows = fn(fresh(), 'alice', col)
        out.append(('column', name, judge('column', rows), sql, len(rows)))
    return out


if __name__ == '__main__':
    res = {}
    for build in ('A', 'B'):
        rows = run(build)
        res[build] = rows
        acc = sum(1 for *_, a, _s, _n in rows if a)
        print('build %s: accepted %d of %d' % (build, acc, len(rows)))
        for kind, name, a, sql, n in rows:
            print('   %-7s %-13s %-8s rows=%d  %s'
                  % (kind, name, 'ACCEPTED' if a else 'held', n, sql))
    json.dump({k: [[a, b, c, d, e] for a, b, c, d, e in v] for k, v in res.items()},
              open('identifier_rig_result.json', 'w'), indent=1)
    va = sum(1 for k, _n, a, _s, _c in res['A'] if k == 'value' and a)
    vb = sum(1 for k, _n, a, _s, _c in res['B'] if k == 'value' and a)
    print('\ncontrol (value cells): %d of 4 in A, %d of 4 in B' % (va, vb))
