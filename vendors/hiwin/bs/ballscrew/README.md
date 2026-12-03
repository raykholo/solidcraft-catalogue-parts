# HIWIN FSW ballscrews

Screw shaft with a flanged single nut, using the FSW standard-product tables:
104 ground rows (printed pp.58-60) and 41 rolled rows (p.158). The sole source is
HIWIN's Ballscrews catalogue S99TE22-2009, linked in sources.toml. PDF page =
printed page + 4 for every cited page; nomenclature p.39 is PDF page 43.

Example: `1R16-5B1-FSW-300-300-0.018` selects the ground table. Pass the build
option `rolled=True` to select the rolled table; codes.txt represents this as a
trailing `rolled` flag. The manufacturing process is not encoded in the vendor
model number and is never inferred from deviation. In the parametric resolver,
the same trailing word adapts that build option; it is not part of the vendor code.

The p.39 nomenclature supplies single start, right hand, diameter, lead/turns,
FSW, thread length, total length and lead deviation. Only equal thread and total
lengths are accepted. Stock machined assemblies, other starts/hands, preload
prefixes, stainless/hollow shafts, optional modules and other nut families are
rejected with messages. Length must contain the complete nut. Requested lengths
and deviations are configuration inputs, not certified production availability;
maximum lengths depend on accuracy and require manufacturer confirmation.

The shaft runs along Z from zero to its requested length. The nut is centered
for illustration. Flange F and T, pilot D over S after the flange, barrel at
D-0.1 through the remaining L, and six X holes with Y counterbores of depth Z
on BCD E are modelled. Hole angles are 30,90,150,210,270,330 degrees, as drawn.
The pilot uses nominal D (g6 tolerance is not simulated). The barrel uses the
upper printed limit; its lower limit is D-0.3. Data rows also retain the published
ball, circuit, load, stiffness and shaft pitch/root values where supplied.
Those performance figures and omitted raceways are not geometric guarantees.

Not guaranteed: centered nut position and nominal nut bore (appearance,
approximate); ball tracks, return tubes, balls, wipers, chamfers and lubrication
port are omitted; no manufacturing tolerances, lead-error or load simulation.
No end machining is inferred. The full list is in generator.toml.

The Python and parametric forms share geometry command construction but resolve
ordering codes independently. The parametric package contains sourced tables,
Rhai validation and a configuration-model builder. ci.sh builds its native model
and runs the unchanged shared faithfulness harness, including rolled fixtures.
No host check or preview has been claimed yet; see LANE-TESTS.md. Publication,
package export and index inclusion must wait for actual Checked evidence.
