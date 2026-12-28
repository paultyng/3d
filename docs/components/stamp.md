# Stamp slug

Round stamp plate (5 mm) with the dovetail channel in its back and an optional raised design (1.5 mm, 8° draft).

- Give the design as it should **read in the clay**; `plate()` mirrors it for you.
- From SVG, use `design_from_svg(path, height=...)`. Shapes must be filled: convert strokes to paths first.
- Blank slugs (`p3d slug`) can also be decorated in Bambu Studio: right-click the top face → Add part → Text or SVG. Mirror it.
- Print face-up. There's a +Y tick on the edge for orientation.

## Prior art (checked 2026-12-19)

| Source | What | Verdict |
|---|---|---|
| MakerWorld modular / interchangeable clay stamps (e.g. [model 2439280](https://makerworld.com/en/models/2439280)) | a handle with a sliding dovetail rail and plates that slide on; handle printed upright, plates face-up | **Same concept**, which validates the dovetail approach. Reference only; nothing to vendor. |
| Threaded stamp handles (`bd_warehouse.Thread` could generate them) | screw-on heads | Rejected: a thread doesn't hold the orientation of the art (no +Y), and thread fit is fiddly to tune. |
| Bayonet / twist-lock stamps | quarter-turn lock with a fit clearance setting | Possible alternative for the handle. Not needed while the dovetail works. |
| Parametric text stamps | relief 0.8–3 mm; an optional raised **rim** acting as a depth stop | Our relief of 1.5 mm is in range. **Tweak:** add an optional rim height to `StampSlug` for even-depth medallions. |
| Draft angle | no published guidance found | Our 8° is our own choice; keep it until impressions say otherwise. |

## Standard sizes

`SIZES` in `p3d.stamp_slug`: xs 18, s 20, m 25, l 30, xl 40 mm. 18 mm is the smallest that keeps the channel walls printable. All of them fit the stamp case (slots take up to 50 mm).

```sh
uv run p3d slug --size m      # one 25 mm blank
uv run p3d slugs              # all five on one plate
```
