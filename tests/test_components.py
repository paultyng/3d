import pytest
from build123d import Box, BuildPart, Locations, Pos

from p3d import STANDARD, DovetailChannel, DovetailRail, PolarityTool, StampHandle, StampSlug
from p3d import dovetail as dt
from p3d.export import flipped


def test_rail_volume_unchanged():
    assert DovetailRail().volume == pytest.approx(258.635, abs=1e-3)


def test_slug_and_handle_volumes_unchanged():
    assert StampSlug(clearance=0.15, diameter=25).volume == pytest.approx(2100.637, abs=1e-2)
    assert StampHandle("knob").volume == pytest.approx(11212.020, abs=1e-2)


def test_algebra_mode_channel_subtract():
    blk = Pos(0, 0, 2.5) * Box(18, 18, 5) - DovetailChannel(0.15, -11)
    assert blk.is_valid and blk.volume < 18 * 18 * 5


def test_builder_mode_channel_defaults_to_subtract():
    with BuildPart() as bp:
        Box(18, 18, 5)
        with Locations((0, 0, -2.5)):
            DovetailChannel(0.15, -11)
    assert bp.part.volume < 18 * 18 * 5


def test_joint_seats_handle_on_slug():
    slug = StampSlug(clearance=0.15, diameter=25)
    h = StampHandle("knob")
    slug.joints["dovetail"].attach(h.joints["dovetail"])
    bb = h.bounding_box()
    # handle body sits on the back side (-Z), rail reaches up into the channel
    assert bb.min.Z < -30 and bb.max.Z == pytest.approx(STANDARD.depth, abs=1e-3)
    assert (slug & h).volume < 1e-3          # nominal rail in a clear channel: no overlap


@pytest.mark.parametrize("p", [DovetailRail(), StampSlug(diameter=25), flipped(StampHandle("thumb"))])
def test_single_valid_solid(p):
    assert p.is_valid and len(p.solids()) == 1




def test_tolerances_lookup():
    from p3d import tolerances
    fits = tolerances.load()
    assert fits.component("dovetail.channel") == pytest.approx(0.03)
    with pytest.warns(UserWarning):
        assert fits.clear("vertical_hole", "press", default=0.05) == 0.05


def test_fit_matrix_parts_valid():
    from p3d.fit import fit_matrix
    for _, p in fit_matrix():
        assert p.is_valid and len(p.solids()) == 1


def test_stamp_case_lid_seats_without_overlap():
    from p3d.stamp_case import StampCaseBox, StampCaseLid
    b, l = StampCaseBox(), StampCaseLid()
    assert b.is_valid and l.is_valid and len(b.solids()) == 1 and len(l.solids()) == 1
    b.joints["lid"].attach(l.joints["lid"])
    assert (b & l).volume < 1e-6


@pytest.mark.parametrize("d,t,skin", [(6, 2, 1.0), (6, 2, 2.4), (8, 2, 1.0), (10, 3, 1.0)])
def test_polarity_tool_holds_a_magnet_behind_each_tip(d, t, skin):
    from build123d import Cylinder
    from p3d.polarity_tool import NIB_H, REACH
    tool = PolarityTool(d, t, skin)
    assert tool.is_valid and len(tool.solids()) == 1
    for joint in ("north", "south"):
        tip = tool.joints[joint].location
        at = lambda depth, h: tip * Pos(0, 0, -depth - h / 2) * Cylinder(d / 2, h)
        assert (tool & at(NIB_H + skin, t)).volume < 1e-6             # magnet fits
        skin_disc = at(NIB_H, skin)
        assert (tool & skin_disc).volume == pytest.approx(skin_disc.volume, rel=1e-6)
    assert tool.joints["north"].location.position.X == REACH


def test_polarity_tool_hangs_level_and_keeps_its_volume():
    from build123d import Cylinder
    from p3d.polarity_tool import THICK, THREAD_D
    tool = PolarityTool()
    hole = Pos(tool.center().X, 0, THICK / 2) * Cylinder(THREAD_D / 2 - 0.02, THICK)
    assert (tool & hole).volume < 1e-6
    assert tool.volume == pytest.approx(8888.7, rel=2e-3)             # letters vary with the font


@pytest.mark.parametrize("name", ["xs", "s", "m", "l", "xl"])
def test_slug_presets(name):
    from p3d.stamp_slug import SIZES
    p = StampSlug(diameter=SIZES[name])
    assert p.is_valid and len(p.solids()) == 1
    assert p.bounding_box().size.X == pytest.approx(SIZES[name], abs=0.01)
