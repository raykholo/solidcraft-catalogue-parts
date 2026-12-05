# MISUMI Economy spur gears

Modules 1.0, 1.5, 2.0 and 2.5, pressure angle 20 degrees. Tables cover every published tooth count, width, shape, straight bore and keyed bore range on catalogue pages 752–759 (printed 08-019–08-026). The ordering format is TYPEMODULE-TEETH-B-SHAPE-BORE, with N on keyed bores. Material and surface variants follow each module's type table. Unsupported combinations raise an explicit message.

The root blank and sampled standard involute flanks use the printed pitch, tip and root diameters. Half tooth thickness at the pitch circle is pi/(2*teeth); flank roll is t-atan(t). No vendor CAD or third-party gear geometry was used. There is no documented native gear feature in this repository's SolidCraft command inventory, so native sketches are extruded. Shape K retains the printed hub extension, like B, with a larger hub beneath the tooth end.

Not guaranteed: below-base root transitions, cutter fillets, sampled flank and tip chords, keyway width and depth, chamfers and finish appearance. These are appearance, approximate. Keyway dimensions are absent from these supplied pages. Screws are omitted. PH8 bores are drawn nominal; accuracy grades, load ratings and heat treatment are not simulated.

The parametric model uses the same flank construction with expression-driven teeth, module, root/tip diameters, pressure angle, bore and widths. Suppression controls teeth above the selected count, hub, keyway and coarse tap alternatives. The independent Rhai resolver reads copied catalogue tables. CI must prove geometry, configured rebuilds and refusals with the unchanged parametric verdict.

Draft: no SolidCraft check or preview result is claimed. See LANE-TESTS.md at the repository root.
