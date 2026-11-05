# LIFELINE Phase 1 --- Approach Note

**Group:** 53\
**Section:** A\
**Members:** Zainab Tariq (24i-2524), Yusra Shehzad (24i-2058), Javeria
Arif (24i-2522)

## 1. Converting the six case studies into data

The generator converts each LIFELINE case study into structured
numerical data. It creates the locations, roads, resources, radio
information, schedules, and other objects required by the corresponding
scenario. The constraints below guide generation and validation;
individual cases vary within these limits.

  -----------------------------------------------------------------------
  Case study                          Data design and numerical
                                      constraints
  ----------------------------------- -----------------------------------
  **1. Delta Flood**                  Generate a road network with
                                      average degree between 2.2 and 3.2.
                                      At least 40% of locations have a
                                      penalty of 2 or more. Include at
                                      least three closure waves. Food and
                                      water together make up at least 55%
                                      of the relevant resource value.

  **2. Mountain Earthquake**          Generate a road network with
                                      average degree between 2.0 and 2.6.
                                      Medicine and tools together account
                                      for at least 45% of the relevant
                                      cargo value. Incident priorities
                                      have a mean of at least 6.

  **3. Coastal Cyclone**              Include shelters at no fewer than
                                      25% of the relevant locations and
                                      at least three closure waves.
                                      Create touching/overlapping time
                                      windows, with the scenario's
                                      average overlap at least 2. Radio
                                      logs contain at least 30 distinct
                                      symbols.

  **4. Urban Flash Flood**            Generate a denser road network with
                                      average degree at least 3.5.
                                      Medium- and large-priority incident
                                      arrivals have a rate of at least
                                      1.5 per tick. Rare equipment
                                      represents at least 10% of the
                                      relevant resources.

  **5. Landslide Corridor**           Generate a sparse road network with
                                      average degree at most 2.4 and
                                      maximum degree at most 4. The
                                      farthest relevant distance is at
                                      least floor(V/4). Include at least
                                      three closure waves, and make the
                                      union of the closures disconnect
                                      the target.

  **6. Outbreak Camp**                Medicine and water together account
                                      for at least 55% of the relevant
                                      resource value. At least half of
                                      the relevant items expire by hour
                                      300. The radio log has a dominant
                                      symbol appearing in at least 25% of
                                      positions.
  -----------------------------------------------------------------------

## 2. Planted objects and claims

The generator deliberately plants useful structure in selected data so
that the validator can check meaningful properties rather than merely
checking whether a file opens.

-   **Cargo:** Tier-S cases use a small enough item count for exhaustive
    subset enumeration. The resulting optimum is used to set or verify
    the cargo claim. A value-per-kilogram greedy result is also
    calculated as a baseline; it is not treated as the exact optimum.
-   **Time windows:** Tier-S cases use exhaustive search over compatible
    window subsets to establish the claim.
-   **Rod cutting / drum prices:** Positive prices are generated, and
    Tier-S claims are established through exhaustive enumeration of
    rod-length compositions.
-   **Tours:** Distinct integer site coordinates are generated. A
    nearest-neighbour tour is improved using 2-opt; the 2-opt step is
    accepted only when it does not increase tour length. Tier-S cases
    use exhaustive permutation search for the exact claim.
-   **Sensor coverage:** The planted sensor selection covers the
    required initial nodes. Generated edges touch the planted cover, and
    the sensor graph is connected.
-   **Safety assignment:** A satisfying assignment is planted first;
    rules are then generated so that the planted assignment satisfies
    them.
-   **Rations:** A subset is selected and the target is set to the sum
    of that subset.
-   **Other optimization data:** Pipeline dimensions and drum prices are
    generated as input data. The generator does not claim to implement
    the final Phase-2 matrix-chain or rod-cutting solution algorithms.

The exhaustive routines used while constructing small Tier-S claims are
data-generation helpers. They should not be confused with the proposed
final algorithms for Phase 2.

## 3. Traps and validator checks

Four deliberately difficult cases are included to test whether the data
and claims are meaningful:

-   **Trap 46 --- monotone cargo fields:** Cargo-related values are
    arranged monotonically to expose assumptions that may incorrectly
    treat a sorted field as proof of an optimal selection.
-   **Trap 47 --- greedy underperformance:** The value-per-kilogram
    greedy solution is constrained to achieve no more than 60% of the
    exact dynamic-programming optimum. This demonstrates why a greedy
    heuristic is not always optimal for 0/1 knapsack.
-   **Trap 48 --- cost versus hop count:** A large road network
    (1,500--3,000 locations) contains a long path and a more expensive
    route with fewer hops. This distinguishes the cheapest path from the
    path with the fewest edges.
-   **Trap 49 --- repeated-symbol near miss:** A long radio log
    (50,000--100,000 symbols) is dominated by a repeated block. Several
    patterns have long matching prefixes but do not occur in full,
    testing correct pattern matching and avoiding false positives.

The validator applies the project's V1--V8 checks. In broad terms, these
cover workbook structure and required fields; numeric bounds and domain
constraints; identifiers and references; road-network and closure
properties; resource, claim, and pattern consistency; schedule and
incident constraints; scenario-specific signatures; and the planted
traps. Pattern counts are recomputed with overlapping matches where
required. The validator also checks graph connectivity, route-related
claims, and other cross-sheet relationships rather than relying only on
individual cell values.

The validation suite includes two valid fixtures, which must be
accepted, and deliberately corrupted fixtures, which must be rejected.
The generated validation report records the results for all 50 generated
cases and the broken-copy tests.

## 4. Two difficult design decisions per case study

  -----------------------------------------------------------------------
  Case study              Difficult decision 1    Difficult decision 2
  ----------------------- ----------------------- -----------------------
  **1. Delta Flood**      Keeping the road graph  Balancing resource
                          sparse enough to        values so food and
                          resemble disrupted      water meet the required
                          flood infrastructure    share without making
                          while still meeting the every cargo choice
                          required connectivity   trivial.
                          constraints.            

  **2. Mountain           Maintaining a sparse    Generating incident
  Earthquake**            network while           priorities with enough
                          preserving useful       variation while keeping
                          alternative routes for  their mean at or above
                          route-cost and          the required threshold.
                          hop-count checks.       

  **3. Coastal Cyclone**  Creating enough         Producing genuinely
                          shelters and closure    overlapping windows and
                          waves without making    a sufficiently varied
                          the time-window data    radio alphabet while
                          inconsistent.           retaining valid
                                                  pattern/report
                                                  relationships.

  **4. Urban Flash        Making the network      Meeting the
  Flood**                 denser while keeping    medium/large incident
                          edge and location       arrival-rate
                          references consistent.  requirement without
                                                  producing an
                                                  unrealistic or unusable
                                                  incident sequence.

  **5. Landslide          Keeping the graph       Designing closure waves
  Corridor**              sparse and its maximum  whose union disconnects
                          degree limited while    the target, while each
                          ensuring the required   individual wave remains
                          distant locations       within its own size
                          exist.                  constraints.

  **6. Outbreak Camp**    Meeting the             Creating a strongly
                          medicine-and-water      repeated radio symbol
                          share while retaining a without making the
                          varied set of resource  pattern data or
                          values and expiry       near-miss trap checks
                          times.                  inconsistent.
  -----------------------------------------------------------------------

## 5. Reproducibility

The workbook is generated by the group's Python generator using a group
seed. From the project root, run:

``` powershell
python generator/main.py --seed 123 --out cases.xlsx
```

Run the validation tests from the same project root:

``` powershell
python -m pytest -v
```

The seed used for the submitted workbook should be kept consistent with
the group's recorded generation run. The validator and its tests should
be run against the generated workbook before submission.
