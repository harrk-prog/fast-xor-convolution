// Codeforces 662C "Binary Table" via XOR convolution.
// A column is an n-bit mask m. Flipping a set of rows r turns it into m ^ r, after which
// flipping the column (or not) leaves min(popcount, n - popcount) ones.
// Answer = min over r of sum_m cnt[m] * f[m ^ r] = min over r of (cnt * f)[r].
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

#include "fwht.hpp"

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n, m;
    std::cin >> n >> m;
    std::vector<std::string> row(n);
    for (auto& s : row) std::cin >> s;

    const std::size_t N = std::size_t(1) << n;
    std::vector<long long> cnt(N, 0), f(N);
    for (int j = 0; j < m; ++j) {
        std::size_t mask = 0;
        for (int i = 0; i < n; ++i)
            if (row[i][j] == '1') mask |= std::size_t(1) << i;
        ++cnt[mask];
    }
    for (std::size_t x = 0; x < N; ++x) {
        int p = __builtin_popcountll(x);
        f[x] = std::min(p, n - p);
    }

    auto g = xor_convolution(cnt, f);
    std::cout << *std::min_element(g.begin(), g.end()) << "\n";
}
