#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <algorithm>
#include <random>
#include <thread>
#include <vector>

std::vector<double> bootstrap(const std::vector<double>& d, int n) {
    std::vector<double> out(n);
    int t = std::max(1u, std::thread::hardware_concurrency());
    std::vector<std::thread> pool;
    for (int k = 0; k < t; ++k)
        pool.emplace_back([&, k] {
            std::mt19937_64 rng(42 + k);
            std::uniform_int_distribution<size_t> pick(0, d.size() - 1);
            for (int i = k; i < n; i += t) {
                double sum = 0;
                for (size_t j = 0; j < d.size(); ++j) sum += d[pick(rng)];
                out[i] = sum / d.size();
            }
        });
    for (auto& th : pool) th.join();
    return out;
}
PYBIND11_MODULE(fastboot, m) { m.def("bootstrap", &bootstrap); }