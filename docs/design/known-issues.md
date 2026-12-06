# Known issues

- **Basic income crowds out public services.** Public spending is a share of the revenue left *after* transfers ([Government](../world/government.md)). A basic income of 0.3 costs about all of the revenue, so the government stops buying services and health care, the sectors with the most jobs. Health care output falls about a third, and unemployment doubles within a year, while households spend the basic income on factory goods that need fewer workers. Raising `public_spending` can't help, because a multiple of almost nothing is still almost nothing; only higher taxes can. Found while building spec [0002](../specs/0002-machines-bottleneck-real-output.md); whether this is the rule we want is an [open question](open-questions.md).
- **Basic income is limited by capacity in the second year.** Once factories make enough machines (spec 0002), chips and raw materials become the bottleneck: chip fabs and mines can only grow by building new capacity, which takes time.
- **Agents shrink after 2031** (see the [baseline](baseline.md)). Demand for knowledge work that grows as it gets cheaper would change this.
- **Deflation softens the crisis** for people on benefits. This is emergent; it may or may not be wanted.
- **Napkin data** throughout `data/`.

## Fixed
- *Factories stopped making the `machines` good* (the equipment most industries need as an input) when consumer demand rose, so output fell everywhere: fixed by the shortage term in the factory mix (spec 0002).
- *Short shortages of machines and robot bodies late in the game*: also fixed by spec 0002 (producers now always get at least 98% of the machines they need in the baseline).
