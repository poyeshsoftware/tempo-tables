# Tempo Race for C++17

How often does the order of service decide a tie? Give this header two histograms of completion times. It calculates the probability that A finishes earlier, later or on the same turn as B. It also reports both expected durations and the expected first completion round. For a simulation that produces thousands of finish times, you can discard individual observations once you have counted them.

## Try a race

Save this program as demo.cpp and run `c++ -std=c++17 -Iinclude demo.cpp -o demo && ./demo` from this directory. The header has no external dependencies.

```cpp
#include <tempo/race.hpp>
#include <iostream>

int main() {
    auto r = tempo::compare({1, 5}, {1, 5});
    std::cout << r.a_starts() << ' ' << r.b_starts() << '\n';
    std::cout << r.expected_first_finish << '\n';
}
```

Expected output is 0.861111, 0.138889 and 1.69444. Both probabilities are for A. When B starts, A must finish strictly sooner. If A starts, an equal turn count suffices. Their difference is the probability of equal finish times.

Imagine a [Boardgammon](https://boardgammon.com/) bear-off with three checkers on each one-point and all the rest off. One double clears the board. Any other roll takes two checkers off and leaves one for the next turn. Each player's weights are therefore 1 and 5. This example assumes independent fair rolls. For a [Chess Moment](https://boardgammon.com/chess/) pawn ending the kings can block one another. The independence assumption breaks down. Use the [paired position lookup](https://poyeshsoftware.github.io/tempo-tables/) for that question.

## A second use case

Suppose two independent workers attempt identical jobs. A completed 30 jobs by poll one, 20 additional jobs by poll two and 50 more by poll three. B completed all jobs at poll two. Use `compare({30,20,50}, {0,1})`. A is earlier 30% of the time and ties 20%. The first job finishes after an average of 1.7 polls. Common outages or different job mixes invalidate this interpretation.

## Contract and numerical behavior

- Input element zero represents one turn. Supply incremental mass, never a cumulative distribution. Preserve empty intervals with zeros. An omitted tail is assumed to have no mass. Represent censored observations separately.
- A vector may hold counts or probabilities. Each is normalized independently. Empty, negative, nonfinite and all-zero inputs throw std::invalid_argument. The public probabilities function returns normalized weights.
- The result fields are earlier, same_turn, later, expected_a, expected_b and expected_first_finish. The last measures rounds until either finishes, counting a partial round as one. earlier + same_turn + later is one within floating point precision.
- The routine scales by each maximum before summation. It visits both arrays backwards, accumulating strict survival probabilities for each comparison. Summing the product of inclusive tails gives the expected minimum. Time and temporary storage are linear in the combined vector lengths. Extreme ratios may underflow.

## Package manager workflows

Clone the entire repository. These local recipes ship with the source. No central registry entry is needed.

**Conan 2** with CMake and a configured C++17 profile. Run `conan profile detect` if you have no default profile, then `conan create . -nr`. The test package builds a separate consumer. Require `tempo-race/1.0.0` and use the CMake target `tempo-race::tempo-race` with CMakeDeps.

**vcpkg** in classic mode. Run `vcpkg install tempo-race --overlay-ports="$PWD/ports"` here. Keep the port next to the source as checked out. Add the installed triplet's include directory to your compiler search path and include tempo/race.hpp. No linking step is required.

**Test without either manager**

```sh
c++ -std=c++17 -Iinclude test_package/check.cpp -o check
./check
```

The test compares 3,969 pairs of binary histograms against direct enumeration, checks the worked race and exercises invalid and very large inputs.
