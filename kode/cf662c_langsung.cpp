// Codeforces 662C "Binary Table" without the transform, for comparison with cf662c.cpp.
// The sum over x of cnt[x] * f[x ^ r] is evaluated directly for every r. Only masks that
// occur in the table are visited, so the cost is 2^n * min(m, 2^n) table look-ups.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <limits>
#include <string>
#include <vector>

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n, m;
    std::cin >> n >> m;
    std::vector<std::string> row(n);
    for (auto& s : row) std::cin >> s;

    const std::size_t N = std::size_t(1) << n;
    std::vector<std::uint32_t> cnt(N, 0);
    for (int j = 0; j < m; ++j) {
        std::size_t mask = 0;
        for (int i = 0; i < n; ++i)
            if (row[i][j] == '1') mask |= std::size_t(1) << i;
        ++cnt[mask];
    }
    std::vector<std::uint8_t> f(N);
    for (std::size_t x = 0; x < N; ++x) {
        int p = __builtin_popcountll(x);
        f[x] = static_cast<std::uint8_t>(std::min(p, n - p));
    }
    std::vector<std::uint32_t> mask, weight;
    for (std::size_t x = 0; x < N; ++x)
        if (cnt[x]) {
            mask.push_back(static_cast<std::uint32_t>(x));
            weight.push_back(cnt[x]);
        }

    std::uint64_t best = std::numeric_limits<std::uint64_t>::max();
    for (std::size_t r = 0; r < N; ++r) {
        std::uint64_t ones = 0;
        for (std::size_t j = 0; j < mask.size(); ++j) ones += std::uint64_t(weight[j]) * f[mask[j] ^ r];
        best = std::min(best, ones);
    }
    std::cout << best << "\n";
}
