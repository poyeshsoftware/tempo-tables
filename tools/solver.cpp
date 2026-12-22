// MIT license, 2026 payamprivate. C++17. No input or network access.
// State key: one hexadecimal digit per point, farthest first.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <unordered_map>
#include <vector>

using Key = uint32_t;
struct State {
    double mean = 0;
    std::vector<double> pmf;
};
std::unordered_map<Key,State> states{{0,{0,{1}}}};
std::vector<Key> order;
int maxTurns = 0;

Key unit(int i) { return 1u << (4*(i-1)); }
int count(Key k, int i) { return (k / unit(i)) % 16; }

// Within a roll minimize remaining mean. Break exact floating-point ties
// by choosing the smaller packed key, irrespective of the order of moves.
Key better(Key a, Key b) {
    double x = states.at(a).mean, y = states.at(b).mean;
    return x == y ? std::min(a,b) : (x < y ? a : b);
}

Key best(Key k, int die, int next, int moves) {
    if (!k || !moves) return k;
    int top = 6;
    while (!count(k,top)) --top;
    if (die > top) return best(k-unit(top), next, next, moves-1);
    Key result = 0;
    bool found = false;
    for (int p=die; p<=top; ++p) {
        if (!count(k,p)) continue;
        Key after = k - unit(p) + (p==die ? 0 : unit(p-die));
        Key candidate = best(after, next, next, moves-1);
        result = found ? better(result,candidate) : candidate;
        found = true;
    }
    assert(found);
    return result;
}

void enumerate(int point, int left, Key k) {
    if (point) {
        for (int n=0; n<=left; ++n)
            enumerate(point-1,left-n,k+n*unit(point));
        return;
    }
    if (!k) return;
    State state;
    double cost = 0;
    for (int a=1; a<=6; ++a) {
        for (int b=1; b<=a; ++b) {
            int weight = a==b ? 1 : 2;
            Key child = a==b ? best(k,a,a,4)
                             : better(best(k,a,b,2),best(k,b,a,2));
            const auto& after = states.at(child);
            cost += weight * after.mean;
            if (state.pmf.size() < after.pmf.size()+1)
                state.pmf.resize(after.pmf.size()+1);
            for (size_t i=0; i<after.pmf.size(); ++i)
                state.pmf[i+1] += weight * after.pmf[i] / 36.0;
        }
    }
    state.mean = 1 + cost/36;
    maxTurns = std::max(maxTurns,int(state.pmf.size())-1);
    states.emplace(k,std::move(state));
    order.push_back(k);
}

int main() {
    enumerate(6,15,0);
    assert(order.size()==54263);
    std::ofstream out("finish.csv");
    out << std::setprecision(16) << "board_id";
    for (int i=1; i<=maxTurns; ++i) out << ",turn_" << i;
    out << '\n';
    for (auto k:order) {
        auto& p = states.at(k).pmf;
        p.resize(maxTurns+1);
        out << k;
        for (int i=1; i<=maxTurns; ++i) out << ',' << p[i];
        out << '\n';
    }
    return !out.good();
}
