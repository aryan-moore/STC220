# Numerical implementation notes

One predeclared weak-ridge candidate exhausted 1,000 L-BFGS iterations during an
initial development run. No candidate was removed and no statistical choice was
changed. The solver now falls back to damped Newton steps with the exact Hessian
of the same penalized likelihood, and checks its gradient. The complete nested
run is regenerated with that implementation. Partial numerical-run output is
not treated as a separate scientific result. The candidate grid, folds, loss,
selection rule and development design remain unchanged.

All four predeclared conventional feature families also receive their own
inner-selected penalty and an outer-fold score in the complexity diagnostic.
Those outer scores diagnose model complexity; they do not select the final
baseline. Final selection uses the predeclared inner-CV procedure on the 603
training games only.
