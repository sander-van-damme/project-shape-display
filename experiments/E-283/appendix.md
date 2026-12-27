### Stock mass versus screw support

**Retain the stock route conditionally; do not transfer its 850-rpm schedule into
an operating claim.** `OPENBLAS_NUM_THREADS=1 python3
experiments/E-283/checks/load_screen.py` applies E-262's existing
linear beam model to the changed moving body. This is a calculated sensitivity,
not calibrated contact dynamics, measured material properties or a motor rating.
No new bearing, thread, owner print or purchase is selected.

Tube mass12.05 g plus **assumed2-g ends/joining** gives14.05 g. The printed
E-277 control is5.18 g:124×23.44 mm² channel,2-mm integral cap and solid10.3²×10-mm
nut envelope at assumed1.24 g/cm³. Nut bore is not deducted; joining is excluded.
These are calculated comparators, not weighed parts or identical sections.
With **.2-N payload**, total gravity is.251/.338 N and moving mass25.57/34.44 g
(printed/metal). Payload is illustrative, not surveyed miniature loading.
Screw mass remains separate. Both use64-mm thread,S50/N30.

Reuse root1.4/OD3.2 mm,E1000 MPa, screw density1400 kg/m³ and51 nut positions over
S50. Nut load/support acts at its midpoint7–57 mm, leaving the full overhang.
Base translation is fixed; spring cases use10 Nmm/rad base slope stiffness.
The table gives **minimum0.8×linear natural frequency expressed as rpm**:

|Nut support, .2-N payload|Printed body|Aluminium body|
|---|---:|---:|
|Ideal point restraint, simple base|991|991|
|.1 N/mm spring, zero lateral body lump|630|620|
|.1 N/mm spring, full translating mass lump|463|395|
|1 N/mm spring, full translating mass lump|832|815|
|No nut restraint, fixed base|static instability|static instability|

Zero/full lateral mass at the nut are allocation scenarios, not bounds on real
long-column dynamics; distributed rotation, unilateral contacts and frame modes
are omitted. Soft/full-lump minima occur18/20 mm into travel. Ideal support
suppresses lump translation and leaves the screw overhang dominant. Without
payload/nut restraint, minima are686/167 rpm; metal's small static margin is not
qualification. The OD-cylinder screw is.721 g (.0071 N), whose distributed gravity
is omitted from geometric stiffness; defects/creep also remain absent.

E-277's helix-corrected thread-only force triangle gives raising torque at
assumedμ=.3 and .2-N payload of **.240/.323 Nmm** (30° included profile) or
**.286/.385 Nmm** (90°), printed/aluminium respectively:34.7% more for metal.
An added.1-N upward guide-drag scenario is included in the executable output;
collar drag, preload, acceleration and motor torque-speed capability are not.
The friction-only holding thresholds stayμ=.403/.305 for30°/90° because load
cancels in this model. More weight raises torque magnitude, not that threshold;
negative calculated lowering torque atμ=.3 means this ideal thread would need
braking. It neither refutes Sander's observed holding pair nor qualifies this
changed pair. Friction, support and moving power-loss arrest remain unmeasured.

**Decision:** mass alone does not reject stock, but its savings do not close
support or feeding. Before further tooling include total load and guide-to-screw
coupling; do not add resident bearings or tune fits from assumed spring values.
The earlier parts/cost ledger and conditional gameplay schedules remain unchanged;
no replacement rated speed, ~30-s gameplay pass or physical isolation follows.
No new print or purchase; E-281 remains optional/unperformed.

Checks recover E-277's torque anchor and independent force-triangle form, force
scaling and holding sign, stock mass conservation, Euler SI/N-mm equivalence,
nonincreasing frequency with added load/mass, and40→80-element changes below
1.75×10⁻⁶ in three checked loaded soft-support positions. Numerical convergence
is much smaller than the uncalibrated model uncertainty. Self-review only.
