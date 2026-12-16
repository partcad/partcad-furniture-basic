"""The desk, tested through PartCAD: what it is built of, and above all the supports a big top gets.

Run from the root of a checkout, with PartCAD installed:

    PC_DEVEL_INDEX=true pytest -v tests

Every desk is the package in 'workspace/' as it is on disk; what it is made of -
the lumber, the woods, the stores - comes from //pub, PartCAD's index, as the
package's 'partcad.yaml' says. Until the index's 'main' pins the packages this
desk is written against, read its 'devel' ('PC_DEVEL_INDEX=true'). PartCAD never
refreshes a copy of the index it downloaded before: if one is on this machine,
run 'pc update' in 'workspace/' first, or these tests check the desk against
whatever that copy pinned.

What a desk is made of is found without building it (instantiating an assembly
renders its ASSY file and places every link through its ports); the gaps between
its supports are measured on the parts' bounding boxes, which builds them once.
"""

import asyncio
import itertools
import pathlib

import partcad as pc
import pytest
from packaging.version import Version

ROOT = pathlib.Path(__file__).resolve().parents[1] / "workspace"
PACKAGE = "//pub/furniture/workspace/basic"
DESK = PACKAGE + ":imperial-desk-1"

INCH = 25.4
# A 2x6 on edge: how thick it is, which is how far apart two touching supports' faces are.
BEAM = 1.5
# How far every other row of rails is moved along, so that a rail's screws miss the rail behind.
STAGGER = 2 * BEAM
# What 'max_span' and 'max_gap' default to: 6 ft and 3-1/2 ft.
MAX_SPAN = 72.0
MAX_GAP = 42.0
# Inches: PartCAD places in millimetres, and 25.4 is not exact in binary.
TOLERANCE = 1e-3

WOOD = "//pub/std/manufacturing/material/wood:"
FRAMING = WOOD + "douglas-fir-larch"
PANEL = WOOD + "southern-yellow-pine-plywood"


def _rendered_as() -> str:
    """The PartCAD version 'partcad.yaml' is rendered with: 'partcad_version_at_least()' asks this."""
    try:
        from partcad_utils.source_version import compatibility_version
    except ImportError:  # a PartCAD older than the one that counts a changed checkout as the next release
        return pc.__version__
    return compatibility_version(pc.__version__)


RENDERED_AS = Version(_rendered_as())
# The releases the package declares each feature from (see the top of 'partcad.yaml').
SUPPORTS = Version("0.10.43")  # the woods, 'max_span' and 'max_gap', and the supports they decide
STAGES = Version("0.10.100")  # 'manufacturing: skip', and a stock's '%...%' source

needs_supports = pytest.mark.skipif(
    RENDERED_AS < SUPPORTS,
    reason="this PartCAD (%s) is older than %s, which the desk's supports are declared from" % (RENDERED_AS, SUPPORTS),
)
needs_stages = pytest.mark.skipif(
    RENDERED_AS < STAGES,
    reason="this PartCAD (%s) is older than %s, which has 'manufacturing: skip'" % (RENDERED_AS, STAGES),
)


@pytest.fixture(scope="session")
def ctx():
    return pc.Context(str(ROOT))


def _instance(name: str, **params) -> str:
    if not params:
        return name
    return name + ";" + ",".join("%s=%s" % (key, params[key]) for key in sorted(params))


def _desk(ctx, **params):
    """The desk built with 'params', instantiated: its links placed, nothing built."""

    async def instantiate():
        assembly = await ctx.get_assembly_async(_instance(DESK, **params))
        await assembly.do_instantiate()
        return assembly

    return asyncio.run(instantiate())


def _is_screw(name: str) -> bool:
    """A screw is linked under a name of the piece it holds ('rail-1-front-screw-1'): it is no support."""
    return "-screw-" in name


def _links(ctx, **params) -> list:
    """The names the desk's pieces are linked under, its screws left out."""
    return [child.name for child in _desk(ctx, **params).children if not _is_screw(child.name)]


def _rails(links) -> list:
    return [name for name in links if name.startswith("rail")]


def _middle_aprons(links) -> list:
    return [name for name in links if name.startswith("middle-apron")]


#
# Where everything is: every part's box in the desk's frame, in inches
#


def _matrix(location):
    """A 3x4 matrix of an OCP or build123d location."""
    wrapped = getattr(location, "wrapped", location)
    transformation = wrapped.Transformation() if hasattr(wrapped, "Transformation") else wrapped
    return [[transformation.Value(row, column) for column in range(1, 5)] for row in range(1, 4)]


def _compose(a, b):
    out = []
    for row in range(3):
        out.append(
            [sum(a[row][k] * b[k][column] for k in range(3)) + (a[row][3] if column == 3 else 0) for column in range(4)]
        )
    return out


def _apply(m, point):
    return [sum(m[row][k] * point[k] for k in range(3)) + m[row][3] for row in range(3)]


_IDENTITY = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]


class Box:
    """Where a part is: its extent along X, Y and Z, in inches."""

    def __init__(self, low, high):
        self.low = low
        self.high = high

    def __repr__(self):
        return "Box(x %.3f..%.3f, y %.3f..%.3f, z %.3f..%.3f)" % (
            self.low[0],
            self.high[0],
            self.low[1],
            self.high[1],
            self.low[2],
            self.high[2],
        )


def _boxes(ctx, **params) -> dict:
    """Every part of the desk by its link path ('left-side/apron'), as a Box in the desk's frame."""

    async def walk(assembly, m, prefix, found):
        await assembly.do_instantiate()
        for child in assembly.children:
            name = child.name or getattr(child.item, "name", "?")
            placed = _compose(m, _matrix(child.location))
            item = child.item
            if getattr(item, "kind", "") in ("assembly", "scene") or hasattr(item, "children"):
                await walk(item, placed, prefix + name + "/", found)
                continue
            if _is_screw(name):
                continue
            box = await item.get_bounding_box_async(ctx)
            corners = [_apply(placed, corner) for corner in itertools.product(*zip(box[:3], box[3:]))]
            found[prefix + name] = Box(
                [min(corner[axis] for corner in corners) / INCH for axis in range(3)],
                [max(corner[axis] for corner in corners) / INCH for axis in range(3)],
            )

    async def all_boxes():
        assembly = await ctx.get_assembly_async(_instance(DESK, **params))
        found = {}
        await walk(assembly, _IDENTITY, "", found)
        return found

    return asyncio.run(all_boxes())


def _long_aprons(boxes) -> list:
    """The supports running along the desk (X), front to back: the front apron, any middle ones, the back one."""
    names = ["front-apron", "back-apron"] + _middle_aprons(boxes)
    return sorted((boxes[name] for name in names), key=lambda box: box.low[1])


def _rows(boxes) -> list:
    """Each row between two neighbouring long aprons: (front, back, its supports running across it, left to right).

    The supports running across the desk (Y) are the side aprons, which run the
    whole depth between the legs, and the rails of the row, which run from one
    long apron to the next.
    """
    sides = [boxes["left-side/apron"], boxes["right-side/apron"]]
    rails = [boxes[name] for name in _rails(boxes)]
    rows = []
    aprons = _long_aprons(boxes)
    for front, back in zip(aprons, aprons[1:]):
        within = [
            rail
            for rail in rails
            if rail.low[1] >= front.high[1] - TOLERANCE and rail.high[1] <= back.low[1] + TOLERANCE
        ]
        rows.append((front, back, sorted(sides + within, key=lambda box: box.low[0])))
    return rows


def _gaps(boxes) -> list:
    """Every clear gap the top spans between two parallel supports, in inches."""
    aprons = _long_aprons(boxes)
    gaps = [back.low[1] - front.high[1] for front, back in zip(aprons, aprons[1:])]
    for _front, _back, across in _rows(boxes):
        gaps += [right.low[0] - left.high[0] for left, right in zip(across, across[1:])]
    return gaps


#
# The desk a span of 6 ft between the legs or less is: four aprons and nothing more
#


@needs_supports
def test_the_desk_says_how_long_a_span_its_aprons_carry_and_how_wide_a_gap_it_leaves(ctx):
    """The two limits are parameters of the desk, at 6 ft and 3-1/2 ft, declared from the release that has the supports."""
    config = ctx.get_project(PACKAGE).config_obj["assemblies"]["imperial-desk-1"]
    parameters = config["parameters"]

    assert parameters["max_span"]["default"] == MAX_SPAN
    assert parameters["max_gap"]["default"] == MAX_GAP


@pytest.mark.parametrize(
    "length, width",
    [
        (72, 36),  # the default desk
        (83, 36),  # 72 in. between the legs: exactly 6 ft, which is not longer
        (72, 48),  # a full sheet's depth: 37 in. between the legs
    ],
)
def test_a_desk_no_span_of_which_is_longer_than_6_ft_between_its_legs_gets_no_more_supports(ctx, length, width):
    links = _links(ctx, length=length, width=width)

    assert _rails(links) == []
    assert _middle_aprons(links) == []
    assert {"left-side", "right-side", "front-apron", "back-apron", "top"} <= set(links)


#
# A long top: rails from the front apron to the back one
#


@needs_supports
@pytest.mark.parametrize(
    "length, rails",
    [
        (84, 1),  # 73 in. between the legs: one rail leaves two gaps of 37-3/4 in.
        (90, 1),  # 79 in.: two gaps of 40-3/4 in.
        (96, 2),  # 85 in.: one rail would leave 43-3/4 in., so two, leaving 28-2/3 in.
    ],
)
def test_a_long_top_gets_as_few_rails_as_keep_every_gap_under_3_and_a_half_ft(ctx, length, rails):
    links = _links(ctx, length=length, width=36)

    assert len(_rails(links)) == rails
    # Rails alone: the front and back aprons are 29 in. apart, well under the limit.
    assert _middle_aprons(links) == []
    # Between the front apron and the back one, there being no others.
    assert sorted(_rails(links)) == ["rail-%d" % k for k in range(1, rails + 1)]


@needs_supports
def test_a_long_top_a_full_sheet_deep_gets_rails_and_no_long_aprons(ctx):
    """48 in. deep, the front and back aprons are 41 in. apart: under 3-1/2 ft, so no long apron between them."""
    links = _links(ctx, length=96, width=48)

    assert len(_rails(links)) == 2
    assert _middle_aprons(links) == []


#
# A deep top: long aprons from one end frame to the other, and rails between them
#


@needs_supports
def test_a_top_deep_between_its_legs_gets_long_aprons_between_its_ends(ctx):
    """36 x 96 in.: 85 in. front to back between the legs, so two more long aprons, and the ends are close enough for no rail."""
    links = _links(ctx, length=36, width=96)

    assert sorted(_middle_aprons(links)) == ["middle-apron-1", "middle-apron-2"]
    assert _rails(links) == []


@needs_supports
def test_a_long_and_wide_top_gets_long_aprons_and_a_row_of_rails_between_each_pair(ctx):
    """96 x 60 in.: one more long apron splits the depth in two, and each half gets its own two rails."""
    links = _links(ctx, length=96, width=60)

    assert _middle_aprons(links) == ["middle-apron-1"]
    assert sorted(_rails(links)) == ["rail-1-1", "rail-1-2", "rail-2-1", "rail-2-2"]


@needs_supports
def test_a_tighter_gap_frames_a_full_sheet_top_with_more_of_both(ctx):
    """96 x 48 in. with gaps under 2 ft: one more long apron, and four rails in each of the two rows."""
    links = _links(ctx, length=96, width=48, max_gap=24)

    assert _middle_aprons(links) == ["middle-apron-1"]
    assert len(_rails(links)) == 8


@needs_supports
def test_long_aprons_that_leave_every_gap_under_the_limit_on_their_own_get_no_rails(ctx):
    """46 x 48 in., 'max_span' 2 ft and 'max_gap' 40 in.: one long apron, and the 39 in. between the end frames needs no rail.

    The 3 in. every other row of rails is moved along is no part of a row that
    has none, so it is not added to the gap a desk with no rails leaves.
    """
    links = _links(ctx, length=46, width=48, max_span=24, max_gap=40)

    assert _middle_aprons(links) == ["middle-apron-1"]
    assert _rails(links) == []


@needs_supports
def test_rails_too_short_for_the_screws_in_their_ends_are_refused(ctx):
    """84 x 24 in. with gaps under 1 ft: rails 7-3/4 in. long, which two 4-1/2 in. screws driven from either end would meet inside."""
    with pytest.raises(Exception, match="imperial_desk_1_max_gap_must_leave_rails_at_least_9_in_long"):
        _links(ctx, length=84, width=24, max_gap=12)


#
# Where the supports are: every gap under the limit, every rail between two long aprons
#

SUPPORTED = [
    pytest.param({"length": 84, "width": 36}, id="84x36"),
    pytest.param({"length": 96, "width": 36}, id="96x36"),
    pytest.param({"length": 96, "width": 48}, id="96x48"),
    pytest.param({"length": 36, "width": 96}, id="36x96"),
    pytest.param({"length": 96, "width": 60}, id="96x60"),
    pytest.param({"length": 96, "width": 48, "max_gap": 24}, id="96x48-gap24"),
]


@needs_supports
@pytest.mark.parametrize("params", SUPPORTED)
def test_every_gap_the_top_spans_between_two_parallel_supports_is_under_max_gap(ctx, params):
    boxes = _boxes(ctx, **params)
    gaps = _gaps(boxes)

    assert gaps, boxes
    limit = params.get("max_gap", MAX_GAP)
    assert max(gaps) < limit, (gaps, boxes)
    # And no support overlaps the one beside it.
    assert min(gaps) > 0, (gaps, boxes)


@needs_supports
@pytest.mark.parametrize("params", SUPPORTED)
def test_every_rail_runs_from_one_long_apron_to_the_next_flush_with_their_tops(ctx, params):
    boxes = _boxes(ctx, **params)
    tops = {round(box.high[2], 3) for name, box in boxes.items() if "apron" in name or name.startswith("rail")}

    # Every apron and every rail is flush with the others, under the top.
    assert len(tops) == 1, tops
    assert boxes["top"].low[2] == pytest.approx(tops.pop(), abs=TOLERANCE)
    for front, back, across in _rows(boxes):
        for rail in across[1:-1]:  # the side aprons at either end are not rails
            assert rail.low[1] == pytest.approx(front.high[1], abs=TOLERANCE), (rail, front)
            assert rail.high[1] == pytest.approx(back.low[1], abs=TOLERANCE), (rail, back)
            assert rail.high[0] - rail.low[0] == pytest.approx(BEAM, abs=TOLERANCE), rail


@needs_supports
def test_every_other_row_of_rails_is_moved_along_so_their_screws_miss_each_other(ctx):
    boxes = _boxes(ctx, length=96, width=48, max_gap=24)
    rows = [[rail.low[0] for rail in across[1:-1]] for _front, _back, across in _rows(boxes)]

    assert len(rows) == 2
    assert len(rows[0]) == len(rows[1]) == 4
    for first, second in zip(*rows):
        assert second - first == pytest.approx(STAGGER, abs=TOLERANCE)


#
# What the desk is made of
#


def _final(ctx, name: str) -> dict:
    return ctx.get_part(name).get_final_config()


def _material(config: dict):
    declared = (config.get("parameters") or {}).get("material")
    if isinstance(declared, dict):
        return declared.get("value", declared.get("default"))
    return (config.get("with") or {}).get("material")


@needs_supports
@pytest.mark.parametrize(
    "part, wood",
    [
        ("leg", FRAMING),
        ("side-apron", FRAMING),
        ("long-apron", FRAMING),
        ("rail", FRAMING),
        ("top", PANEL),
    ],
)
def test_the_frame_is_douglas_fir_larch_and_the_top_southern_yellow_pine_plywood(ctx, part, wood):
    assert _material(_final(ctx, PACKAGE + ":" + part)) == wood


@needs_stages
@pytest.mark.parametrize(
    "part, size",
    [
        ("leg", "lumber/4x4x8"),
        ("rail", "lumber/2x6x8"),
    ],
)
def test_a_component_asked_for_in_another_wood_is_cut_from_stock_of_that_wood(ctx, part, size):
    from partcad.part_config_manufacturing import PartConfigManufacturing

    config = _final(ctx, _instance(PACKAGE + ":" + part, material=WOOD + "hem-fir"))

    assert _material(config) == WOOD + "hem-fir"
    assert PartConfigManufacturing(config).source == (
        "//pub/std/imperial/dimensional-lumber/stock:%s;material=%shem-fir" % (size, WOOD)
    )


#
# The top: ripped to its width, then cut to its length, each stage skipped where it would take nothing off
#


def _skipped(ctx, name: str) -> bool:
    from partcad.part_config_manufacturing import SKIPPED_MARK

    return bool(ctx.get_part(name).config.get(SKIPPED_MARK))


@needs_stages
def test_a_top_smaller_than_the_sheet_both_ways_is_cut_from_a_strip_ripped_to_its_width(ctx):
    from partcad.part_config_manufacturing import PartConfigManufacturing

    top = _instance(PACKAGE + ":top", length=72, width=36)

    assert not _skipped(ctx, top)
    assert PartConfigManufacturing(_final(ctx, top)).source == ":top-strip;width=36,material=" + PANEL


@needs_stages
def test_a_top_as_long_as_the_sheet_is_the_ripped_strip(ctx):
    top = _instance(PACKAGE + ":top", length=96, width=36)

    assert _skipped(ctx, top)
    # What it is made from is the strip's own making: the sheet, ripped.
    assert ctx.get_part(top).config["source"] == _instance(PACKAGE + ":top-strip", material=PANEL, width=36)


@needs_stages
def test_a_strip_as_wide_as_the_sheet_is_the_sheet(ctx):
    strip = _instance(PACKAGE + ":top-strip", width=48)

    assert _skipped(ctx, strip)
    assert (
        ctx.get_part(strip).config["source"]
        == "//pub/std/imperial/dimensional-lumber/stock:plywood/3-4x4x8;material=" + PANEL
    )
