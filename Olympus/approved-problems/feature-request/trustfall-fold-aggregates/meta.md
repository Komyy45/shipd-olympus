---
Repository: https://github.com/obi1kenobi/trustfall
Language: Rust
Issue: none (original feature request)
Commit: f909e5c8f957ed7f7b58dd1a167ba3554ece13c1
Title: Add value-aggregation operators to fold @transform
---

# Add value-aggregation operators to fold @transform

Extend the `@transform` directive on `@fold` edges with value-aggregation operators, each taking a `target` argument naming the integer property to aggregate: `sum`, `min`, `max`, `average`, `product`, `median`, `range`, `distinctCount`, `mode`, `variance`, `stddev`, `first`, `last`, `countNonNull`, `sampleVariance`, and `midrange`. Each computes its namesake statistic over the target values of the folded elements, ignoring null values. Like count, the result can be output, tagged, and filtered.

The `average`, `median`, `variance`, `stddev`, `sampleVariance`, and `midrange` results are non-integer numbers; the rest remain integers. An even-count median averages the two middle values. `range` is the maximum minus the minimum, and `midrange` is their mean. `variance` and `stddev` are population statistics, while `sampleVariance` applies Bessel's correction and is null for fewer than two values. `mode` resolves frequency ties toward the smallest value. `first` and `last` are the first and last non-null values in the order the fold produced them.

Over an empty fold, `sum` is zero, `product` is one, `distinctCount` and `countNonNull` are zero, and every other operator is null. A fold inside a non-existent optional scope is null for all of them. A `target` that is missing, or that does not name an integer scalar property on the folded vertex, is rejected.
