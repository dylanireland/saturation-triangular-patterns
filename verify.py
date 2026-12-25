#!/usr/bin/env python3
"""Check of the paper "The saturation function of triangular 3 x 3 patterns" (first program).

Python 3.8 or later, no other packages. Run it with: python3 verify.py
The last line is CONFIRMED, or the program stops with an error.

The pattern is T = (1 t12 t13 / 0 1 t23 / 0 0 1). A 0-1 matrix M is T-saturated if it does not contain T, but
contains T as soon as any zero of it is changed to a one. As in the paper, M is a set of points (x, y): x is
the column, counted from the left, and y the row, counted from BELOW.

The zeros of a T-saturated matrix are exactly the minimal sets of cells that meet every copy of T in the full
matrix. The program lists all of these sets, so it finds ALL saturated matrices of a given size. For every
one of them it tests the number of ones and the statements of the proof (numbers as in the paper).

The matrices of the paper are in examples.json, rows from top to bottom. If you change one of them there, the
program should stop with an error.
"""
import json
import os
import time
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
START = time.time()


def need(ok, text):
    if not ok:
        raise SystemExit("ERROR: " + text)


def copies(T, m, n):
    """All copies of the k x k pattern T (rows from top to bottom) in the full matrix, as lists of cells."""
    k = len(T)
    return [[(xs[j], ys[k - 1 - i]) for i in range(k) for j in range(k) if T[i][j]]
            for xs in combinations(range(1, n + 1), k) for ys in combinations(range(1, m + 1), k)]


def is_saturated(M, T, m, n):
    """The definition, word for word."""
    every = [set(c) for c in copies(T, m, n)]
    if any(c <= M for c in every):
        return False
    for x in range(1, n + 1):
        for y in range(1, m + 1):
            if (x, y) not in M and not any((x, y) in c and c <= M | {(x, y)} for c in every):
                return False
    return True


def saturated_matrices(T, m, n):
    """All T-saturated m x n matrices, as sets of points."""
    cells = [(x, y) for y in range(1, m + 1) for x in range(1, n + 1)]
    number = {c: i for i, c in enumerate(cells)}
    every = [[number[c] for c in copy] for copy in copies(T, m, n)]
    meets = [0] * len(cells)                     # meets[i]: the copies (as bits) that contain cell i
    for j, copy in enumerate(every):
        for i in copy:
            meets[i] |= 1 << j
    result = []

    def extend(zeros, private, open_copies, allowed):
        """zeros: chosen cells. private: for each of them the copies that only this one meets.
        open_copies: copies that no chosen cell meets. allowed: cells that may still be chosen."""
        if not open_copies:
            zeros = set(zeros)
            result.append({c for i, c in enumerate(cells) if i not in zeros})
            return
        rest, best = open_copies, None
        while rest:                              # take the open copy with the fewest allowed cells
            j = (rest & -rest).bit_length() - 1
            rest &= rest - 1
            choice = [i for i in every[j] if allowed >> i & 1]
            if best is None or len(choice) < len(best):
                best = choice
                if len(best) < 2:
                    break
        for i in best:
            allowed &= ~(1 << i)
        for i in best:
            left = [p & ~meets[i] for p in private]
            if all(left):                        # every chosen cell is still needed
                extend(zeros + [i], left + [open_copies & meets[i]], open_copies & ~meets[i], allowed)
                allowed |= 1 << i

    extend([], [], (1 << len(every)) - 1, (1 << len(cells)) - 1)
    return result


def parts(M):
    """The sets L (leftmost points of the rows), U (lowest points of the columns) and D (the other points)."""
    left, low = {}, {}
    for x, y in M:
        left[y] = min(left.get(y, x), x)
        low[x] = min(low.get(x, y), y)
    L = {(x, y) for y, x in left.items()}
    U = {(x, y) for x, y in low.items()}
    return L, U, M - L - U


def connected(D, m, n):
    """Is the graph with the vertices column 2..n, row 2..m and the edges (column x, row y), (x, y) in D, connected?"""
    by_col = {x: [] for x in range(2, n + 1)}
    by_row = {y: [] for y in range(2, m + 1)}
    for x, y in D:
        by_col[x].append(y)
        by_row[y].append(x)
    cols, rows, todo = set(), {2}, [("row", 2)]
    while todo:
        kind, i = todo.pop()
        if kind == "row":
            new = [x for x in by_row[i] if x not in cols]
            cols.update(new)
            todo += [("column", x) for x in new]
        else:
            new = [y for y in by_col[i] if y not in rows]
            rows.update(new)
            todo += [("row", y) for y in new]
    return len(cols) + len(rows) == m + n - 2


def boundary(M):
    """The points of M that have no point below and to the right of them."""
    return {p for p in M if not any(q[0] > p[0] and q[1] < p[1] for q in M)}


def test_proof(M, t, m, n):
    """The statements of Sections 2 to 4 for the saturated matrix M."""
    t12, t13, t23 = t
    need({(1, 1), (1, 2), (2, 1)} <= M, "Lemma 2.1(a)")
    L, U, D = parts(M)
    if t13 or t12 and t23:
        need(len(L) == m and len(U) == n and L & U == {(1, 1)} and len(M) == m + n - 1 + len(D), "Lemma 2.2")
    if t13:
        need(connected(D, m, n), "Proposition 3.1")
        return
    if t12 and t23:
        f = {max(p for p in M - L if p[0] == x) for x in range(2, n + 1)}
        e = {max(p for p in M - U if p[1] == y) for y in range(2, m + 1)}
        need(f | e <= D, "Lemma 4.2")
        need(f & e <= {(n, m)}, "Lemma 4.3")
        return
    if t23:                                      # reflection: exchange rows and columns
        M, m, n = {(y, x) for x, y in M}, n, m
        L, U, D = parts(M)
    S = boundary(M)
    path = sorted(S)
    need(len(S) == m + n - 1 and path[0] == (1, 1) and path[-1] == (n, m), "Lemma 4.4")
    need(all(q[0] - p[0] + q[1] - p[1] == 1 for p, q in zip(path, path[1:])), "Lemma 4.4, steps")
    if t12 or t23:
        need(L & S == {(1, 1)}, "Lemma 4.5(a)")
        need(all(any(q[0] == p[0] and q[1] > p[1] for q in M - L) for p in S - {(1, 1), (n, m)}), "Lemma 4.5(b)")
    else:
        turned = {(n + 1 - x, m + 1 - y) for x, y in M}
        N = {(n + 1 - x, m + 1 - y) for x, y in boundary(turned)}
        need(len(N) == m + n - 1 and N & S == {(1, 1), (n, m)}, "Section 4.3")


def read_matrix(rows):
    m = len(rows)
    return {(x + 1, m - i) for i, r in enumerate(rows) for x, c in enumerate(r) if c == "1"}, m, len(rows[0])


def test_letters(ex):
    """The letters in Figure 5."""
    M, m, n = read_matrix(ex["rows"])
    L, U, D = parts(M)
    S = boundary(M) - {(1, 1), (n, m)}
    f = {max(p for p in M - L if p[0] == x) for x in range(2, n + 1)}
    e = {max(p for p in M - U if p[1] == y) for y in range(2, m + 1)}
    for i, row in enumerate(ex["letters"]):
        for j, c in enumerate(row):
            p = (j + 1, m - i)
            if "e" in "".join(ex["letters"]):
                sets = (("L", L), ("U", U), ("f", f), ("e", e))
            else:
                sets = (("L", L), ("f", f), ("S", S))
            name = "".join(a for a, s in sets if p in s)
            need(name == {"+": "LU", "*": "fe", ".": ""}.get(c, c), "letters in " + ex["name"])


def test_examples(data):
    for ex in data["matrices of the paper"]:
        M, m, n = read_matrix(ex["rows"])
        for T in ex["patterns"]:
            need(is_saturated(M, [[int(c) for c in r] for r in T], m, n), ex["name"] + " is not saturated")
        need(len(M) == ex["ones"], ex["name"] + " has another number of ones")
        if "letters" in ex:
            test_letters(ex)
        print("%s: %d x %d, %d ones, saturated for %d pattern(s)" % (ex["name"], m, n, len(M), len(ex["patterns"])))


def pattern_with_four_rows(word):
    a = [int(c) for c in word]
    return [[1, a[0], a[1], a[2]], [0, 1, a[3], a[4]], [0, 0, 1, a[5]], [0, 0, 0, 1]]


def test_four_rows(data):
    """Corollary 1.4 for k = 4 and Proposition 6.2."""
    for word in ("100000", "000001"):
        for m, n in ((4, 4), (4, 5), (5, 4), (5, 5)):
            found = saturated_matrices(pattern_with_four_rows(word), m, n)
            need({len(M) for M in found} == {3 * (m + n - 3)}, "Corollary 1.4")
    words = [format(i, "06b") for i in range(64)]
    good = {w for w in words if w[:3] == "000" or w[2] + w[4:] == "000"}
    good |= {"100001", "111111", "010101", "100110", "011111", "111110", "100111", "110101"}
    few = {ex["pattern"]: ex for ex in data["matrices with fewer than 3(m+n-3) ones"]}
    need(len(good) == 22 and len(few) == 42 and not good & set(few), "the lists in Proposition 6.2")
    for word, ex in few.items():
        M, m, n = read_matrix(ex["rows"])
        need(is_saturated(M, pattern_with_four_rows(word), m, n), "Proposition 6.2, " + word)
        need(len(M) == ex["ones"] < 3 * (m + n - 3), "Proposition 6.2, number of ones, " + word)
    for word in good:
        found = saturated_matrices(pattern_with_four_rows(word), 5, 5)
        need(min(len(M) for M in found) == 21, "least number of ones for 5 x 5, " + word)
    print("patterns with four rows: Corollary 1.4 up to 5 x 5, 42 matrices with few ones, 22 other patterns for 5 x 5  (%.0f s)"
          % (time.time() - START), flush=True)


def main():
    with open(os.path.join(HERE, "examples.json")) as f:
        data = json.load(f)
    test_examples(data)
    test_four_rows(data)
    table = data["numbers of saturated matrices"]
    for m, n in ((3, 3), (3, 4), (4, 3), (3, 5), (5, 3), (4, 4), (3, 6), (6, 3), (3, 7), (7, 3), (4, 5), (5, 4),
                 (4, 6), (6, 4), (5, 5)):
        line = []
        for t in [(a, c, b) for c in (0, 1) for a in (0, 1) for b in (0, 1)]:
            T = [[1, t[0], t[1]], [0, 1, t[2]], [0, 0, 1]]
            found, weights = saturated_matrices(T, m, n), {}
            for M in found:
                weights[len(M)] = weights.get(len(M), 0) + 1
                test_proof(M, t, m, n)
            if m * n <= 16:
                need(all(is_saturated(M, T, m, n) for M in found), "definition")
            need(min(weights) == 2 * m + 2 * n - 4, "Theorem 1.2")
            need(len(weights) == 1 if t[1] == 0 or 3 in (m, n) else max(weights) >= 2 * m + 2 * n - 3, "Theorem 1.3")
            key = "%d%d%d %dx%d" % (t + (m, n))
            need(key not in table or table[key] == {str(w): weights[w] for w in weights}, "table " + key)
            line.append(len(found))
        print("%d x %d: least number of ones %d; numbers of saturated matrices for the 8 patterns %s  (%.0f s)"
              % (m, n, 2 * m + 2 * n - 4, line, time.time() - START), flush=True)
    print("CONFIRMED")


if __name__ == "__main__":
    main()
