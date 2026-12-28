# Magnet polarity tool

A double-ended wand that picks up disc magnets a known way round, so every magnet goes into its pocket with the right pole showing. Class: `PolarityTool`, with `"north"` and `"south"` joints at the tips. Build it with `p3d polarity-tool [--magnet-d 6] [--magnet-t 2] [--skin 1]`.

- **Magnets:** two 6×2 mm discs, one glued into a slot behind each tip. **Both have north toward the arrow head.** The N tip (pointed end) shows north; the S tip (square end) shows south.
- **Tips:** a 0.5 mm nib, 5.4 mm wide, seats 6, 8 and 10 mm magnets slightly below the pocket rim.
- **Hold:** 1.5 mm of plastic (`skin` 1.0 + nib 0.5) separates the tool's magnet from the one it picks up. A larger `--skin` holds less.
- **Fits** (from the tolerances file): the slots use `vertical_hole/glue`, not confirmed yet, so the default is 0.15 per side.
- **Print orientation:** flat, letters up, as modelled. No supports.
- **Status:** printed once. It floats with two 6×2 mm magnets dry-fitted in the slots. At 0.15 per side the magnets go in and out easily by hand before gluing. Glued 2026-12-28; the glued hold is still being tested, and the string method is untested.

## Find north with a string or a bowl of water, before gluing

A magnet that hangs or floats freely turns until its north pole points to geographic north. The whole tool does the same, so it can check itself.

1. Work out which way north is from a map or the sun. If you use a compass or phone, do it before the magnets come out, because they throw it off.
2. Take two magnets from the same stack without flipping either one. Mark the same face on both with a marker.
3. Drop one into each slot, dry. Both marked faces point the same way, **toward the arrow head**. Hold them in with tape.
4. Let the tool turn freely, well away from steel, speakers and other magnets. Either way works:
   - **String:** tie a long, thin thread through the centre hole so the tool hangs level.
   - **Water:** float the tool in a bowl that isn't steel, wide enough that it never touches the sides. If it sinks, set it on a piece of foam.
5. Let it settle. Turn it away by hand and let it settle again: it must come back to the same direction. If it doesn't, the thread is twisting it (use a longer or thinner one) or it is touching the bowl.
6. Read the arrow:
   - **Points north:** the marked faces are north. The magnets are the right way round.
   - **Points south:** the marked faces are south. Flip **both** magnets and repeat the test.
   - **Settles nowhere in particular:** the two magnets probably oppose each other. Flip **one** and repeat the test.
7. If you used water, dry the tool, slots and magnets. Glue the magnets without turning them. Let the glue cure fully before the tool touches another magnet, or the pull can drag them out.

## Use

Touch a tip to a loose magnet, press the magnet into its pocket, then slide the tool off sideways. The face that was against the tool is the one left showing:

| Tool end | Face showing once placed |
|---|---|
| N (arrow head) | south |
| S (square) | north |

For two parts that must attract, place one side's magnets with the N end and the other side's with the S end.

Keep loose magnets away from children: swallowing them is dangerous.

## Prior art (checked 2026-12-27)

| Source | What | Verdict |
|---|---|---|
| build123d, `bd_warehouse` | web search found no magnet tool or inserter | nothing to use or wrap |
| MakerWorld [200833](https://makerworld.com/en/models/200833), [738388](https://makerworld.com/models/738388), [1299575](https://makerworld.com/models/1299575), Printables [595230](https://www.printables.com/model/595230-gridfinity-friction-fit-magnet-jig-palm-handle-rem) | Gridfinity magnet insertion tools and jigs | Same idea. Read as search results only; files and licenses not checked, nothing ported or vendored. |
| [Magnets in 3D prints](https://elektronicavoorjou.nl/en/blog/magnets-in-3d-prints) | advises staying under 1.5 mm of plastic for a strong hold | We want a light hold, so 1.5 mm is deliberate. |

We wrote our own because the hang-test hole and true N/S marking are the point of the tool, and the geometry is simple.
