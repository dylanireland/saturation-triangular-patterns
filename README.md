# The saturation function of triangular 3 x 3 patterns

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

The paper is on Hexagon: [hexagon:2612.10745](https://hexagonmath.org/2612.10745).

How few ones can a table of zeros and ones have if it avoids a pattern, but every further one would create it? For
the triangular patterns with three rows A. Brahms, A. Duan, J. Geneson and J. Greene conjectured the exact answer in
2025 [1]. The paper in this repository, [paper.tex](paper.tex), proves the conjecture.

## The question

A table contains a pattern if you can get the pattern from the table by deleting rows and columns and changing ones
to zeros. A table is called saturated for the pattern if it does not contain the pattern, but contains it as soon
as any of its zeros is changed to a one.

The patterns of the conjecture have three rows and three columns, ones on the diagonal and zeros below it. The three
places above the diagonal can be zero or one, so there are eight of them:

    1 * *
    0 1 *
    0 0 1

This table is saturated for all eight patterns:

    0 1 1 1
    1 1 0 1
    1 0 0 1
    1 1 1 1

For example, change the zero in the second row to a one. Then the rows 1, 2, 3 and the columns 2, 3, 4 contain the
full pattern

    1 1 1
    . 1 1
    . . 1

where a dot means that it does not matter what is there.

## The answer

For every one of the eight patterns, every number m >= 3 of rows and every number n >= 3 of columns, the smallest
number of ones in a saturated table is

    2m + 2n - 4

The table above has 12 = 2*4 + 2*4 - 4 ones, so it is as small as possible. That this number is enough was known
[3]: fill two rows and two columns. The new part is that fewer ones are never enough. For the pattern with ones only
on the diagonal it was known, too [2, 4].

The paper also shows:

- If the corner place of the pattern (first row, third column) is 0, then all saturated tables have the same number
  of ones. If it is 1, this is so only for tables with three rows or three columns.
- For patterns with k rows the corresponding formula is (k-1)(m+n-k+1). It is true for two series of patterns, for
  every k. For k = 4 it is false for 42 of the 64 triangular patterns. For the other 22 it is true for all small
  tables that were tested, and the general case is open.

## The idea of the proof

Take a saturated table. Every row has a leftmost one and every column has a lowest one. These are m+n-1 ones, and
the proof has to find m+n-3 others. If the corner of the pattern is 1, call the others edges between a row and a
column. The proof shows that these edges connect all rows and columns except the lowest row and the first column, and
to connect m+n-2 things one needs at least m+n-3 edges. If the corner is 0, the others are found directly, one in
every row and one in every column, or along a path from the lower left to the upper right corner.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about ten seconds. The last line has to be
CONFIRMED. The program finds all saturated tables of 15 sizes, up to 5 rows and 5 columns or 4 rows and 6 columns,
for all eight patterns, and tests the statement and the steps of the proof for each of them. It also checks the
matrices in [examples.json](examples.json), among them those for the 42 patterns with four rows.

    python3 second_check.py

This takes about half a minute and shares no code with the first program. It goes through all tables with up to 5 rows
and 5 columns, more than 33 million, and finds the same numbers. Then it tests larger tables that it finds at random.
Both programs run on GitHub after every change.

    c++ -O2 -std=c++17 -o four_rows four_rows.cpp
    ./four_rows 5 6

This program lists the saturated tables for the patterns with four rows.

The programs only cover small cases. That the statement holds for every size rests on the proof, which does not use
them. Only the statements about patterns with four rows rest on computations.

## Earlier work

- For the patterns with ones only on the diagonal, with k rows, all saturated tables have (k-1)(m+n-k+1) ones. J. Herzog
  and N. V. Trung found this in 1992 in algebra, where the tables are the facets of a simplicial complex [4, 5].
  R. A. Brualdi and L. Cao [2] found it again and began the study of saturated tables.
- R. Fulek and B. Keszegh [3] introduced the saturation function, proved the upper bound for all patterns, and showed
  how to extend some patterns by one row and one column.
- A. Brahms, A. Duan, J. Geneson and J. Greene [1] made the conjecture. They had found the values for four small sizes
  with an integer linear program, and also a pattern with four rows for which the formula is false.

How the work was made is stated in the Acknowledgments of the paper.

1. A. Brahms, A. Duan, J. Geneson and J. Greene, [Saturation of 0-1 matrices](https://arxiv.org/abs/2503.03193v1),
   preprint, version 1, 5 March 2025, Problem 8.2.
2. R. A. Brualdi and L. Cao, [Pattern-avoiding (0,1)-matrices and bases of permutation
   matrices](https://arxiv.org/abs/2005.00379), *Discrete Applied Mathematics* 304 (2021), 196-211.
3. R. Fulek and B. Keszegh, [Saturation problems about forbidden 0-1
   submatrices](https://arxiv.org/abs/2010.08256), *SIAM Journal on Discrete Mathematics* 35 (2021), 1964-1977.
4. J. Herzog and N. V. Trung, [Gröbner bases and multiplicity of determinantal and Pfaffian
   ideals](https://doi.org/10.1016/0001-8708(92)90050-U), *Advances in Mathematics* 96 (1992), 1-37.
5. W. Bruns and A. Conca, [Gröbner bases and determinantal ideals](https://arxiv.org/abs/math/0302058), survey, 2003,
   Proposition 6.4 and the text after it.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and
[LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this work, use [CITATION.cff](CITATION.cff) or the "Cite this
repository" button on GitHub.
