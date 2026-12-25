// Patterns with four rows, for Section 6 of "The saturation function of triangular 3 x 3 patterns".
//
//   c++ -O2 -std=c++17 -o four_rows four_rows.cpp
//   ./four_rows 5 6                    all 64 upper triangular patterns with ones on the diagonal
//   ./four_rows 6 7 100101 111111      only these patterns, named by the entries t12 t13 t14 t23 t24 t34
//
// For every pattern T the program lists all T-saturated m x n matrices (4 <= m, n and mn <= 42). Their zeros are
// the minimal sets of cells that meet every copy of T in the full matrix. It prints the least number of ones, the
// value 3(m+n-3) of the formula, one matrix with the least number of ones (rows from top to bottom), and how many
// saturated matrices there are with each number of ones.
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
using namespace std;
typedef unsigned long long u64;

const int W = 9;                       // at most 64 * W copies
struct Set { u64 w[W]; };              // a set of copies
static int words;
static bool any(const Set& a) {
  u64 x = 0;
  for (int i = 0; i < words; i++) x |= a.w[i];
  return x != 0;
}

static int m, n, cells, copies;
static Set through[64];                // through[v]: the copies that contain cell v
static u64 copy_cells[64 * W];         // the cells of each copy
static map<int, u64> number;           // number[k]: how many saturated matrices have k ones
static u64 best_zeros;
static int most_zeros;

// zeros: the chosen cells, `depth` of them. alone[i]: the copies that contain only the i-th chosen cell.
// open: the copies without a chosen cell. allowed: the cells that may still be chosen.
static void extend(int depth, const Set* alone, const Set& open, u64 zeros, u64 allowed) {
  if (!any(open)) {
    number[cells - depth]++;
    if (depth > most_zeros) { most_zeros = depth; best_zeros = zeros; }
    return;
  }
  int best = -1, fewest = 1000;
  for (int i = 0; i < words && fewest > 1; i++)
    for (u64 u = open.w[i]; u; u &= u - 1) {
      int e = i * 64 + __builtin_ctzll(u), k = __builtin_popcountll(copy_cells[e] & allowed);
      if (k < fewest) { fewest = k; best = e; if (k <= 1) break; }
    }
  u64 choice = copy_cells[best] & allowed;
  allowed &= ~choice;
  Set next[64], rest;
  for (; choice; choice &= choice - 1) {
    int v = __builtin_ctzll(choice);
    bool needed = true;                // is every chosen cell still needed?
    for (int i = 0; i < depth && needed; i++) {
      for (int j = 0; j < words; j++) next[i].w[j] = alone[i].w[j] & ~through[v].w[j];
      needed = any(next[i]);
    }
    if (!needed) continue;
    for (int j = 0; j < words; j++) {
      next[depth].w[j] = open.w[j] & through[v].w[j];
      rest.w[j] = open.w[j] & ~through[v].w[j];
    }
    extend(depth + 1, next, rest, zeros | 1ULL << v, allowed);
    allowed |= 1ULL << v;
  }
}

static vector<array<int, 4>> fours(int k) {
  vector<array<int, 4>> r;
  for (int a = 0; a < k; a++) for (int b = a + 1; b < k; b++) for (int c = b + 1; c < k; c++)
    for (int d = c + 1; d < k; d++) r.push_back({a, b, c, d});
  return r;
}

int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: four_rows m n [patterns]\n"); return 2; }
  m = atoi(argv[1]); n = atoi(argv[2]); cells = m * n;
  auto rows = fours(m), cols = fours(n);
  if (m < 4 || n < 4 || cells > 42 || rows.size() * cols.size() > 64 * W) { fprintf(stderr, "size not possible\n"); return 2; }
  vector<string> patterns(argv + 3, argv + argc);
  if (patterns.empty())
    for (int p = 0; p < 64; p++) {
      string s;
      for (int b = 5; b >= 0; b--) s += char('0' + (p >> b & 1));
      patterns.push_back(s);
    }
  const int formula = 3 * (m + n - 3);
  for (const string& s : patterns) {
    if (s.size() != 6 || s.find_first_not_of("01") != string::npos) { fprintf(stderr, "bad pattern\n"); return 2; }
    int t[4][4] = {{1, s[0] - '0', s[1] - '0', s[2] - '0'}, {0, 1, s[3] - '0', s[4] - '0'}, {0, 0, 1, s[5] - '0'}, {0, 0, 0, 1}};
    memset(through, 0, sizeof through);
    copies = 0;
    for (auto& r : rows) for (auto& c : cols) {
      u64 q = 0;
      for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) if (t[i][j]) {
        int v = r[i] * n + c[j];
        q |= 1ULL << v;
        through[v].w[copies >> 6] |= 1ULL << (copies & 63);
      }
      copy_cells[copies++] = q;
    }
    words = (copies + 63) / 64;
    Set all, none[64];
    memset(&all, 0, sizeof all);
    for (int i = 0; i < copies; i++) all.w[i >> 6] |= 1ULL << (i & 63);
    number.clear();
    most_zeros = -1;
    extend(0, none, all, 0, (1ULL << cells) - 1);
    int least = cells - most_zeros;
    printf("%s  %d x %d  least %d  formula %d  %s ", s.c_str(), m, n, least, formula, least < formula ? "SMALLER" : "equal  ");
    for (int i = 0; i < m; i++) {
      putchar(' ');
      for (int j = 0; j < n; j++) putchar(best_zeros >> (i * n + j) & 1 ? '0' : '1');
    }
    printf("  numbers:");
    for (auto& x : number) printf(" %d:%llu", x.first, x.second);
    printf("\n");
    fflush(stdout);
  }
}
