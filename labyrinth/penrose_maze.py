#!/usr/bin/env python3
"""
penrose_maze.py - a maze on a Penrose rhomb tiling (P3), cut to a pentagon,
written out as TikZ.

How it works
------------
* Tiling: start from a "sun" of 10 Robinson triangles around the origin and
  deflate (subdivide) them repeatedly. Pairs of triangles that share their
  base form the Penrose rhombs: thick (72/108 deg) and thin (36/144 deg).
  The number of deflations is chosen so that tile edges have length 1.
* Region: keep every rhomb whose centre lies inside a regular pentagon
  (point up). The outer wall therefore follows tile edges, so it is a
  "Penrose-jagged" pentagon. The tiles that meet at the origin form the
  goal room in the middle (a five-fold star or sun).
* Maze: every rhomb is a cell, and two rhombs sharing an edge are neighbours.
  A spanning tree is carved (backtracker = long winding corridors, wilson =
  uniform random tree with many short dead ends). The result is a perfect
  maze: dead ends everywhere, no loops, exactly one route to the centre.
  The walls are the tile edges that the tree does not pass through.
* Five sides (default): the pentagon is cut into five wedges, one per side,
  and each wedge is carved as its own maze. The wedges are then chained
  bottom -> right -> top right -> top left -> left by exactly one gate each,
  with no gate from the last wedge back to the first. Each gate sits as far
  along the maze as possible from where the route entered that wedge. Because
  a route never revisits a cell, the solution must enter each of the five
  wedges exactly once, in that order. Use --free to switch this off.
* Route shape (--inner-gap, default 1.2): in the first four wedges the tiles
  next to the goal room are carved last, as side branches only.
* Goal room: it has exactly one door, added last, at the cell farthest along
  the maze (in the last wedge). A second door would be pointless, since you
  never leave the room once you are in it.
* Entrance: the boundary edge nearest the middle of the pentagon's bottom side.
* Simplification (default): every wall that is a single tile edge with a
  free end is deleted. Both sides of such a stub already connect around its
  free end, so the maze and its solution are unchanged; the tiles around the
  freed corner just open up into a small room. Use --keep-stubs to keep them.
* Rooms: every small room is numbered in red (counter-clockwise from the
  bottom). How many rooms there are depends on the seed and the size; with
  --rooms N the generator tries seeds from --seed upwards until one gives
  exactly N rooms (and passes all checks).
* Modes: --mode develop shows the tiling, colours each kind of wall (blue =
  cut corners, green = added walls) and uses tiny room numbers; --mode deploy
  hides the tiling, draws every wall black, and sets all room numbers in the
  largest size that fits in every room (--number-size fit: each number as
  large as its own room allows).
* Masks: --make-mask FILE --letters ... --saying ... chooses which number
  each room shows, so that the numbers on the route point to letters that
  spell the saying (every number 1..60 used once), and saves this with the
  maze settings. --mask FILE rebuilds exactly that maze and checks it.
* Self-test: the open space between the drawn walls must be one connected
  region with no holes, which is true exactly for a perfect maze.

Usage
-----
    python3 penrose_maze.py                      # default size, seed 1
    python3 penrose_maze.py --radius 16 --seed 4
    python3 penrose_maze.py --algorithm wilson --no-tint

Output .tex (pdflatex): page 1 maze, page 2 solution.
"""

import argparse
import cmath
import math
import random
import sys
from collections import deque, defaultdict

# ========================== Room numbers: font and size ==========================
# The one place to change how the room numbers look. If you switch to another
# font, also enter its digit width and height (in em) so the fitting stays exact.
NUMBER_FONT = r"\rmfamily\bfseries"  # Latin Modern Roman bold (serif)
NUMBER_DIGIT_W = 0.575                # width of one digit, in em
NUMBER_DIGIT_H = 0.661                # height of the digits, in em
NUMBER_SCALE = 0.9                    # deploy: this fraction of the largest size that fits
NUMBER_SIZE_DEVELOP = 6               # develop: fixed size in pt
MIN_NUMBER_PT = 6                     # deploy: stop with an error below this size

# ================================= Drawing size ===================================
DRAWING_WIDTH_MM = 110   # width of the maze drawing; 110 mm fits an A5 text block
PDF_BORDER_MM = 1        # white margin around the drawing in the PDF
ROTATE_DEG = 180         # turn the drawing: 180 puts the entrance at the top (numbers stay upright)
# ==================================================================================

PHI = (1 + 5 ** 0.5) / 2
INNER_GAP = 1.2   # default for --inner-gap (see _carve_sectors); 0 switches it off


# ----------------------------------------------------------------- tiling ---

@__import__('functools').lru_cache(maxsize=None)
def penrose_rhombs(depth):
    """Return a list of rhombs (kind, [4 complex vertices]) with edge length 1."""
    tris = []
    for i in range(10):
        B = cmath.rect(1, (2 * i - 1) * math.pi / 10)
        C = cmath.rect(1, (2 * i + 1) * math.pi / 10)
        if i % 2 == 0:
            B, C = C, B
        tris.append((0, 0j, B, C))
    for _ in range(depth):
        nxt = []
        for color, A, B, C in tris:
            if color == 0:
                P = A + (B - A) / PHI
                nxt += [(0, C, P, B), (1, P, C, A)]
            else:
                Q = B + (A - B) / PHI
                R = B + (C - B) / PHI
                nxt += [(1, R, C, A), (1, Q, R, B), (0, R, Q, A)]
        tris = nxt
    scale = PHI ** depth  # |AB| of a start triangle is 1, shrinks by 1/PHI per step
    key = lambda z: (round(z.real * 1e6), round(z.imag * 1e6))
    halves = defaultdict(list)
    for color, A, B, C in tris:
        halves[frozenset((key(B), key(C)))].append((color, A * scale, B * scale, C * scale))
    rhombs = []
    for pair in halves.values():
        if len(pair) != 2:
            continue  # half rhomb on the rim of the sun
        color, A, B, C = pair[0]
        A2 = pair[1][1]
        rhombs.append(("thin" if color == 0 else "thick", [A, B, A2, C]))
    return tuple(rhombs)


def in_pentagon(z, R):
    """Is z inside the regular pentagon (point up) with circumradius R?"""
    ap = R * math.cos(math.pi / 5)
    for s in range(5):
        nrm = cmath.rect(1, math.radians(270 + 72 * s))  # side normals, side 0 = bottom
        if (z * nrm.conjugate()).real > ap:
            return False
    return True


# ------------------------------------------------------------------- maze ---

class Maze:
    def __init__(self, radius, algorithm, seed, sectors=True, inner_gap=0.0):
        self.inner_gap = inner_gap
        depth = 0
        while PHI ** depth * math.cos(math.pi / 10) < radius * 1.05:
            depth += 1
        self.radius = radius
        tiles = [(k, v) for k, v in penrose_rhombs(depth)
                 if in_pentagon(sum(v) / 4, radius)]
        self.key = lambda z: (round(z.real * 1e5), round(z.imag * 1e5))
        # snap every vertex to one canonical copy (removes float slivers): points
        # closer than 1e-3 are the same vertex (real vertices are >= 0.6 apart)
        grid = {}
        def snap(z):
            gx, gy = round(z.real * 1e3), round(z.imag * 1e3)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = grid.get((gx + dx, gy + dy))
                    if q is not None and abs(q - z) < 1e-3:
                        return q
            grid[(gx, gy)] = z
            return z
        tiles = [(k, [snap(z) for z in v]) for k, v in tiles]
        self.vpt = {self.key(z): z for _, v in tiles for z in v}
        self.tiles = tiles

        # goal room: the tiles meeting at the origin, merged into one cell
        room = [i for i, (_, v) in enumerate(tiles) if any(abs(z) < 1e-6 for z in v)]
        self.room = set(room)
        self.cell_of = {i: ("room" if i in self.room else i) for i in range(len(tiles))}

        # edges of the tiling
        self.edges = defaultdict(list)  # edge key -> list of tile indices
        self.edge_pts = {}
        for i, (_, v) in enumerate(tiles):
            for a, b in zip(v, v[1:] + v[:1]):
                ek = frozenset((self.key(a), self.key(b)))
                self.edges[ek].append(i)
                self.edge_pts[ek] = (a, b)

        # cell adjacency (via shared edges)
        self.nb = defaultdict(set)
        self.door = {}  # frozenset(cell pair) -> list of edge keys
        for ek, ts in self.edges.items():
            if len(ts) == 2:
                c1, c2 = self.cell_of[ts[0]], self.cell_of[ts[1]]
                if c1 == c2:
                    continue  # inside the room
                self.nb[c1].add(c2)
                self.nb[c2].add(c1)
                self.door.setdefault(frozenset((c1, c2)), []).append(ek)
        self.cells = sorted(set(self.cell_of.values()), key=str)

        # entrance: boundary edge nearest the middle of the bottom side
        bottom = complex(0, -radius * math.cos(math.pi / 5))
        boundary = [ek for ek, ts in self.edges.items() if len(ts) == 1]
        self.entrance_edge = min(
            boundary, key=lambda ek: abs(sum(self.edge_pts[ek]) / 2 - bottom))
        self.entrance = self.cell_of[self.edges[self.entrance_edge][0]]

        rng = random.Random(seed)
        self.algorithm = algorithm
        others = [c for c in self.cells if c != "room"]
        if sectors:
            self.tree = self._carve_sectors(others, rng)
        else:
            self.sector = None
            self.tree = self._carve(others, lambda c: [d for d in self._neighbours(c)
                                                       if d != "room"], rng)
            self._attach_room(self.entrance, others, rng)
        # rhombs share one edge; the room may share two with a neighbour - open one
        self.open = {self.door[e][0] for e in self.tree} | {self.entrance_edge}
        self.room_labels = []
        self.display = []
        self.cut, self.chords, self.added = set(), [], []

    # -- sectors: one wedge per side, chained by single gates ------------------
    def _sector_of(self, c):
        ang = math.degrees(cmath.phase(self.centre(c)))
        return round(((ang - 270) % 360) / 72) % 5  # 0 = bottom, then CCW

    def _components(self, cells, nbfn):
        left, comps = set(cells), []
        while left:
            start = min(left, key=str)
            comp, q = {start}, deque([start])
            while q:
                c = q.popleft()
                for d in nbfn(c):
                    if d in left and d not in comp:
                        comp.add(d)
                        q.append(d)
            left -= comp
            comps.append(comp)
        return comps

    def _carve_sectors(self, others, rng):
        sector = {c: self._sector_of(c) for c in others}
        # make every sector a single connected patch: hand stray fragments
        # over to a neighbouring sector they touch
        changed = True
        while changed:
            changed = False
            for s in range(5):
                cells = [c for c in others if sector[c] == s]
                comps = sorted(self._components(
                    cells, lambda c: [d for d in self.nb[c] if d != "room" and sector.get(d) == s]),
                    key=len, reverse=True)
                for frag in comps[1:]:
                    touching = sorted({sector[d] for c in frag for d in self.nb[c]
                                       if d != "room" and sector[d] != s})
                    if touching:
                        for c in frag:
                            sector[c] = touching[0]
                        changed = True
        self.sector = sector

        # Shape of the route: in fifths 0-3 the tiles closer than inner_gap to the star
        # are carved last, as side branches only, so the route runs through the outer
        # part of those fifths. A maze setting like the seed (stored in every mask).
        from shapely.geometry import Polygon, Point
        from shapely.ops import unary_union
        star = unary_union([Polygon([(z.real, z.imag) for z in self.tiles[i][1]]) for i in self.room])
        inner = {c for c in others if sector[c] < 4
                 and star.distance(Point(self.centre(c).real, self.centre(c).imag)) < self.inner_gap}
        self.inner = inner
        tree = set()
        for s in range(5):
            cells = [c for c in others if sector[c] == s and c not in inner]
            nbf = lambda c, s=s: [d for d in self._neighbours(c)
                                  if d != "room" and sector.get(d) == s and d not in inner]
            if len(self._components(cells, nbf)) != 1:
                raise ValueError("fifth %d falls apart without its inner tiles" % s)
            tree |= self._carve(cells, nbf, rng)
            # hang the inner tiles on as side branches
            todo = [c for c in others if sector[c] == s and c in inner]
            attached = set(cells)
            while todo:
                rng.shuffle(todo)
                progress = False
                for c in list(todo):
                    opts = [d for d in self._neighbours(c) if d in attached and sector.get(d) == s]
                    if opts:
                        tree.add(frozenset((c, rng.choice(sorted(opts, key=str)))))
                        attached.add(c); todo.remove(c); progress = True
                if not progress:
                    raise ValueError("inner tile cannot be attached")
        # chain the sectors: one gate s -> s+1, placed as far as possible along
        # the maze from where the route enters sector s; no gate from 4 back to 0
        entry = self.entrance
        for s in range(4):
            dist = self._tree_dist(entry, tree)
            gates = [(c, d) for c in others if sector[c] == s and c not in inner
                     for d in self._neighbours(c) if d != "room" and sector[d] == s + 1
                     and d not in inner]
            if not gates:
                sys.exit(f"error: sectors {s} and {s + 1} do not touch")
            best = max(dist[c] for c, _ in gates)
            c, d = rng.choice([g for g in gates if dist[g[0]] == best])
            tree.add(frozenset((c, d)))
            entry = d
        self._attach_room(entry, [c for c in others if sector[c] == 4], rng, tree)
        return tree

    def _tree_dist(self, start, tree):
        adj = defaultdict(list)
        for e in tree:
            x, y = tuple(e)
            adj[x].append(y)
            adj[y].append(x)
        dist, q = {start: 0}, deque([start])
        while q:
            c = q.popleft()
            for d in adj[c]:
                if d not in dist:
                    dist[d] = dist[c] + 1
                    q.append(d)
        return dist

    def _attach_room(self, entry, allowed, rng, tree=None):
        """Give the centre room exactly one door: from the allowed cell that is
        farthest along the maze from `entry`."""
        tree = self.tree if tree is None else tree
        dist = self._tree_dist(entry, tree)
        cands = [c for c in allowed if "room" in self.nb[c]]
        best = max(dist[c] for c in cands)
        c = rng.choice([x for x in cands if dist[x] == best])
        tree.add(frozenset((c, "room")))

    # -- carving ------------------------------------------------------------
    def _carve(self, cells, nbfn, rng):
        return {"backtracker": self._backtracker,
                "wilson": self._wilson}[self.algorithm](cells, nbfn, rng)

    def _neighbours(self, c):
        return sorted(self.nb[c], key=str)

    def _backtracker(self, cells, nbfn, rng):
        start = self.entrance if self.entrance in cells else min(cells, key=str)
        seen, stack, tree = {start}, [start], set()
        while stack:
            c = stack[-1]
            opts = [d for d in nbfn(c) if d not in seen]
            if not opts:
                stack.pop()
                continue
            d = rng.choice(opts)
            seen.add(d)
            tree.add(frozenset((c, d)))
            stack.append(d)
        return tree

    def _wilson(self, cells, nbfn, rng):
        cells = sorted(cells, key=str)
        rng.shuffle(cells)
        in_tree, tree = {cells[0]}, set()
        for c in cells[1:]:
            walk, cur = {}, c
            while cur not in in_tree:
                nxt = rng.choice(nbfn(cur))
                walk[cur] = nxt
                cur = nxt
            cur = c
            while cur not in in_tree:
                in_tree.add(cur)
                tree.add(frozenset((cur, walk[cur])))
                cur = walk[cur]
        return tree

    def route(self):
        adj = defaultdict(list)
        for e in self.tree:
            a, b = tuple(e)
            adj[a].append(b)
            adj[b].append(a)
        prev, q = {self.entrance: None}, deque([self.entrance])
        while q:
            c = q.popleft()
            for d in adj[c]:
                if d not in prev:
                    prev[d] = c
                    q.append(d)
        path, c = [], "room"
        while c is not None:
            path.append(c)
            c = prev[c]
        dead = sum(1 for c in self.cells if len(adj[c]) == 1 and c not in (self.entrance, "room"))
        return path[::-1], dead

    def remove_stubs(self):
        """Delete every wall that is a single tile edge with one free end.

        Both sides of such a stub are already connected around its free end,
        so removing it changes nothing about the maze: the tiles around the
        freed corner simply merge into a small open room. The outer wall and
        the goal room's outline are kept. Returns (stubs removed, rooms,
        dead ends counted on the merged regions)."""
        walls = [ek for ek, ts in self.edges.items() if ek not in self.open
                 and not (len(ts) == 2 and self.cell_of[ts[0]] == self.cell_of[ts[1]])]
        deg = defaultdict(int)
        for ek in walls:
            for v in ek:
                deg[v] += 1
        stubs = []
        for ek in walls:
            ts = self.edges[ek]
            if len(ts) != 2 or any(t in self.room for t in ts):
                continue  # outer wall or goal-room outline
            d = sorted(deg[v] for v in ek)
            if d[0] == 1 and d[1] >= 3:
                stubs.append(ek)
        self.open |= set(stubs)

        # merge the cells around each freed corner into one region
        parent = {c: c for c in self.cells}
        def find(c):
            while parent[c] != c:
                parent[c] = parent[parent[c]]
                c = parent[c]
            return c
        at_vertex = defaultdict(set)
        for i, (_, v) in enumerate(self.tiles):
            for z in v:
                at_vertex[self.key(z)].add(self.cell_of[i])
        for ek in stubs:
            free = next(v for v in ek if deg[v] == 1)
            cs = sorted(at_vertex[free], key=str)
            for c in cs[1:]:
                parent[find(c)] = find(cs[0])
        regions = {find(c) for c in self.cells}
        members = defaultdict(list)
        for c in self.cells:
            members[find(c)].append(c)
        # label each room at a freed corner (the one nearest the room's middle)
        corners = defaultdict(list)
        for ek in stubs:
            free = next(v for v in ek if deg[v] == 1)
            corners[find(next(iter(at_vertex[free])))].append(complex(free[0], free[1]) / 1e5)
        labels = []
        for r, cs in corners.items():
            mid = sum(self.centre(c) for c in members[r]) / len(members[r])
            labels.append((min(cs, key=lambda z: abs(z - mid)), members[r]))
        # number them counter-clockwise from the bottom, inside to outside
        labels.sort(key=lambda zm: (round(((math.degrees(cmath.phase(zm[0])) - 270) % 360) / 12),
                                    abs(zm[0])))
        self.room_labels = [z for z, _ in labels]
        self.display = [str(i) for i in range(1, len(labels) + 1)]  # text shown per room
        self.room_cells = [set(m) for _, m in labels]
        self.stubs = stubs
        rooms = len(labels)
        links = defaultdict(set)
        for e in self.tree:
            a, b = (find(x) for x in e)
            if a != b:
                links[a].add(b)
                links[b].add(a)
        dead = sum(1 for r in regions if len(links[r]) == 1
                   and r not in (find(self.entrance), find("room")))
        return len(stubs), rooms, dead

    def wall_keys(self):
        return [ek for ek, ts in self.edges.items()
                if ek not in self.open and ek not in self.cut
                and not (len(ts) == 2 and self.cell_of[ts[0]] == self.cell_of[ts[1]])]

    def wall_segments(self):
        return [self.edge_pts[ek] for ek in self.wall_keys()]

    def cut_acute(self, max_angle=90):
        """Replace acute wall corners by their third side.

        Where exactly two walls meet at a vertex V at 36 or 72 degrees and the
        angle is the corner of one single tile, both legs VA and VB are removed
        and the segment AB (the tile's short diagonal) is drawn instead. The cut-off
        triangle VAB is a pocket that opens only through AB, so moving it to the
        other side of the wall changes no route. Corners made of two thin rhombs
        are skipped (the chord would leave a gap of only 0.19 edges), as are the
        goal room's outline and the entrance."""
        walls = set(self.wall_keys())
        at = defaultdict(list)
        for ek in walls:
            a, b = tuple(ek)
            at[a].append((b, ek))
            at[b].append((a, ek))
        pt = lambda k: complex(k[0], k[1]) / 1e5
        protected = set(self.entrance_edge)
        done, skipped = 0, [0, 0]
        for v in sorted(at):
            legs = at[v]
            if len(legs) != 2 or v in protected:
                continue
            (a, e1), (b, e2) = legs
            if e1 in self.cut or e2 in self.cut:
                continue
            if any(t in self.room for e in (e1, e2) for t in self.edges[e]):
                continue
            u, w = pt(a) - pt(v), pt(b) - pt(v)
            ang = math.degrees(abs(cmath.phase(w / u)))
            if ang >= max_angle:
                continue
            if not set(self.edges[e1]) & set(self.edges[e2]):
                # no single tile fills the angle: either it opens to the outside
                # (a notch in the outline) or it is two thin rhombs, where the
                # chord would pinch the corridor
                outside = len(self.edges[e1]) == 1 and len(self.edges[e2]) == 1 and ang < 54
                skipped[outside] += 1
                continue
            self.cut |= {e1, e2}
            self.chords.append((self.edge_pts[e1][0] if self.key(self.edge_pts[e1][0]) == a
                                else self.edge_pts[e1][1],
                                self.edge_pts[e2][0] if self.key(self.edge_pts[e2][0]) == b
                                else self.edge_pts[e2][1]))
            done += 1
        return done, skipped

    def add_walls(self, solution, spacious=0.8, gap=0.6, max_len=3, min_angle=107, min_len=1):
        """Grow new walls into spacious open areas.

        A new wall starts at an existing wall and runs 2..max_len tile edges into
        open space, ending free. Attached at one end only, it can never close off
        an area or open a new route, so the maze stays the same; it only divides
        big open spaces. Constraints: every angle it makes (where it starts and
        where it bends) is at least min_angle (no acute or right angles); it stays
        at least `gap` away from every other wall, from the room numbers and from
        the solution line; it never blocks a doorway of the solution route.
        Walls are added greedily, each time the one that removes the most
        spacious area (open space farther than `spacious` from any wall)."""
        import numpy as np
        import shapely
        from shapely.geometry import LineString, Polygon, Point
        from shapely.ops import unary_union
        P = lambda z: (z.real, z.imag)
        pt = lambda k: self.vpt[k]

        solution_doors = set()
        for e in self.solution_pairs:
            solution_doors |= set(self.door[e])
        room_verts = {self.key(z) for i in self.room for z in self.tiles[i][1]}
        allowed = defaultdict(list)  # vertex key -> [(other key, edge key)]
        walls_now = set(self.wall_keys())
        for ek, ts in self.edges.items():
            if (len(ts) != 2 or ek in walls_now or ek in self.cut or ek in solution_doors
                    or ek == self.entrance_edge or any(t in self.room for t in ts)):
                continue
            a, b = tuple(ek)
            allowed[a].append((b, ek))
            allowed[b].append((a, ek))

        def all_segments():
            segs = list(self.wall_segments()) + list(self.chords)
            for ch in self.added:
                segs += list(zip(ch, ch[1:]))
            return segs

        region = unary_union([Polygon([P(z) for z in v]) for i, (_, v) in enumerate(self.tiles)
                              if i not in self.room]).buffer(-0.05)  # goal star excluded
        xs = np.arange(-self.radius, self.radius, 0.1)
        X, Y = np.meshgrid(xs, xs)
        samples = shapely.points(X.ravel(), Y.ravel())
        samples = samples[shapely.contains(region, samples)]
        labels = unary_union([Point(P(z)) for z in self.room_labels]) if self.room_labels else None
        sol_line = LineString([P(z) for z in solution])

        def angle(u, w):
            return math.degrees(abs(cmath.phase(w / u)))

        while True:
            segs = all_segments()
            W = unary_union([LineString([P(a), P(b)]) for a, b in segs])
            clear = shapely.distance(samples, W)
            hot = samples[clear >= spacious]
            if len(hot) == 0:
                break
            dirs = defaultdict(list)  # wall directions at each vertex
            for a, b in segs:
                dirs[self.key(a)].append(b - a)
                dirs[self.key(b)].append(a - b)
            free = lambda k: k not in dirs
            hot_xy = shapely.get_coordinates(hot)

            # enumerate chains W -> V1 -> ... (all but W free vertices)
            cands = []
            def extend(chain):
                if len(chain) - 1 >= min_len:
                    cands.append(list(chain))
                if len(chain) - 1 == max_len:
                    return
                for nxt, _ in allowed[chain[-1]]:
                    if nxt in chain or not free(nxt):
                        continue
                    if len(chain) >= 2 and angle(pt(chain[-2]) - pt(chain[-1]),
                                                 pt(nxt) - pt(chain[-1])) < min_angle:
                        continue
                    extend(chain + [nxt])
            for w in dirs:
                if w in room_verts or w in self.entrance_edge:
                    continue
                for v1, _ in allowed[w]:
                    if not free(v1):
                        continue
                    if any(angle(pt(v1) - pt(w), d) < min_angle for d in dirs[w]):
                        continue
                    # cheap filter: must come near some spacious spot
                    if np.min(np.hypot(hot_xy[:, 0] - pt(v1).real,
                                       hot_xy[:, 1] - pt(v1).imag)) > max_len + spacious:
                        continue
                    extend([w, v1])

            self.ncands = len(cands)
            # score = spacious samples it would bring below the threshold
            scored = []
            for ch in cands:
                line = LineString([P(pt(k)) for k in ch])
                gain = int(np.sum(shapely.distance(hot, line) < spacious))
                if gain:
                    scored.append((gain, len(ch), ch))
            scored.sort(key=lambda t: (-t[0], t[1], str(t[2])))
            chosen = None
            self.reject = defaultdict(int)
            for gain, _, ch in scored:
                zs = [pt(k) for k in ch]
                u = (zs[1] - zs[0]) / abs(zs[1] - zs[0])
                body = LineString([P(zs[0] + gap * u)] + [P(z) for z in zs[1:]])
                full = LineString([P(z) for z in zs])
                if body.distance(W) < gap - 1e-9:
                    self.reject["gap"] += 1
                    continue
                if full.distance(sol_line) < 0.15:
                    self.reject["solution"] += 1
                    continue
                chosen = zs
                break
            if chosen is None:
                break
            self.added.append(chosen)
        segs = all_segments()
        W = unary_union([LineString([P(a), P(b)]) for a, b in segs])
        clear = shapely.distance(samples, W)
        # move any room number that now sits close to a wall to the most open
        # spot nearby (same room: within 1.2 edges and not across a wall)
        xy = shapely.get_coordinates(samples)
        moved = 0
        for i, z in enumerate(self.room_labels):
            if Point(P(z)).distance(W) >= 0.4:
                continue
            near = np.hypot(xy[:, 0] - z.real, xy[:, 1] - z.imag) < 1.2
            best = None
            for j in np.argsort(-np.where(near, clear, -1))[:40]:
                if not near[j]:
                    break
                q = complex(*xy[j])
                if not LineString([P(z), P(q)]).intersects(W):
                    best = q
                    break
            if best is not None:
                self.room_labels[i] = best
                moved += 1
        self.labels_moved = moved
        return len(self.added), float(clear.max())

    def acute_left(self):
        """Acute corners (two walls only) still in the drawing, chords included."""
        segs = self.wall_segments() + self.chords
        for ch in self.added:
            segs += list(zip(ch, ch[1:]))
        at = defaultdict(list)
        for a, b in segs:
            at[self.key(a)].append(b - a)
            at[self.key(b)].append(a - b)
        return sum(1 for k, ds in at.items() if len(ds) == 2
                   and math.degrees(abs(cmath.phase(ds[1] / ds[0]))) < 89.9)

    def centre(self, c):
        return 0j if c == "room" else sum(self.tiles[c][1]) / 4

    def mid(self, ek):
        a, b = self.edge_pts[ek]
        return (a + b) / 2

    def solution(self, path):
        a, b = self.edge_pts[self.entrance_edge]
        m = (a + b) / 2
        out = m - self.centre(self.entrance)
        out = out / abs(out)
        pts = [m + 0.9 * out, m]
        # straight from door to door: every tile is convex, so this stays inside
        for c, d in zip(path, path[1:]):
            pts.append(self.mid(self.door[frozenset((c, d))][0]))
        pts.append(0j)  # the door tile of the goal room has a corner at the centre
        return pts


# ----------------------------------------------------------- polylines ---

def chain(segments, key):
    """Join wall segments that share endpoints into as few polylines as possible."""
    adj = defaultdict(list)
    pt = {}
    for idx, (a, b) in enumerate(segments):
        ka, kb = key(a), key(b)
        pt[ka], pt[kb] = a, b
        adj[ka].append((kb, idx))
        adj[kb].append((ka, idx))
    used = set()
    lines = []
    order = sorted(adj, key=lambda k: (len(adj[k]) % 2 == 0, k))  # odd-degree ends first
    for start in order:
        while any(i not in used for _, i in adj[start]):
            line, cur = [pt[start]], start
            while True:
                nxt = next(((k, i) for k, i in adj[cur] if i not in used), None)
                if nxt is None:
                    break
                used.add(nxt[1])
                cur = nxt[0]
                line.append(pt[cur])
            lines.append(line)
    return lines


def simplify(pts, eps=1e-7):
    out = []
    for p in pts:
        if out and abs(p - out[-1]) < eps:
            continue
        out.append(p)
    i = 1
    while i < len(out) - 1:
        d1, d2 = out[i] - out[i - 1], out[i + 1] - out[i]
        if abs((d1.conjugate() * d2).imag) < eps and (d1.conjugate() * d2).real > 0:
            out.pop(i)
        else:
            i += 1
    return out


# --------------------------------------------------------------- checking ---

def check(m, lines, sol=None):
    try:
        from shapely.geometry import LineString, Polygon
        from shapely.ops import unary_union
    except ImportError:
        print("(shapely not installed - skipping self-test)")
        return True
    R = m.radius + 3
    box = Polygon([(-R, -R), (R, -R), (R, R), (-R, R)])
    segs = [l for l in lines] + [list(c) for c in m.chords] + [list(c) for c in m.added]
    walls = unary_union([LineString([(z.real, z.imag) for z in l]).buffer(0.01) for l in segs])
    # Inside and outside join through the entrance, so for a perfect maze the
    # open space is one region and the walls form exactly one island in it
    # (a second island would mean a loop; a second region an enclosed area).
    free = box.difference(walls)
    parts = [p for p in getattr(free, "geoms", [free]) if p.area > 1e-4]
    holes = sum(len(p.interiors) for p in parts)
    ok = len(parts) == 1 and holes == 1
    print(f"open space: {len(parts)} region(s), walls: {holes} island(s)"
          f" -> {'perfect maze (connected, no loops)' if ok else 'PROBLEM!'}")
    if sol is not None:
        gap = LineString([(z.real, z.imag) for z in sol]).distance(
            unary_union([LineString([(z.real, z.imag) for z in l]) for l in segs]))
        print(f"solution keeps {gap:.2f} edges clear of every wall")
        ok = ok and gap > 0.05
    if m.chords:
        # narrowest gap between a new third side and any wall it does not touch
        segs2 = m.wall_segments() + m.chords + [s for ch in m.added for s in zip(ch, ch[1:])]
        near = lambda p, q: abs(p - q) < 1e-6
        gaps = []
        for a, b in m.chords:
            ab = LineString([(a.real, a.imag), (b.real, b.imag)])
            for p, q in segs2:
                if any(near(x, y) for x in (a, b) for y in (p, q)):
                    continue
                gaps.append(ab.distance(LineString([(p.real, p.imag), (q.real, q.imag)])))
        print(f"narrowest gap next to a new third side: {min(gaps):.2f} edges")
    return ok


# ------------------------------------------------------------------- TikZ ---

def fmt(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def c(z):
    return f"({fmt(z.real)},{fmt(z.imag)})"


def write_tex(m, lines, sol, stats, args):
    walls = "\n    ".join(" -- ".join(c(z) for z in l) for l in lines)
    thick = "\n  ".join(f"\\fill[mazethick] {' -- '.join(c(z) for z in v)} -- cycle;"
                        for i, (k, v) in enumerate(m.tiles) if k == "thick" and i not in m.room)
    thin = "\n  ".join(f"\\fill[mazethin] {' -- '.join(c(z) for z in v)} -- cycle;"
                       for i, (k, v) in enumerate(m.tiles) if k == "thin" and i not in m.room)
    room = "\n  ".join(f"\\fill[mazeroom] {' -- '.join(c(z) for z in v)} -- cycle;"
                       for i, (k, v) in enumerate(m.tiles) if i in m.room)
    grid_edges = [m.edge_pts[ek] for ek, ts in m.edges.items()
                  if not (len(ts) == 2 and m.cell_of[ts[0]] == m.cell_of[ts[1]])]
    grid = "\n    ".join(" -- ".join(c(z) for z in l)
                          for l in (simplify(x) for x in chain(grid_edges, m.key)))
    solpts = [sol[0]] + [p for p in sol[1:]]
    solution = "\n    -- ".join(" -- ".join(c(z) for z in solpts[i:i + 5])
                                for i in range(0, len(solpts), 5))
    deploy = args.mode == "deploy"
    if deploy:
        uniform = args.number_size == "uniform"
        fits = fit_numbers(m, lines, args.edge, uniform=uniform, max_size=args.max_number_size)
        fit_max = min(sz for sz, _ in fits)  # largest size that fits in every room
        if fit_max < MIN_NUMBER_PT:
            tight = [m.display[i] for i, (sz, _) in enumerate(fits) if sz < MIN_NUMBER_PT]
            sys.exit(f"error: room numbers would be only {fit_max:.1f} pt (no room for "
                     f"{', '.join(tight[:5])}); choose another seed or a larger --width")
        num_size = round(fit_max * NUMBER_SCALE, 1)
        if uniform:
            roomnums = "\n  ".join(f"\\node[mazeroomnum] at {c(q)} {{{m.display[i - 1]}}};"
                                    for i, (_, q) in enumerate(fits, 1)) or "% (none)"
            print(f"deploy: room numbers {num_size} pt ({NUMBER_SCALE:.0%} of the "
                  f"{fit_max:.1f} pt that fit everywhere)")
        else:
            roomnums = "\n  ".join(
                f"\\node[mazeroomnum, font=\\mazenumfontat{{{sz * NUMBER_SCALE:.1f}}}] at {c(q)} {{{m.display[i - 1]}}};"
                for i, (sz, q) in enumerate(fits, 1)) or "% (none)"
            sizes = [sz * NUMBER_SCALE for sz, _ in fits]
            print(f"deploy: room numbers {min(sizes):.1f}-{max(sizes):.1f} pt")
        size_note = f"pt; {fit_max:.1f} pt is the most that fits in every room"
    else:
        num_size = NUMBER_SIZE_DEVELOP
        size_note = "pt (develop mode)"
        roomnums = "\n  ".join(f"\\node[mazeroomnum] at {c(z)} {{{m.display[i - 1]}}};"
                                for i, z in enumerate(m.room_labels, 1)) or "% (none)"
    chords = ("\\draw[mazechord]\n    " + "\n    ".join(f"{c(a)} -- {c(b)}" for a, b in m.chords)
              + ";") if m.chords else "% (none)"
    added = ("\\draw[mazeadded]\n    " + "\n    ".join(" -- ".join(c(z) for z in ch) for ch in m.added)
             + ";") if m.added else "% (none)"
    tint = "%" if args.no_tint else ""
    if deploy:
        # no tiling: only the goal star keeps its fill
        tiles_block = f"""  {room}"""
        chordcol = addcol = "mazeink"
        fade = "\\tikzset{mazeroomnum/.append style={text=mazered!30}}"  # route stands out
    else:
        tiles_block = f"""  {thick}
  {thin}
  {room}
  \\draw[mazegrid]
    {grid};"""
        chordcol, addcol = "mazeblue", "mazegreen"
        fade = ""
    return rf"""% Penrose (P3 rhomb) maze in a pentagon: {stats['cells']} cells, {len(m.room_labels)} small rooms, {stats['dead']} dead ends,
% solution passes {stats['route']} cells and {len(stats['on_route'])} numbered rooms, in this order:
% {', '.join(map(str, stats['on_route']))}
% Generated by penrose_maze.py --mode {args.mode} --radius {args.radius} --algorithm {args.algorithm} --seed {args.seed} --cut {args.cut}
% Coordinates are in tile-edge lengths; set the edge length with x=/y= below.
\documentclass[tikz,border={PDF_BORDER_MM}mm]{{standalone}}

% ========================= Room numbers: font and size =========================
\newcommand{{\mazenumfamily}}{{{NUMBER_FONT}}}  % serif bold; e.g. \sffamily\bfseries for sans
\newcommand{{\mazenumsize}}{{{num_size}}}  % {size_note}
% ===============================================================================

\usepackage[T1]{{fontenc}}
\usepackage{{lmodern}}  % scalable fonts for the room numbers
\usetikzlibrary{{arrows.meta}}
\newcommand{{\mazenumfont}}{{\mazenumfamily\fontsize{{\mazenumsize}}{{\mazenumsize}}\selectfont}}
\newcommand{{\mazenumfontat}}[1]{{\mazenumfamily\fontsize{{#1}}{{#1}}\selectfont}}
\definecolor{{mazeink}}{{HTML}}{{2C3539}}
\definecolor{{mazered}}{{HTML}}{{B84A39}}
\definecolor{{mazeblue}}{{HTML}}{{2F6DB5}}
\definecolor{{mazegreen}}{{HTML}}{{2E8B57}}
\definecolor{{mazethickcol}}{{HTML}}{{F4F1EA}}
\definecolor{{mazethincol}}{{HTML}}{{E3ECEF}}

\tikzset{{
  maze/.style       = {{x={args.edge:.4f}mm, y={args.edge:.4f}mm, rotate={ROTATE_DEG}}},  % tile edge; drawing {args.edge * drawing_span(m, lines):.1f} mm wide
  mazewall/.style   = {{draw=mazeink, line width=1.2pt, line join=round, line cap=round}},
  mazechord/.style  = {{draw={chordcol}, line width=1.2pt, line cap=round}},      % replaced acute corners
  mazeadded/.style  = {{draw={addcol}, line width=1.2pt, line join=round, line cap=round}}, % added walls
  mazepath/.style   = {{draw=mazered, line width=0.9pt, line join=round,
                        rounded corners=1mm, -{{Stealth[length=2mm]}}}},
  mazethick/.style  = {{fill=mazethickcol, draw=mazethickcol, line width=0.2pt}}, % thick rhombs
  mazethin/.style   = {{fill=mazethincol, draw=mazethincol, line width=0.2pt}},   % thin rhombs
  mazeroom/.style   = {{fill=mazered!18, draw=mazered!18, line width=0.2pt}},     % goal room
  mazeroomnum/.style = {{text=mazered, inner sep=0pt, font=\mazenumfont}},       % room numbers
  mazegrid/.style   = {{draw=black!18, line width=0.3pt, line join=round}},       % tile edges
}}

% Tile tints and hairlines (develop mode) and the goal star's fill.
\newcommand{{\mazetiles}}{{%
{tiles_block}
}}
\newcommand{{\mazewalls}}{{%
  \draw[mazewall]
    {walls};
}}
% Third sides of the former acute corners (blue in develop mode).
\newcommand{{\mazechords}}{{%
  {chords}
}}
% Walls added in spacious areas (green in develop mode).
\newcommand{{\mazeadded}}{{%
  {added}
}}
% Small rooms (opened up by removing one-edge wall stubs), numbered.
\newcommand{{\mazeroomnumbers}}{{%
  {roomnums}
}}
\newcommand{{\mazesolution}}{{%
  \draw[mazepath] {solution};
}}

\begin{{document}}
\begin{{tikzpicture}}[maze]
  {tint}\mazetiles
  \mazewalls
  \mazechords
  \mazeadded
  \mazeroomnumbers
\end{{tikzpicture}}

\begin{{tikzpicture}}[maze]
  {tint}\mazetiles
  \mazewalls
  \mazechords
  \mazeadded
  {{{fade}\mazeroomnumbers}}
  \mazesolution
\end{{tikzpicture}}
\end{{document}}
"""


def max_clearance(m):
    import numpy as np, shapely
    from shapely.geometry import LineString, Polygon
    from shapely.ops import unary_union
    P = lambda z: (z.real, z.imag)
    segs = list(m.wall_segments()) + list(m.chords)
    W = unary_union([LineString([P(a), P(b)]) for a, b in segs])
    region = unary_union([Polygon([P(z) for z in v]) for i, (_, v) in enumerate(m.tiles)
                          if i not in m.room]).buffer(-0.05)  # goal star excluded
    xs = np.arange(-m.radius, m.radius, 0.1)
    X, Y = np.meshgrid(xs, xs)
    pts = shapely.points(X.ravel(), Y.ravel())
    return float(shapely.distance(pts[shapely.contains(region, pts)], W).max())


DIGIT_W, DIGIT_H = NUMBER_DIGIT_W, NUMBER_DIGIT_H


def fit_numbers(m, lines, edge_mm, margin=0.07, uniform=False, max_size=60.0):
    """Largest font size (pt) for each room number, and where to put it.

    For every room, try the current spot and open spots nearby (within 1.3
    edges, reachable without crossing a wall); at each, find the largest digit
    box that stays `margin` edges clear of every wall and inside the maze."""
    import numpy as np
    import shapely
    from shapely.geometry import LineString, Polygon, box
    from shapely.ops import unary_union
    P = lambda z: (z.real, z.imag)
    pt_per_edge = edge_mm * 72.27 / 25.4
    segs = [l for l in lines] + [list(ch) for ch in m.chords] + [list(ch) for ch in m.added]
    W = unary_union([LineString([P(z) for z in l]) for l in segs])
    Wb = W.buffer(margin + 0.6 / pt_per_edge)  # margin + half the wall line width
    region = unary_union([Polygon([P(z) for z in v]) for i, (_, v) in enumerate(m.tiles)
                          if i not in m.room])
    xs = np.arange(-m.radius, m.radius, 0.05)
    X, Y = np.meshgrid(xs, xs)
    grid = shapely.points(X.ravel(), Y.ravel())
    grid = grid[shapely.contains(region, grid)]
    clear = shapely.distance(grid, W)
    gxy = shapely.get_coordinates(grid)

    def digit_box(z, digits, size):
        e = size / pt_per_edge
        return box(z.real - DIGIT_W * digits * e / 2, z.imag - DIGIT_H * e / 2,
                   z.real + DIGIT_W * digits * e / 2, z.imag + DIGIT_H * e / 2)

    def biggest(z, digits, blocked):
        lo, hi = 0.0, max_size
        for _ in range(18):
            s = (lo + hi) / 2
            b = digit_box(z, digits, s)
            if b.within(region) and not b.intersects(blocked):
                lo = s
            else:
                hi = s
        return lo

    def place(i, z, blocked):
        digits = len(m.display[i - 1])
        near = np.hypot(gxy[:, 0] - z.real, gxy[:, 1] - z.imag) < 1.3
        idx = np.where(near)[0]
        room_clear = shapely.distance(grid[idx], blocked)  # clearance from walls + placed numbers
        order = np.argsort(-room_clear)[:80]  # most open spots first
        best = (biggest(z, digits, blocked), z)
        for o in order:
            j = idx[o]
            q = complex(*gxy[j])
            if room_clear[o] <= 0:
                break
            if (room_clear[o] + margin) * pt_per_edge * 2 < best[0] * DIGIT_H:  # cannot beat best
                break
            if LineString([P(z), P(q)]).intersects(W):
                continue  # different room
            sz = biggest(q, digits, blocked)
            if sz > best[0]:
                best = (sz, q)
        return best

    # Numbers in neighbouring rooms can share one open space, so place them one
    # at a time, most cramped first, each placed number blocking the others.
    alone = [place(i, z, Wb) for i, z in enumerate(m.room_labels, 1)]
    order = sorted(range(len(alone)), key=lambda k: alone[k][0])
    out = [None] * len(alone)
    placed = []
    for k in order:
        blocked = unary_union([Wb] + placed)
        sz, q = place(k + 1, m.room_labels[k], blocked)
        out[k] = (sz, q)
        placed.append(digit_box(q, len(m.display[k]), sz).buffer(margin))
    if uniform:
        # One common size: the largest at which all numbers can be placed at
        # once (most cramped room first, each placed number blocking the rest).
        # per room: candidate spots (same room, most open first), computed once
        cands = []
        for k in range(len(alone)):
            z = m.room_labels[k]
            near = np.hypot(gxy[:, 0] - z.real, gxy[:, 1] - z.imag) < 1.3
            idx = np.where(near)[0]
            idx = idx[np.argsort(-clear[idx])][:150]
            spots = [z] + [complex(*gxy[j]) for j in idx
                           if not LineString([P(z), P(complex(*gxy[j]))]).intersects(W)]
            cands.append(spots)

        def place_all(size):
            res, placed = [None] * len(alone), []
            for k in order:
                digits = len(m.display[k])
                spot = None
                for q in cands[k]:
                    b = digit_box(q, digits, size)
                    if (not any(b.intersects(pb) for pb in placed)
                            and b.within(region) and not b.intersects(Wb)):
                        spot = q
                        break
                if spot is None:
                    return None
                res[k] = (size, spot)
                placed.append(b.buffer(margin))
            return res

        lo, hi = 0.0, min(sz for sz, _ in alone)
        best = place_all(lo) or [(0.0, z) for z in m.room_labels]
        for _ in range(14):
            mid = (lo + hi) / 2
            res = place_all(mid)
            if res:
                lo, best = mid, res
            else:
                hi = mid
        out = best
    return out


# ------------------------------------------------------------------ masks ---
#
# A mask decides which number each room shows. With a letter list of 60
# letters (number n -> letter n), the numbers in the rooms on the solution
# route, read in the order you walk past them, spell a saying. Every number
# 1..60 appears exactly once. The mask file also fixes the maze settings, and
# using it rebuilds that exact maze and checks everything.

MAZE_KEYS = ["radius", "algorithm", "seed", "free", "keep_stubs", "keep_acute",
             "cut", "no_add", "spacious", "gap", "inner_gap"]
MAZE_DEFAULTS_OLD = {"inner_gap": 0.0}  # masks made before a setting existed


def drawing_span(m, lines):
    """Width of the drawing in tile edges (outermost walls, left to right)."""
    xs = [z.real for l in lines for z in l] + [z.real for ch in m.chords for z in ch]
    return max(xs) - min(xs)


def plain_letters(text):
    t = text.upper().replace("Ä", "AE").replace("Ö", "OE").replace("Ü", "UE").replace("ß", "SS")
    return [ch for ch in t if ch.isalpha()]


def route_rooms(m, path):
    order = []
    for cell in path:
        for i, cells in enumerate(m.room_cells, 1):
            if cell in cells and i not in order:
                order.append(i)
    return order


def check_mask(numbers, letters, saying, route):
    """Return a list of problems (empty = all good)."""
    problems = []
    n = len(numbers)
    if sorted(numbers) != list(range(1, n + 1)):
        problems.append(f"the numbers are not exactly 1..{n}, each once")
    if len(letters) != n:
        problems.append(f"{len(letters)} letters for {n} rooms")
    want = plain_letters(saying)
    if len(want) != len(route):
        problems.append(f"saying has {len(want)} letters, route passes {len(route)} rooms")
    else:
        got = [letters[numbers[r - 1] - 1] for r in route]
        if got != want:
            problems.append(f"route reads {''.join(got)}, expected {''.join(want)}")
    return problems


def make_mask(route, letters, saying, n_rooms, seed, cramped=None, route_numbers=None):
    """Choose the number shown in each room. Route rooms get numbers whose
    letters spell the saying; the other numbers are shuffled onto the other
    rooms. `cramped` lists rooms from tightest to roomiest: where there is a
    choice, the one-digit numbers go to the tightest rooms, so the numbers can
    be printed larger."""
    want = plain_letters(saying)
    if len(want) != len(route):
        sys.exit(f"error: saying has {len(want)} letters but the route passes {len(route)} rooms")
    rng = random.Random(seed)
    rank = {r: i for i, r in enumerate(cramped or [])}
    free_by_letter = defaultdict(list)
    for num, ch in enumerate(letters, 1):
        free_by_letter[ch.upper()].append(num)
    for v in free_by_letter.values():
        rng.shuffle(v)
    for ch in want:
        if want.count(ch) > len(free_by_letter[ch]):
            sys.exit(f"error: the letter list has too few '{ch}' for this saying")
    numbers = [0] * n_rooms
    if route_numbers:  # chosen elsewhere (e.g. lesefolge.py): check and take them as they are
        if len(route_numbers) != len(route) or len(set(route_numbers)) != len(route_numbers):
            sys.exit("error: --route-numbers needs one distinct number per route room")
        for room, ch, num in zip(route, want, route_numbers):
            if letters[num - 1].upper() != ch:
                sys.exit(f"error: number {num} is '{letters[num - 1]}', the saying needs '{ch}' there")
            free_by_letter[ch].remove(num)
            numbers[room - 1] = num
    # route rooms, tightest first: take a one-digit number for the letter if any
    for room, ch in sorted(((r, c) for r, c in zip(route, want) if not numbers[r - 1]),
                           key=lambda rc: rank.get(rc[0], 0)):
        pool = free_by_letter[ch]
        short = [x for x in pool if x < 10]
        pick = short[0] if short and cramped else pool[0]
        pool.remove(pick)
        numbers[room - 1] = pick
    rest = [n for v in free_by_letter.values() for n in v]
    rng.shuffle(rest)
    others = [r for r in range(1, n_rooms + 1) if not numbers[r - 1]]
    if cramped:
        others.sort(key=lambda r: rank.get(r, 0))
        rest.sort(key=lambda x: x >= 10)  # one-digit numbers first (order otherwise random)
    for r, x in zip(others, rest):
        numbers[r - 1] = x
    return numbers


def build_one(args, seed, quiet=False):
    """Build and check one maze. Returns (maze, path, wall lines, dead ends) or None."""
    say = (lambda *a: None) if quiet else print
    m = Maze(args.radius, args.algorithm, seed, sectors=not args.free,
             inner_gap=getattr(args, "inner_gap", INNER_GAP))
    path, dead = m.route()
    if not args.keep_stubs:
        nstubs, rooms, dead = m.remove_stubs()
        say(f"removed {nstubs} one-edge wall stubs -> {rooms} small rooms")
    if not args.keep_acute:
        done, skipped = m.cut_acute(54 if args.cut == '36' else 90)
        say(f"acute corners replaced by their third side: {done} (skipped: {skipped[0]} made of"
            f" two thin rhombs, {skipped[1]} notches in the outline); acute corners left: {m.acute_left()}")
    if not args.no_add:
        m.solution_pairs = [frozenset(e) for e in zip(path, path[1:])]
        before = max_clearance(m)
        n_added, after = m.add_walls(m.solution(path), spacious=args.spacious, gap=args.gap)
        say(f"walls added in spacious areas: {n_added}; widest open spot "
            f"{before:.2f} -> {after:.2f} edges from the nearest wall; "
            f"room numbers moved: {m.labels_moved}")
    lines = [simplify(l) for l in chain(m.wall_segments(), m.key)]
    if m.sector is not None:
        seq = [m.sector[c] for c in path if c != "room"]
        runs = [x for i, x in enumerate(seq) if i == 0 or x != seq[i - 1]]
        say(f"sectors along the route: {runs}")
        if runs != [0, 1, 2, 3, 4]:
            return None
    say(f"doors into the centre room: {sum(1 for e in m.tree if 'room' in e)}")
    if not quiet and not check(m, lines, m.solution(path)):
        return None
    return m, path, lines, dead


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--radius", type=float, default=13,
                    help="pentagon circumradius in tile edges (default 13)")
    ap.add_argument("--algorithm", choices=["backtracker", "wilson"], default="backtracker")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--width", type=float, default=DRAWING_WIDTH_MM,
                    help=f"width of the drawing in mm (default {DRAWING_WIDTH_MM}, fits A5)")
    ap.add_argument("--edge", type=float, default=None,
                    help="tile edge length in mm (overrides --width)")
    ap.add_argument("--inner-gap", type=float, default=INNER_GAP,
                    help=f"fifths 1-4: tiles closer than this to the star are only side branches "
                         f"(default {INNER_GAP}; 0 = off)")
    ap.add_argument("--free", action="store_true",
                    help="no sector chain: the route need not visit all five sides")
    ap.add_argument("--keep-stubs", action="store_true",
                    help="keep one-edge wall stubs (default: remove them)")
    ap.add_argument("--cut", choices=["36", "all"], default="all",
                    help="which acute corners to replace: only 36 deg, or 36 and 72 deg (default all)")
    ap.add_argument("--no-add", action="store_true",
                    help="do not add walls in spacious areas")
    ap.add_argument("--spacious", type=float, default=0.8,
                    help="open space farther than this from any wall counts as spacious (default 0.8)")
    ap.add_argument("--gap", type=float, default=0.6,
                    help="minimum gap between an added wall and any other wall (default 0.6)")
    ap.add_argument("--keep-acute", action="store_true",
                    help="keep acute wall corners (default: replace them by their third side)")
    ap.add_argument("--mode", choices=["develop", "deploy"], default="develop",
                    help="develop: tiles visible, coloured wall types, tiny numbers; "
                         "deploy: no tiles, all walls black, numbers as large as fit")
    ap.add_argument("--number-size", choices=["uniform", "fit"], default="uniform",
                    help="deploy mode: all numbers the same size, the largest that fits "
                         "everywhere (uniform, default), or each number as large as its "
                         "room allows (fit)")
    ap.add_argument("--max-number-size", type=float, default=60.0,
                    help="deploy mode: upper limit for room numbers, in pt (default 60, i.e. none)")
    ap.add_argument("--mask", help="mask file (JSON): fixes the maze and sets the shown numbers")
    ap.add_argument("--make-mask", metavar="FILE",
                    help="write a mask for this maze from --letters and --saying, and use it")
    ap.add_argument("--letters", help="60 comma-separated letters: number n -> letter n")
    ap.add_argument("--saying", help="text the route should spell (spaces/punctuation ignored)")
    ap.add_argument("--route-numbers",
                    help="with --make-mask: the numbers for the route rooms, in walking order "
                         "(e.g. from lesefolge.py); otherwise they are picked at random")
    ap.add_argument("--mask-seed", type=int, default=1,
                    help="which of the many valid masks to make (default 1)")
    ap.add_argument("--no-tint", action="store_true", help="no tile tints, walls only")
    ap.add_argument("--rooms", type=int, default=None,
                    help="try seeds from --seed upwards until exactly this many small rooms")
    ap.add_argument("--max-tries", type=int, default=2000)
    ap.add_argument("--out", default="penrose_maze.tex")
    args = ap.parse_args(argv)

    mask = None
    if args.mask:
        import json
        with open(args.mask) as f:
            mask = json.load(f)
        for k in MAZE_KEYS:
            setattr(args, k, mask["maze"].get(k, MAZE_DEFAULTS_OLD.get(k)))  # the mask fixes the maze
        args.rooms = None
        print(f"mask {args.mask}: maze fixed to " +
              ", ".join(f"{k}={getattr(args, k)}" for k in MAZE_KEYS))
    if args.make_mask and not (args.letters and args.saying):
        sys.exit("error: --make-mask needs --letters and --saying")
    if args.rooms is not None and args.keep_stubs:
        sys.exit("error: --rooms needs the stubs removed (drop --keep-stubs)")
    seed = args.seed
    for attempt in range(args.max_tries if args.rooms is not None else 1):
        result = build_one(args, seed, quiet=args.rooms is not None)
        if result and (args.rooms is None or len(result[0].room_labels) == args.rooms):
            break
        seed += 1
    else:
        sys.exit(f"error: no seed in {args.seed}..{seed - 1} gives exactly {args.rooms} rooms"
                 if args.rooms is not None else "error: self-test failed")
    if not result:
        sys.exit("error: self-test failed")
    if args.rooms is not None:
        print(f"seed {seed} gives exactly {args.rooms} rooms")
        args.seed = seed
        result = build_one(args, seed, quiet=False)
    m, path, lines, dead = result
    if args.edge is None:
        args.edge = args.width / drawing_span(m, lines)
    print(f"drawing {args.edge * drawing_span(m, lines):.1f} mm wide (tile edge {args.edge:.2f} mm)")
    on_route = route_rooms(m, path)
    print(f"rooms on the solution route ({len(on_route)}), in the order you pass them: "
          f"{', '.join(map(str, on_route))}")
    if args.make_mask:
        import json
        letters = [x.strip().upper() for x in args.letters.split(",") if x.strip()]
        m.display = ["00"] * len(m.room_labels)  # rank rooms by room for a two-digit number
        caps = fit_numbers(m, lines, args.edge, uniform=False, max_size=args.max_number_size)
        cramped = sorted(range(1, len(caps) + 1), key=lambda r: caps[r - 1][0])
        fixed = [int(x) for x in args.route_numbers.split(",")] if args.route_numbers else None
        numbers = make_mask(on_route, letters, args.saying, len(m.room_labels), args.mask_seed,
                            cramped, fixed)
        mask = {
            "about": "Room -> shown number for penrose_maze.py. 'numbers'[r-1] is the number "
                     "shown in room r; the rooms on the route, in walking order, show numbers "
                     "whose letters spell the saying. Use: penrose_maze.py --mask <this file>",
            "maze": {k: getattr(args, k) for k in MAZE_KEYS},
            "route": on_route,
            "letters": letters,
            "saying": args.saying,
            "numbers": numbers,
            "route_numbers": [numbers[r - 1] for r in on_route],
        }
        with open(args.make_mask, "w") as f:
            json.dump(mask, f, indent=1, ensure_ascii=False)
        print(f"wrote mask {args.make_mask}")
    if mask is not None:
        problems = check_mask(mask["numbers"], mask["letters"], mask["saying"], on_route)
        if on_route != mask["route"]:
            problems.insert(0, "this is not the maze the mask was made for (route differs)")
        if problems:
            sys.exit("error: mask check failed:\n  " + "\n  ".join(problems))
        m.display = [str(x) for x in mask["numbers"]]
        rn = [mask["numbers"][r - 1] for r in on_route]
        print(f"mask check passed: route numbers {', '.join(map(str, rn))} -> "
              f"{''.join(mask['letters'][x - 1] for x in rn)} = \"{mask['saying']}\"")
    stats = dict(cells=len(m.cells), dead=dead, route=len(path), on_route=on_route)
    with open(args.out, "w") as f:
        f.write(write_tex(m, lines, m.solution(path), stats, args))
    print(f"wrote {args.out}: {len(m.tiles)} rhombs ({len(m.room)} in the centre room), "
          f"{dead} dead ends, solution {len(path)} cells")


if __name__ == "__main__":
    main()
