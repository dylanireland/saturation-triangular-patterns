#!/usr/bin/env python3
"""Second check of the paper "The saturation function of triangular 3 x 3 patterns".

Python 3.8 or later, no other packages. Run it with: python3 second_check.py
The last line is CONFIRMED, or the program stops with an error. It shares no code with verify.py.

Part 1. All matrices. A 0-1 matrix with N cells is a number s below 2^N, and a set of such matrices is one
        very long integer with 2^N bits. In this way the program goes through all 2^25 matrices with 5 rows
        and 5 columns, for every triangular 3 x 3 pattern, upper and lower. It finds the matrices that avoid
        the pattern, those that are saturated, and compares the numbers with the table in examples.json.
Part 2. The matrix that consists of two full rows and two full columns, for larger sizes.
Part 3. Larger saturated matrices, found at random and by a search for few ones. For each of them the
        bound and the steps of the proof are tested.
"""
import json
import os
import random
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
START = time.time()


def need(ok, text):
    if not ok:
        raise SystemExit("ERROR: " + text)


def triples(k):
    return [(a, b, c) for a in range(k) for b in range(a + 1, k) for c in range(b + 1, k)]


def fours(k):
    return [(a, b, c, d) for a, b, c in triples(k) for d in range(c + 1, k)]


# ---------------------------------------------------------------------------------------------------
# Part 1: all matrices at once. Rows are counted from the top here. Cell (i, j) is the bit i*n + j.

def positions_without(bit, size):
    """The integer whose bit s is 1 exactly for the s below 2^size in which this bit is 0."""
    x = (1 << (1 << bit)) - 1
    for i in range(bit + 1, size):
        x |= x << (1 << i)
    return x


def all_saturated(pattern, m, n):
    """(largest number of ones of a matrix that avoids the pattern, list of all saturated matrices)"""
    size, k = m * n, len(pattern)
    choose = triples if k == 3 else fours
    has = 0                                      # bit s of this number: the matrix s contains the pattern
    for rows in choose(m):
        for cols in choose(n):
            s = 0
            for i in range(k):
                for j in range(k):
                    if pattern[i][j]:
                        s |= 1 << (rows[i] * n + cols[j])
            has |= 1 << s
    for b in range(size):                        # a matrix with more ones contains it, too
        has |= (has & positions_without(b, size)) << (1 << b)
    good = ((1 << (1 << size)) - 1) ^ has
    for b in range(size):                        # changing the zero in cell b to a one must give the pattern
        good &= (has >> (1 << b)) | (positions_without(b, size) << (1 << b))
    data = good.to_bytes((1 << size) // 8 + 1, "little")
    found = []
    for hit in re.finditer(rb"[^\x00]", data):
        byte = data[hit.start()]
        found += [8 * hit.start() + i for i in range(8) if byte >> i & 1]
    return found


def part_1(table):
    for m, n in ((3, 3), (3, 4), (4, 3), (3, 5), (5, 3), (4, 4), (4, 5), (5, 4), (5, 5)):
        line = []
        for t12, t13, t23 in [(a, c, b) for c in (0, 1) for a in (0, 1) for b in (0, 1)]:
            upper = ((1, t12, t13), (0, 1, t23), (0, 0, 1))
            lower = tuple(zip(*upper))
            for name, pattern, p, q in (("upper", upper, m, n), ("lower", lower, n, m)):
                if name == "lower" and t12 == t13 == t23 == 0:
                    continue
                weights = {}
                for s in all_saturated(pattern, p, q):
                    w = bin(s).count("1")
                    weights[w] = weights.get(w, 0) + 1
                need(min(weights) == 2 * m + 2 * n - 4, "least number of ones")
                if t13 == 0:
                    need(len(weights) == 1, "all saturated matrices should have the same number of ones")
                key = "%d%d%d %dx%d" % (t12, t13, t23, m, n)
                need(table[key] == {str(w): weights[w] for w in weights}, "table " + key)
                if name == "upper":
                    line.append(sum(weights.values()))
        print("%d x %d: all %d matrices, least number of ones %d, numbers of saturated matrices %s  (%.0f s)"
              % (m, n, 2 ** (m * n), 2 * m + 2 * n - 4, line, time.time() - START), flush=True)


def part_1_larger():
    """Patterns with four rows: Corollary 1.4, and the example with 20 ones."""
    first = ((1, 1, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
    last = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 1), (0, 0, 0, 1))
    corner = ((1, 0, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
    for pattern in (first, last):
        for m, n in ((4, 4), (4, 5), (5, 4), (5, 5)):
            need({bin(s).count("1") for s in all_saturated(pattern, m, n)} == {3 * (m + n - 3)}, "Corollary 1.4")
    need(min(bin(s).count("1") for s in all_saturated(corner, 5, 5)) == 20, "pattern of the source")
    print("4 x 4 patterns: Corollary 1.4 for up to 5 x 5, and the value 20 for the fourth pattern  (%.0f s)"
          % (time.time() - START), flush=True)


# ---------------------------------------------------------------------------------------------------
# Parts 2 and 3. A matrix is a list of rows from bottom to top, a row is an integer, and bit j of it stands
# for column j+1 from the left. A pattern is given by (t12, t13, t23).

def copy_in_rows(top, middle, bottom, t):
    """Is there a copy of the pattern with these three rows?"""
    t12, t13, t23 = t
    first = top
    second = middle & top if t12 else middle
    third = bottom
    if t13:
        third &= top
    if t23:
        third &= middle
    if not first or not third:
        return False
    left = first & -first                        # leftmost possible first column
    right = 1 << (third.bit_length() - 1)        # rightmost possible third column
    return bool(second & (right - 1) & ~(2 * left - 1))


def contains(rows, t, through=None):
    """Does the matrix contain the pattern? With a row number: only copies that use this row are looked at."""
    m = len(rows)
    for low in range(m):
        for mid in range(low + 1, m):
            for high in range(mid + 1, m):
                if through is None or through in (low, mid, high):
                    if copy_in_rows(rows[high], rows[mid], rows[low], t):
                        return True
    return False


def complete(rows, n, t, rng):
    """Add ones in random order as long as the pattern does not appear. The result is saturated."""
    cells = [(i, j) for i in range(len(rows)) for j in range(n) if not rows[i] >> j & 1]
    rng.shuffle(cells)
    for i, j in cells:
        rows[i] |= 1 << j
        if contains(rows, t, i):
            rows[i] ^= 1 << j
    return rows


def ones(rows):
    return sum(bin(r).count("1") for r in rows)


def is_saturated(rows, n, t):
    if contains(rows, t):
        return False
    for i in range(len(rows)):
        for j in range(n):
            if not rows[i] >> j & 1:
                rows[i] |= 1 << j
                there = contains(rows, t, i)
                rows[i] ^= 1 << j
                if not there:
                    return False
    return True


def groups(edges, vertices):
    """Number of connected components, by joining names."""
    name = {v: v for v in vertices}
    for a, b in edges:
        x, y = name[a], name[b]
        if x != y:
            for v in name:
                if name[v] == x:
                    name[v] = y
    return len(set(name.values()))


def test_steps(rows, n, t):
    """The statements of Sections 2 to 4 for one saturated matrix."""
    m, (t12, t13, t23) = len(rows), t
    pts = {(j + 1, i + 1) for i in range(m) for j in range(n) if rows[i] >> j & 1}
    need({(1, 1), (1, 2), (2, 1)} <= pts, "Lemma 2.1")
    row = {y: sorted(x for x, v in pts if v == y) for y in range(1, m + 1)}
    col = {x: sorted(y for u, y in pts if u == x) for x in range(1, n + 1)}
    need(all(row.values()) and all(col.values()), "every row and every column contains a one")
    left_most = {(row[y][0], y) for y in row}
    lowest = {(x, col[x][0]) for x in col}
    rest = {p for p in pts if p[0] > row[p[1]][0] and p[1] > col[p[0]][0]}
    need(rest == pts - left_most - lowest, "definition of D")
    if t13 or (t12 and t23):
        need(left_most & lowest == {(1, 1)}, "Lemma 2.2")
    if t13:
        names = [("column", x) for x in range(2, n + 1)] + [("row", y) for y in range(2, m + 1)]
        need(groups([(("column", x), ("row", y)) for x, y in rest], names) == 1, "Proposition 3.1")
    elif t12 and t23:
        f = [(x, max(y for y in col[x] if row[y][0] < x)) for x in range(2, n + 1)]
        e = [(max(x for x in row[y] if col[x][0] < y), y) for y in range(2, m + 1)]
        need(set(f) <= rest and set(e) <= rest, "Lemma 4.2")
        need(len(set(f) | set(e)) >= m + n - 3, "Lemma 4.3")
    else:
        if t23:                                  # reflection
            pts, m, n = {(y, x) for x, y in pts}, n, m
            row, col = col, row
        stairs, x, y = [(1, 1)], 1, 1            # walk along the lower right boundary, Lemma 4.4
        while (x, y) != (n, m):
            if (x + 1, y) in pts and not any(u > x + 1 and v < y for u, v in pts):
                x += 1
            elif (x, y + 1) in pts:
                y += 1
            else:
                need(False, "the lower right boundary is not a path")
            stairs.append((x, y))
        need(len(stairs) == m + n - 1, "length of the path")
        need(not any(u > x and v < y for x, y in stairs for u, v in pts), "nothing below and to the right")
        if t12 or t23:
            for x, y in stairs[1:]:
                need(row[y][0] < x, "Lemma 4.5(a)")
            for x, y in stairs[1:-1]:
                need(any(v > y and row[v][0] < x for v in col[x]), "Lemma 4.5(b)")


def part_2(rng):
    for m in range(3, 10):
        for n in range(3, 10):
            rows = [2 ** n - 1] * 2 + [3 << (n - 2)] * (m - 2)
            need(ones(rows) == 2 * m + 2 * n - 4, "number of ones of the example")
            for t in ALL:
                need(is_saturated(rows, n, t), "the example is not saturated")
    print("two rows and two columns: saturated for all patterns and 3 <= m, n <= 9  (%.0f s)"
          % (time.time() - START), flush=True)


def part_3(rng):
    tested, reached = 0, 0
    for t in ALL:
        for m, n, number in ((6, 6, 60), (5, 8, 40), (9, 6, 30), (10, 11, 8)):
            for _ in range(number):
                rows = complete([0] * m, n, t, rng)
                tested += 1
                need(ones(rows) >= 2 * m + 2 * n - 4, "a saturated matrix with too few ones")
                need(t[1] or ones(rows) == 2 * m + 2 * n - 4, "Theorem 1.3")
                test_steps(rows, n, t)
        if t[1]:                                 # search for few ones: remove some, complete again
            for m, n in ((6, 7), (7, 7)):
                rows = complete([0] * m, n, t, rng)
                for _ in range(120):
                    new = [r & ~(rng.getrandbits(n) & rng.getrandbits(n)) if rng.random() < 0.6 else r for r in rows]
                    new = complete(new, n, t, rng)
                    tested += 1
                    test_steps(new, n, t)
                    need(ones(new) >= 2 * m + 2 * n - 4, "a saturated matrix with too few ones")
                    if ones(new) <= ones(rows):
                        rows = new
                need(is_saturated(rows, n, t), "completion")
                reached += ones(rows) == 2 * m + 2 * n - 4
    print("%d larger saturated matrices, up to 10 x 11: bound and steps of the proof  (%.0f s)"
          % (tested, time.time() - START), flush=True)


ALL = [(a, c, b) for c in (0, 1) for a in (0, 1) for b in (0, 1)]


def main():
    with open(os.path.join(HERE, "examples.json")) as f:
        data = json.load(f)
    rng = random.Random(2503)
    part_1(data["numbers of saturated matrices"])
    part_1_larger()
    part_2(rng)
    part_3(rng)
    print("CONFIRMED")


main()
