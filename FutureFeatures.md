# Future Features

This document outlines potential future enhancements for the Adams Spectral Sequence Knowledge Graph project.

## True Permanent Cycle Computation

### Background

A class in the Adams spectral sequence is a **permanent cycle** if it survives to the E-infinity page. This means it is never the source *or* the target of any non-trivial differential.

Identifying these classes with certainty is a mathematically non-trivial task that goes beyond simple data lookup.

### Proposed Implementation Plan

A robust endpoint for finding permanent cycles would require a two-phase approach:

**Phase 1: Initial Filtering Based on Known Data**

First, we would perform a query to find all candidate elements that are not involved in any differential *currently stored in our database*. The SQL for this would be:

```sql
SELECT * FROM elements
WHERE id NOT IN (
    SELECT source_id FROM differentials
) AND id NOT IN (
    SELECT target_id FROM differentials
);
```

This provides a list of candidates that survive all *known* differentials.

**Phase 2: Degree-Based Argument for Remaining Candidates**

For each remaining candidate element `x` with bidegree `(s, t)`, we must programmatically prove that it cannot be the source or target of any *future*, unknown differential `d_r` for `r >= 2`.

1.  **Check as Source:** For every `r >= 2`, a differential `d_r(x)` would land in bidegree `(s+r, t+r-1)`. We would need to implement a function that checks if this target bidegree is in a region of the spectral sequence known to be zero for degree reasons. If, for all `r`, the target is trivial, `x` cannot be a source.

2.  **Check as Target:** For every `r >= 2`, if `x` were the target of a differential `d_r(y)`, the source `y` would have to exist at bidegree `(s-r, t-(r-1))`. We would need to implement a function to check if this source bidegree is a valid, non-trivial location. If, for all `r`, the source bidegree is trivial or out of range, `x` cannot be a target.

An element that passes both the initial filtering and the degree-based argument for all `r` can be confidently labeled a true permanent cycle.

This feature would represent a significant step towards making the API a true research assistant.
