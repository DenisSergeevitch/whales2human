The [verification plan](refit-check-plan.md) selected indices 0, 249 and 498 in both archives before inspecting the records. The [checker](refit-check.py) reconstructs the target census and checks every unit contrast at those parameters using the alternate density algorithm. It also regenerates each training sample and computes finite differences of the regularized objective with step 10⁻⁵. The reported gradient diagnostic is the largest absolute coordinate of the change after one negative-gradient step projected to the parameter box. It does not establish a global optimum. The refit records do not contain per-pair source line numbers. The original seeded and file-order pairings have a separate line-by-line check.

~~~sh
python3 -I experiments/step-mixture/refit-check.py PacificCodas.csv DominicaCodas.csv OUTPUT
~~~
