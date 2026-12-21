# //pub/furniture/workspace/basic

Basic furniture for low demand workspace environments

Furniture made of dimensional lumber and plywood from The Home Depot or
Lowe's, cut to size with a saw and nothing else.

Every component is an instance of the standard size it is
(`//pub/std/imperial/dimensional-lumber`), and names the size it is cut
from (`//pub/std/imperial/dimensional-lumber/stock`) as its stock, with
where the saw cuts it. `pc qual test` checks that cutting that size there leaves
exactly the component. The size is nobody's product: both stores, which
this package lists as its suppliers, publish an alias of it with their own
SKU, and the lumber is bought from whichever store is asked, as that
store's SKU. The screws are Home Depot's, and Lowe's sells the same ones.
(This is PartCAD 0.10.8 and later. An older PartCAD cuts the desk from
Home Depot's products and buys it there.)

Every component is made of a wood, too
(`//pub/std/manufacturing/material/wood`): the legs and the aprons of
Douglas fir-larch, and the top of southern yellow pine plywood. That is
the colour they are drawn in, what they weigh - 41 kg for the desk, before
its screws - and which wood the stock is: the stores say which wood each of
their products is, so a component is cut from an 8 ft. 4x4 *of Douglas
fir-larch*, and is bought where that is sold. Both stores sell all three.
(PartCAD 0.10.43 and later.) A component asked for in another wood - a leg
of hem-fir - is cut from stock of that wood (PartCAD 0.10.100 and later).

### Bigger desks

Where either span between the legs is longer than 6 ft (`max_span`), the
top gets more of the same 2x6 under it - as few as keep every clear gap
between two parallel supports under 3-1/2 ft (`max_gap`), both ways:
rails from the front apron to the back one, and, on a top too deep for
that, more long aprons from one end frame to the other, with the rails
between them, every other row moved along 3 in so that each rail's
screws can be driven. A desk 84 in. long gets one rail and one 96 in.
long two. (A top more than 48 in. deep is cut from no 4x8 sheet; the
desk still says how it would be framed.) (PartCAD 0.10.43 and later.)

The top is ripped from the sheet to its width and then cut to its length,
and a top as wide or as long as the sheet is not: 48 in. deep it is cut
from the sheet itself, 96 in. long it is the ripped strip, and 96 by 48 it
is the sheet (`manufacturing: skip`, PartCAD 0.10.100 and later).

### Does it hold together?

`imperial-desk-1/loaded` asks a physics engine (MuJoCo, through
`//pub/feature/simulate/mujoco`) whether the desk stays where it stands
with a 111 kg steel block on the middle of its top. It is asked of the
desk's pieces as a scene, `imperial-desk-1/unfastened` - in an assembly
everything is attached, so the whole desk would be one rigid body - and
without the screws, since no engine models what a screw does. It fails,
as it is expected to: the top and the block stay on the legs, but nothing
holds the aprons, which fall from between the legs to the floor. Each
piece slides at the friction of its wood (`mu`, 0.17 for planed softwood
in EN 1995-2). Its faces say how each was made - planed or crosscut,
sanded or sawn - and which way the grain runs on each, and the wood
catalogue says how each grips along the grain and across it; MuJoCo
applies one friction per piece, and the run names the pieces whose faces
say more.

What that leaves the top to do is asked of it as a stress analysis,
`holds-a-steel-block` under the top's `fea:`: the loads the simulation
measured on the top at its end - the block's weight on its middle, the
four legs under its corners - applied to the top alone, held where the
legs bear (CalculiX, through `//pub/feature/cae/calculix`). It fails too:
without its aprons, a 3/4 in. panel on four legs is stressed to almost
twice what APA allows plywood (7.8 MPa against 4.3), and sags 8 mm.


## Usage
The bill of materials of the desk, with the lumber and the screws it is
made of, is [imperial-desk-1.md](imperial-desk-1.md). The assembly
instructions are [imperial-desk-1.pdf](imperial-desk-1.pdf): the parts to
cut and where to cut them, the two end frames, and the desk put together
from them, each step with the screws that hold it. `pc render` writes it
with the rest (or `pc render -t html -a :imperial-desk-1` for a web page).

```shell
pc inspect :imperial-desk-1
pc inspect -p length=60 -p width=30 -p height=30 :imperial-desk-1
pc inspect -p length=90 :imperial-desk-1                # with a rail under the top
pc inspect -p length=96 -p width=60 :imperial-desk-1   # a long apron, and two rails each side of it
pc qual test -f manufacturability :imperial-desk-1
pc qual test --simulation -S imperial-desk-1/loaded    # fails: see above
pc cae fea -f holds-a-steel-block :top                 # fails: see above
pc supply quote --provider //pub/svc/commerce/homedepot:homedepot :imperial-desk-1
pc supply quote --provider //pub/svc/commerce/lowes:lowes :imperial-desk-1
```

Without `--provider`, each line is bought from the first of the two stores
that has it; `--cheapest` asks both what each line costs and buys it
where it is cheaper.

Asked for through `//pub`, the desk is the one your copy of the index pins.
PartCAD downloads the index once and goes on reading that copy until
`pc update` is run in the package that depends on it, so a copy older than
the extra supports gives a desk without them however long it is. And the
index's `main`, which a released PartCAD reads, pins this package from
before them until PartCAD 0.10.100 is on PyPI; its `devel` pins it now
(`PC_DEVEL_INDEX=true`).

The tests in `tests/` build the desk from a checkout of this repository and
check what it is made of and where its supports go - how many of each, and
that every gap they leave is under `max_gap`. From the root of the
checkout, with PartCAD installed: `PC_DEVEL_INDEX=true pytest -v tests`.


## Assemblies

### imperial-desk-1
<table><tr>
<td valign=top><a href="imperial-desk-1.assy"><img src="././imperial-desk-1.svg" alt="imperial-desk-1" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></a></td>
<td valign=top>A desk: a 3/4 in. plywood top on four 4x4 legs, braced by a 2x6 apron on each side and screwed together, with 2x6 rails under a top more than 6 ft. between the legs. Everything is cut from 8 ft. lumber and a 4x8 sheet, so the top is at most 48 x 96 in. and the desk at most 96 in. high.
</td>
<td valign=top>Parameters:<br/><ul>
<li>length: 72</li>
<li>width: 36</li>
<li>height: 30</li>
<li>max_span: 72</li>
<li>max_gap: 42</li>
</ul>
</td>
</tr></table>

### imperial-desk-1/side
<table><tr>
<td valign=top><a href="imperial-desk-1/side.assy"><img src="././imperial-desk-1/side.svg" alt="imperial-desk-1/side" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></a></td>
<td valign=top>An end of the desk: two legs joined by a side apron, flush with their tops and their outside faces and screwed through the legs. The desk takes two.
</td>
<td valign=top>Parameters:<br/><ul>
<li>leg: 29.28125</li>
<li>apron: 25</li>
</ul>
</td>
</tr></table>

## Scenes

### imperial-desk-1/loaded
<table><tr>
<td valign=top><a href="imperial-desk-1/loaded.assy"><img src="././imperial-desk-1/loaded.svg" alt="imperial-desk-1/loaded" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></a></td>
<td valign=top>The desk's pieces, unfastened, with a 111 kg steel block set on the middle of the top
</td>
<td valign=top>Parameters:<br/><ul>
<li>length: 72</li>
<li>width: 36</li>
<li>height: 30</li>
</ul>
</td>
</tr></table>

### imperial-desk-1/side/unfastened
<table><tr>
<td valign=top><a href="imperial-desk-1/side.assy"><img src="././imperial-desk-1/side/unfastened.svg" alt="imperial-desk-1/side/unfastened" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></a></td>
<td valign=top>An end frame's pieces, where the frame puts them and without its screws</td>
<td valign=top>Parameters:<br/><ul>
<li>leg: 29.28125</li>
<li>apron: 25</li>
</ul>
</td>
</tr></table>

### imperial-desk-1/unfastened
<table><tr>
<td valign=top><a href="imperial-desk-1.assy"><img src="././imperial-desk-1/unfastened.svg" alt="imperial-desk-1/unfastened" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></a></td>
<td valign=top>The desk's pieces, where the desk puts them and without the screws that hold them: each a body of its own, held by nothing but what it rests on
</td>
<td valign=top>Parameters:<br/><ul>
<li>length: 72</li>
<li>width: 36</li>
<li>height: 30</li>
<li>max_span: 72</li>
<li>max_gap: 42</li>
</ul>
</td>
</tr></table>

## Parts

### leg
<table><tr>
<td valign=top><img src="././leg.svg" alt="leg" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>Leg, 4x4 cut to length</td>
<td valign=top>Parameters:<br/><ul>
<li>width: <ul>
<li>1</li><li>2</li><li>3</li><li><b>4</b></li>
<li>5</li><li>6</li><li>8</li><li>10</li><li>12</li></ul>
</li>
<li>height: <ul>
<li>1</li><li>2</li><li>3</li><li><b>4</b></li>
<li>5</li><li>6</li><li>8</li><li>10</li><li>12</li></ul>
</li>
<li>length: 29.28125</li>
<li>tolerance: 1.6</li>
<li>material: <ul>
<li><b>//pub/std/manufacturing/material/wood:douglas-fir-larch</b></li>
<li>//pub/std/manufacturing/material/wood:hem-fir</li><li>//pub/std/manufacturing/material/wood:spruce-pine-fir</li><li>//pub/std/manufacturing/material/wood:southern-yellow-pine</li><li>//pub/std/manufacturing/material/wood:redwood</li><li>//pub/std/manufacturing/material/wood:western-red-cedar</li><li>//pub/std/manufacturing/material/wood:ponderosa-pine</li><li>//pub/std/manufacturing/material/wood:eastern-white-pine</li></ul>
</li>
<li>finishes: True</li>
</ul>
</td>
</tr></table>

### long-apron
<table><tr>
<td valign=top><img src="././long-apron.svg" alt="long-apron" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>Long apron, 2x6 cut to length</td>
<td valign=top>Parameters:<br/><ul>
<li>width: <ul>
<li>1</li><li>2</li><li>3</li><li>4</li><li>5</li><li><b>6</b></li>
<li>8</li><li>10</li><li>12</li></ul>
</li>
<li>height: <ul>
<li>1</li><li><b>2</b></li>
<li>3</li><li>4</li><li>5</li><li>6</li><li>8</li><li>10</li><li>12</li></ul>
</li>
<li>length: 61.0</li>
<li>tolerance: 1.6</li>
<li>material: <ul>
<li><b>//pub/std/manufacturing/material/wood:douglas-fir-larch</b></li>
<li>//pub/std/manufacturing/material/wood:hem-fir</li><li>//pub/std/manufacturing/material/wood:spruce-pine-fir</li><li>//pub/std/manufacturing/material/wood:southern-yellow-pine</li><li>//pub/std/manufacturing/material/wood:redwood</li><li>//pub/std/manufacturing/material/wood:western-red-cedar</li><li>//pub/std/manufacturing/material/wood:ponderosa-pine</li><li>//pub/std/manufacturing/material/wood:eastern-white-pine</li></ul>
</li>
<li>finishes: True</li>
</ul>
</td>
</tr></table>

### rail
<table><tr>
<td valign=top><img src="././rail.svg" alt="rail" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>Rail, 2x6 cut to length</td>
<td valign=top>Parameters:<br/><ul>
<li>width: <ul>
<li>1</li><li>2</li><li>3</li><li>4</li><li>5</li><li><b>6</b></li>
<li>8</li><li>10</li><li>12</li></ul>
</li>
<li>height: <ul>
<li>1</li><li><b>2</b></li>
<li>3</li><li>4</li><li>5</li><li>6</li><li>8</li><li>10</li><li>12</li></ul>
</li>
<li>length: 29.0</li>
<li>tolerance: 1.6</li>
<li>material: <ul>
<li><b>//pub/std/manufacturing/material/wood:douglas-fir-larch</b></li>
<li>//pub/std/manufacturing/material/wood:hem-fir</li><li>//pub/std/manufacturing/material/wood:spruce-pine-fir</li><li>//pub/std/manufacturing/material/wood:southern-yellow-pine</li><li>//pub/std/manufacturing/material/wood:redwood</li><li>//pub/std/manufacturing/material/wood:western-red-cedar</li><li>//pub/std/manufacturing/material/wood:ponderosa-pine</li><li>//pub/std/manufacturing/material/wood:eastern-white-pine</li></ul>
</li>
<li>finishes: True</li>
</ul>
</td>
</tr></table>

### side-apron
<table><tr>
<td valign=top><img src="././side-apron.svg" alt="side-apron" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>Side apron, 2x6 cut to length</td>
<td valign=top>Parameters:<br/><ul>
<li>width: <ul>
<li>1</li><li>2</li><li>3</li><li>4</li><li>5</li><li><b>6</b></li>
<li>8</li><li>10</li><li>12</li></ul>
</li>
<li>height: <ul>
<li>1</li><li><b>2</b></li>
<li>3</li><li>4</li><li>5</li><li>6</li><li>8</li><li>10</li><li>12</li></ul>
</li>
<li>length: 25.0</li>
<li>tolerance: 1.6</li>
<li>material: <ul>
<li><b>//pub/std/manufacturing/material/wood:douglas-fir-larch</b></li>
<li>//pub/std/manufacturing/material/wood:hem-fir</li><li>//pub/std/manufacturing/material/wood:spruce-pine-fir</li><li>//pub/std/manufacturing/material/wood:southern-yellow-pine</li><li>//pub/std/manufacturing/material/wood:redwood</li><li>//pub/std/manufacturing/material/wood:western-red-cedar</li><li>//pub/std/manufacturing/material/wood:ponderosa-pine</li><li>//pub/std/manufacturing/material/wood:eastern-white-pine</li></ul>
</li>
<li>finishes: True</li>
</ul>
</td>
</tr></table>

### steel-block
<table><tr>
<td valign=top><img src="././steel-block.svg" alt="steel-block" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>A 12 x 12 x 6 in. block of mild steel, 111 kg (245 lb): a load to test the desk with, and not part of it
</td>
<td valign=top>Parameters:<br/><ul>
<li>material: //pub/std/manufacturing/material/metal:steel-1018</li>
</ul>
</td>
</tr></table>

### top
<table><tr>
<td valign=top><img src="././top.svg" alt="top" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>Top, 3/4 in. plywood cut to size</td>
<td valign=top>Parameters:<br/><ul>
<li>width: 36.0</li>
<li>length: 72.0</li>
<li>thickness: 0.75</li>
<li>tolerance: 0.8</li>
<li>material: <ul>
<li><b>//pub/std/manufacturing/material/wood:southern-yellow-pine-plywood</b></li>
<li>//pub/std/manufacturing/material/wood:douglas-fir-plywood</li></ul>
</li>
<li>finishes: True</li>
</ul>
</td>
</tr></table>

## Sketches

### block-footprint
<table><tr>
<td valign=top><img src="././block-footprint.svg" alt="block-footprint" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>The footprint of the steel block, 12 in. square</td>
</tr></table>

### leg-end
<table><tr>
<td valign=top><img src="././leg-end.svg" alt="leg-end" style="width: auto; height: auto; max-width: 200px; max-height: 200px;"></td>
<td valign=top>The end of a 4x4 leg, 3-1/2 in. square</td>
</tr></table>

<br/><br/>

*Generated by [PartCAD](https://partcad.org/)*
