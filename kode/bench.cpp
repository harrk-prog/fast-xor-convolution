// Experiment IV-A and IV-B: correctness and running time of naive vs fast XOR convolution.
// Within every round the sizes are measured in random order, so a change in processor speed
// during the run affects all sizes alike. Output: hasil/benar.txt and hasil/waktu.csv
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

#include "fwht.hpp"

using u64 = std::uint64_t;  // wraps modulo 2^64; final N*c_k < 2^63, so the result is exact
using Clock = std::chrono::steady_clock;

static std::mt19937_64 rng(2026);

std::vector<u64> random_vector(std::size_t n) {
    std::uniform_int_distribution<int> d(0, 9);
    std::vector<u64> v(n);
    for (auto& x : v) x = d(rng);
    return v;
}

template <class F>
double time_ms(F f, std::size_t inner) {
    auto s = Clock::now();
    for (std::size_t c = 0; c < inner; ++c) f();
    return std::chrono::duration<double, std::milli>(Clock::now() - s).count() / inner;
}

double median(std::vector<double> t) {
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}

int main() {
#ifdef _WIN32  // keep the program on one core
    SetPriorityClass(GetCurrentProcess(), HIGH_PRIORITY_CLASS);
    SetThreadAffinityMask(GetCurrentThread(), DWORD_PTR(1) << 4);
#endif
    std::ofstream benar("hasil/benar.txt");
    int lulus = 0, total = 0;
    for (int k = 0; k <= 12; ++k)
        for (int trial = 0; trial < 20; ++trial) {
            std::size_t n = std::size_t(1) << k;
            auto a = random_vector(n), b = random_vector(n);
            ++total;
            lulus += xor_convolution(a, b) == xor_convolution_naive(a, b);
        }
    benar << "random tests N = 2^0 .. 2^12, 20 each: " << lulus << " / " << total << " identical\n";
    std::cout << "correctness: " << lulus << " / " << total << "\n";

    const int kmin = 10, kmax = 22, knaive = 16, rounds = 21, few = 3;
    std::vector<std::vector<u64>> a(kmax + 1), b(kmax + 1), cf(kmax + 1), cn(kmax + 1);
    std::vector<std::vector<double>> tf(kmax + 1), tn(kmax + 1);
    std::vector<int> order(kmax - kmin + 1);
    std::iota(order.begin(), order.end(), kmin);
    for (int k : order) a[k] = random_vector(std::size_t(1) << k), b[k] = random_vector(std::size_t(1) << k);

    for (int r = 0; r < rounds; ++r) {
        std::shuffle(order.begin(), order.end(), rng);
        for (int k : order) {
            const std::size_t inner = std::max<std::size_t>(1, (std::size_t(1) << 16) >> k);
            auto fast = [&] { cf[k] = xor_convolution(a[k], b[k]); };
            fast();  // warm-up, not timed
            tf[k].push_back(time_ms(fast, inner));
            if (k <= 13 || (k <= knaive && r < few))
                tn[k].push_back(time_ms([&] { cn[k] = xor_convolution_naive(a[k], b[k]); }, 1));
        }
    }

    std::ofstream csv("hasil/waktu.csv");
    csv << "k,N,naive_ms,fast_ms,sama\n";
    for (int k = kmin; k <= kmax; ++k) {
        const bool has = k <= knaive;
        const double mn = has ? median(tn[k]) : -1, mf = median(tf[k]);
        const int sama = has ? int(cf[k] == cn[k]) : -1;
        csv << k << ',' << a[k].size() << ',' << mn << ',' << mf << ',' << sama << '\n';
        std::cout << "k=" << k << " naive=" << mn << " ms fast=" << mf << " ms speedup=" << (has ? mn / mf : 0)
                  << " sama=" << sama << "\n";
    }
}
