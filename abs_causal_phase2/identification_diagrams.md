# Identification diagrams

The arrows state substantive assumptions or known mechanisms. A diagram is not evidence that exchangeability or measurement validity holds.

## Review-outcome RD and the exclusion problem

```mermaid
flowchart LR
 X[True signed ABS margin] --> W[Win review]
 W --> I[Retained inventory]
 I --> Y[Future requests and corrections]
 W --> C[Changed ruling and game state]
 C --> O[Future opportunity availability]
 O --> Y
 W --> F[Feedback and confidence]
 F --> Y
 U[Player perception and context] --> S[Review requested: sample selected]
 X --> S
 U --> Y
```

The path through inventory is only one pathway. The count and feedback pathways invalidate an inventory-only exclusion restriction. The reviewed-pitch sample also requires continuity of selection; a signed proxy built using W would not be a legitimate assignment variable.

## Extra innings

```mermaid
flowchart LR
 H[Prior decisions and private information] --> E[End-nine exhaustion]
 H --> Y[Next-inning review behavior]
 E --> G[Replenishment]
 T[Entry into extras] --> G
 T --> C[Runner and leverage changes]
 C --> O[Opportunities and game survival]
 O --> Y
 G --> I[Inventory and legal eligibility]
 I --> Y
```

Every observed exhausted entrant is replenished. Nonexhausted entrants are not a randomized counterfactual. The narrow count exception is `own requests under ineligibility = 0`; it does not delete the confounding paths for strategic-rate comparisons.

## Sequential policy evaluation

```mermaid
flowchart LR
 H[Measured history] --> A[Request now]
 H --> Q[Potential review success]
 P[True pitch trajectory and context] --> Q
 P --> U[Unmeasured perception and confidence]
 U --> A
 A --> I[Next inventory]
 A --> C[Corrected ruling and next game state]
 Q --> C
 I --> B[Next request]
 C --> B
 U --> B
 A --> R[Whether official review truth is observed]
```

Current geometry can proxy some of Q and U, but is not a verified counterfactual official ruling. G-methods propagate measured histories under assumptions; they do not close unmeasured paths by fitting more flexible regressions.
