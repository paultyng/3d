"""p3d: reusable parametric 3D-printing components for build123d.

Components are ordinary build123d custom objects (``BasePartObject`` subclasses): they work
in algebra mode and inside ``BuildPart``, accept ``rotation``/``align``/``mode``, and carry
named joints for assembly. Lower-level functions returning ``Solid`` sit alongside them.

Conventions: mm; Z up; parts are modelled in their use frame with the origin at the mating
face. Print orientation and plate layout are done at export time (``p3d.export``).
Clearances are arguments; measured values live in ``tolerances/*.yaml`` (``p3d.tolerances``).
"""
from p3d.dovetail import STANDARD, Dovetail, DovetailChannel, DovetailRail
from p3d.polarity_tool import PolarityTool
from p3d.stamp_handle import StampHandle
from p3d.stamp_slug import StampSlug

__all__ = ["Dovetail", "STANDARD", "DovetailRail", "DovetailChannel", "StampSlug", "StampHandle",
           "PolarityTool"]
