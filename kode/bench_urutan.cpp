// Experiment IV-C: does the order of the butterflies explain the slowdown for large N?
// Both versions perform exactly the same N log2 N additions and subtractions; only the order differs.
//   stage by stage: H_N = M_n ... M_1, every stage passes over the whole vector
//   recursive     : H_2m = (H_2 x I_m)(I_2 x H_m), finish one half, then the other, then combine
// All sizes are measured in random order in every round, so a change in processor speed
// during the run affects all sizes alike. Output: hasil/urutan.csv
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif

using u64 = std::uint64_t;
using Clock = std::chrono::steady_clock;

constexpr std::size_t BLOCK = 4096;  // 32 KB of 64-bit integers, fits in the L1 cache

// Same loops as fwht() in fwht.hpp, on a pointer so that it can also transform part of a vector.
template <class T>
void fwht_stages(T* a, std::size_t n) {
    for (std::size_t h = 1; h < n; h <<= 1)
        for (std::size_t i = 0; i < n; i += h << 1)
            for (std::size_t j = i; j < i + h; ++j) {
                T x = a[j], y = a[j + h];
                a[j] = x + y;
                a[j + h] = x - y;
            }
}

template <class T>
void fwht_recursive(T* a, std::size_t n) {
    if (n <= BLOCK) return fwht_stages(a, n);
    const std::size_t m = n / 2;
    fwht_recursive(a, m);
    fwht_recursive(a + m, m);
    for (std::size_t j = 0; j < m; ++j) {
        T x = a[j], y = a[j + m];
        a[j] = x + y;
        a[j + m] = x - y;
    }
}

int main() {
#ifdef _WIN32  // keep the program on one core
    SetPriorityClass(GetCurrentProcess(), HIGH_PRIORITY_CLASS);
    SetThreadAffinityMask(GetCurrentThread(), DWORD_PTR(1) << 4);
#endif
    const int kmin = 10, kmax = 23, rounds = 21;
    std::mt19937_64 rng(2026);
    std::vector<std::vector<u64>> v(kmax + 1);
    std::vector<char> sama(kmax + 1);
    for (int k = kmin; k <= kmax; ++k) {
        v[k].resize(std::size_t(1) << k);
        for (auto& x : v[k]) x = rng() % 10;
        auto p = v[k], q = v[k];
        fwht_stages(p.data(), p.size());
        fwht_recursive(q.data(), q.size());
        sama[k] = p == q;
    }

    std::vector<std::vector<double>> t[2];
    t[0].resize(kmax + 1);
    t[1].resize(kmax + 1);
    std::vector<int> order(kmax - kmin + 1);
    std::iota(order.begin(), order.end(), kmin);
    for (int r = 0; r < rounds; ++r) {
        std::shuffle(order.begin(), order.end(), rng);
        for (int k : order) {
            const std::size_t n = v[k].size();
            const std::size_t inner = std::max<std::size_t>(1, (std::size_t(1) << 18) / n);
            for (int turn = 0; turn < 2; ++turn) {
                const int id = turn ^ (r & 1);  // alternate which version goes first
                auto run = [&] { id == 0 ? fwht_stages(v[k].data(), n) : fwht_recursive(v[k].data(), n); };
                run();  // warm-up, not timed
                auto s = Clock::now();
                for (std::size_t c = 0; c < inner; ++c) run();
                t[id][k].push_back(std::chrono::duration<double, std::milli>(Clock::now() - s).count() / inner);
            }
        }
    }

    std::ofstream csv("hasil/urutan.csv");
    csv << "k,N,stages_ms,recursive_ms,stages_ns_per_op,recursive_ns_per_op,sama\n";
    for (int k = kmin; k <= kmax; ++k) {
        double med[2];
        for (int id = 0; id < 2; ++id) {
            std::sort(t[id][k].begin(), t[id][k].end());
            med[id] = t[id][k][rounds / 2];
        }
        const double ops = double(v[k].size()) * k;
        csv << k << ',' << v[k].size() << ',' << med[0] << ',' << med[1] << ',' << med[0] * 1e6 / ops << ','
            << med[1] * 1e6 / ops << ',' << int(sama[k]) << '\n';
        std::cout << "k=" << k << " stages=" << med[0] << " ms recursive=" << med[1] << " ms  ns/op "
                  << med[0] * 1e6 / ops << " vs " << med[1] * 1e6 / ops << "  ratio " << med[0] / med[1]
                  << "  sama=" << int(sama[k]) << "\n";
    }
}
