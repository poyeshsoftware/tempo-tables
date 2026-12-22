#pragma once
#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <vector>

namespace tempo {
using weights = std::vector<long double>;

struct result {
    long double earlier, same_turn, later;
    long double expected_a, expected_b, expected_first_finish;
    long double a_starts() const { return earlier + same_turn; }
    long double b_starts() const { return earlier; }
};

// Each weight is a count or mass for finishing in index+1 turns.
inline weights probabilities(weights w) {
    long double peak = 0;
    for (auto v : w) {
        if (!std::isfinite(v) || v < 0)
            throw std::invalid_argument("weights must be finite and nonnegative");
        peak = std::max(peak, v);
    }
    if (peak == 0) throw std::invalid_argument("at least one weight must be positive");
    long double total = 0;
    for (auto& v : w) total += (v /= peak);
    for (auto& v : w) v /= total;
    return w;
}

// A and B finish independently. Sum tails directly to preserve rare events.
inline result compare(const weights& a, const weights& b) {
    const auto x = probabilities(a), y = probabilities(b);
    long double tail_a = 0, tail_b = 0;
    result r{};
    for (auto n = std::max(x.size(), y.size()); n > 0; --n) {
        const auto p = n <= x.size() ? x[n-1] : 0;
        const auto q = n <= y.size() ? y[n-1] : 0;
        r.earlier += p * tail_b;
        r.later += q * tail_a;
        r.same_turn += p * q;
        r.expected_a += n * p;
        r.expected_b += n * q;
        tail_a += p;
        tail_b += q;
        r.expected_first_finish += tail_a * tail_b;
    }
    return r;
}
}
