#include <musym/Prove.hpp>
#include <musym/QueryFacts.hpp>
#include <musym/RangeAnalysis.hpp>
#include <musym/ReasoningPolicy.hpp>
#include <musym/SymInt.hpp>
#include <musym/SymPredicate.hpp>

#include <fmt/format.h>

int main()
{
    using namespace musym;
    auto const N     = SymInt::symbol("n");
    auto const B     = SymInt::symbol("b");
    auto const Facts = makeQueryFacts({ N >= 1, B >= 1, B <= 11 });

    // Expressions are normalized on construction, and musym's core proves the padded size covers n.
    auto const Padded = roundUp(N + 3 * B - 3 * B, 128);
    bool const Covers = (Padded >= N).prove(Facts).isTrue();

    // Only ISL's exact reasoning narrows mod(5*b, 32) from [0, 31] to [3, 30].
    auto const Range = rangeOf(moduloSize(5 * B, 32), Facts, ReasoningPolicy { .Effort = Efforts::High });

    fmt::print("{} >= {}: {}\nmod(5*b, 32) in [{}, {}]\n", Padded, N, Covers, Range.Lower.value_or(-1),
               Range.Upper.value_or(-1));
    return Covers && Range.Lower == 3 && Range.Upper == 30 ? 0 : 1;
}
