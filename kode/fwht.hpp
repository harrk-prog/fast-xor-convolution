#pragma once
#include <cstddef>
#include <vector>

// In-place fast Walsh-Hadamard transform: a <- H a, n = a.size() must be a power of two.
// Stage with half-width h applies the butterfly (x, y) -> (x + y, x - y) to indices h apart.
template <class T>
void fwht(std::vector<T>& a) {
    const std::size_t n = a.size();
    for (std::size_t h = 1; h < n; h <<= 1)
        for (std::size_t i = 0; i < n; i += h << 1)
            for (std::size_t j = i; j < i + h; ++j) {
                T x = a[j], y = a[j + h];
                a[j] = x + y;
                a[j + h] = x - y;
            }
}

// c = (1/N) H ((H a) .* (H b))
template <class T>
std::vector<T> xor_convolution(std::vector<T> a, std::vector<T> b) {
    fwht(a);
    fwht(b);
    for (std::size_t i = 0; i < a.size(); ++i) a[i] *= b[i];
    fwht(a);
    const T n = static_cast<T>(a.size());
    for (T& x : a) x /= n;
    return a;
}

// c_k = sum over i xor j = k of a_i b_j, O(N^2)
template <class T>
std::vector<T> xor_convolution_naive(const std::vector<T>& a, const std::vector<T>& b) {
    const std::size_t n = a.size();
    std::vector<T> c(n, 0);
    for (std::size_t i = 0; i < n; ++i)
        for (std::size_t j = 0; j < n; ++j) c[i ^ j] += a[i] * b[j];
    return c;
}
