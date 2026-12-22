# Fast XOR Convolution

Source code and measurement data for the paper *Diagonalizing XOR Convolution with the Walsh–Hadamard Matrix for Fast Computation in Competitive Programming*, written for IF2123 Linear Algebra and Geometry, Institut Teknologi Bandung, 2026/2027.

The XOR convolution of two vectors of length N = 2^n is

```
c_k = sum of a_i * b_j over all i, j with i XOR j = k
```

which is the matrix-vector product `c = B a` with `B_ki = b_(k XOR i)`. The Hadamard matrix `H` diagonalizes `B` for every `b`, so

```
c = (1/N) H ((H a) .* (H b))
```

and the fast Walsh–Hadamard transform computes each product with `H` in N log2 N operations instead of N^2.

![B before and after the change of basis](gambar/diagonal.png)

## Usage

```cpp
#include "fwht.hpp"

std::vector<long long> a{1, 2, 0, 1}, b{3, 0, 1, 2};
auto c = xor_convolution(a, b);  // 5 7 5 7
```

Both vectors must have the same length, and that length must be a power of two.

## Files

| Path | Content |
|---|---|
| `kode/fwht.hpp` | the transform, the fast convolution, and the O(N^2) version |
| `kode/bench.cpp` | correctness test and running times (Sections IV-A and IV-B) |
| `kode/bench_urutan.cpp` | stage-by-stage order against recursive order (Section IV-C) |
| `kode/cf662c.cpp` | solution to [Codeforces 662C](https://codeforces.com/problemset/problem/662/C) (Section IV-D) |
| `kode/cf662c_langsung.cpp` | the same problem solved without the transform |
| `kode/uji_662c.py` | checks `cf662c` against brute force |
| `kode/bench_662c.py` | times both 662C programs |
| `kode/verifikasi.py` | checks the matrix identities with NumPy and plots Fig. 4 and Fig. 5 |
| `kode/diagram_diagonal.py`, `kode/diagram_butterfly.py` | draw Fig. 1 and Fig. 2 |
| `kode/hasil/` | measurement results; `pengukuran-lain/` holds the three earlier runs mentioned in Section IV-B |
| `gambar/` | figures used in the paper |

## Reproducing the experiments

You need a C++17 compiler and Python 3 with NumPy and Matplotlib. Run everything from the `kode` folder and keep the `.exe` names, because the Python scripts look for them.

```
cd kode
g++ -std=c++17 -O2 -static bench.cpp -o bench.exe
g++ -std=c++17 -O2 -static bench_urutan.cpp -o bench_urutan.exe
g++ -std=c++17 -O2 -static cf662c.cpp -o cf662c.exe
g++ -std=c++17 -O2 -static cf662c_langsung.cpp -o cf662c_langsung.exe

./bench.exe
./bench_urutan.exe
python uji_662c.py
python bench_662c.py
python verifikasi.py
```

Each program overwrites its own file in `hasil`. `bench_662c.py` takes a few minutes, since the solution without the transform needs about two minutes for n = 20.

## Results

Measured on an Intel Core i7-1165G7 with g++ 16.2.

| N | Naive (ms) | Fast (ms) | Speedup |
|---:|---:|---:|---:|
| 2^10 | 0.773 | 0.0166 | 47 |
| 2^13 | 51.4 | 0.165 | 312 |
| 2^16 | 3342 | 1.85 | 1806 |
| 2^20 | not run | 47.9 | |

For Codeforces 662C with n = 20 and m = 100,000, the solution takes 0.137 s with the transform and 125 s without it.
