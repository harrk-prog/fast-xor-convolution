// Experiment IV-A and IV-B: correctness and running time of naive vs fast XOR convolution.
// Output: hasil/benar.txt and hasil/waktu.csv
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>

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
double median_ms(F f, int reps) {
    std::vector<double> t;
    for (int r = 0; r < reps; ++r) {
        auto s = Clock::now();
        f();
        t.push_back(std::chrono::duration<double, std::milli>(Clock::now() - s).count());
    }
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}

int main() {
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

    std::ofstream csv("hasil/waktu.csv");
    csv << "k,N,naive_ms,fast_ms,sama\n";
    for (int k = 10; k <= 22; ++k) {
        std::size_t n = std::size_t(1) << k;
        auto a = random_vector(n), b = random_vector(n);
        std::vector<u64> cf, cn;
        double tf = median_ms([&] { cf = xor_convolution(a, b); }, 5);
        double tn = -1;
        int sama = -1;
        if (k <= 16) {
            tn = median_ms([&] { cn = xor_convolution_naive(a, b); }, k <= 14 ? 3 : 1);
            sama = cf == cn;
        }
        csv << k << ',' << n << ',' << tn << ',' << tf << ',' << sama << '\n';
        std::cout << "k=" << k << " naive=" << tn << " ms fast=" << tf << " ms sama=" << sama << "\n";
    }
}
