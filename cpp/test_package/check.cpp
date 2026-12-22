#include <tempo/race.hpp>
#include <limits>
#include <iostream>
using namespace tempo;
void near(long double got, long double want) {
    if (!std::isfinite(got) || std::abs(got - want) > 1e-12L)
        throw std::runtime_error("inconsistent race probability");
}
int main() {
    auto r = compare({1,5}, {1,5});
    near(r.a_starts(),31.L/36);
    near(r.b_starts(),5.L/36);
    near(r.expected_first_finish,1+25.L/36);
    using L = std::numeric_limits<long double>;
    near(compare({L::max(),L::max()},{1}).same_turn,0.5L);
    for (weights bad : std::vector<weights>{{},{0,0},{1,-1},{L::infinity()},{L::quiet_NaN()}}) {
        try { compare({1}, bad); return 1; }
        catch (const std::invalid_argument&) {}
    }
    for (int i=1; i<=63; ++i) for (int j=1; j<=63; ++j) {
        weights a,b;
        for(int k=i;k;k/=2) a.push_back(k%2);
        for(int k=j;k;k/=2) b.push_back(k%2);
        const auto v = compare(a,b);
        long double e=0,t=0,m=0,total=0;
        for(size_t p=0;p<a.size();++p) for(size_t q=0;q<b.size();++q){
            auto mass = a[p]*b[q];
            total += mass;
            e += mass*(p<q);
            t += mass*(p==q);
            m += mass*(1+std::min(p,q));
        }
        near(v.earlier,e/total);
        near(v.same_turn,t/total);
        near(v.later,1-(e+t)/total);
        near(v.expected_first_finish,m/total);
    }
    std::cout << "3969 pairs passed plus scale, input and race examples\n";
}
