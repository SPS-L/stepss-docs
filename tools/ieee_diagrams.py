"""Block diagrams of the IEEE models (exciters, stabilizers, limiters, governors).

Each diagram is drawn from the model's CODEGEN source in stepss-ramses
(models/<kind>/ieee/<kind>_<NAME>.txt): the blocks, their parameters, the
limits and the points where the stabilizer and the limiters can enter. The
input locations (a), (b), (c), (d) are drawn in the accent colour, because
they are what the PSS_LOC, OEL_LOC, UEL_LOC and SCL_LOC data choose between.

make_diagrams.py imports this module and adds DIAGRAMS to its own table, so
the two share one Canvas, one pair of themes and one geometry check.
"""

from __future__ import annotations

MINUS = "&#8722;"


def build(Canvas):
    """Return {stem: function(theme) -> Canvas} for every IEEE diagram."""

    class N:
        """A placed element: its bounding box."""

        def __init__(self, l, t, w, h):
            self.l, self.t, self.w, self.h = l, t, w, h

        r = property(lambda s: s.l + s.w)
        b = property(lambda s: s.t + s.h)
        cx = property(lambda s: s.l + s.w / 2)
        cy = property(lambda s: s.t + s.h / 2)

    class D(Canvas):
        R = 13          # radius of a junction

        # -- text ------------------------------------------------------------
        def acc(self, x, y, text, anchor="middle", size=11):
            """A label in the accent colour: an input location."""
            self.label(x, y, text, anchor=anchor, size=size, mono=True)
            self.parts[-1] = self.parts[-1].replace(
                f'fill="{self.t["ink"]}"', f'fill="{self.t["accent"]}" font-weight="600"')

        def sig(self, x, y, text, anchor="middle", accent=False, size=11):
            if accent:
                self.acc(x, y, text, anchor=anchor, size=size)
            else:
                self.label(x, y, text, anchor=anchor, size=size, mono=True)

        def note(self, x, y, text):
            self.label(x, y, text, anchor="start", size=11, muted=True, italic=True)

        def notes(self, x, y, lines, step=17):
            """Notes are not drawn: at page width they would shrink below a
            readable size. make_ieee_pages.py prints them under the figure."""
            self.note_lines = getattr(self, "note_lines", []) + list(lines)

        # -- elements --------------------------------------------------------
        def blk(self, x, cy, lines, w=None, h=None, accent=False, size=12, frac=False):
            """A block. frac=True draws its two lines as a fraction."""
            if isinstance(lines, str):
                lines = [lines]
            tw = max(len(_plain(s)) for s in lines) * size * 0.6
            if w is None:
                w = max(48, int(tw) + 22)
            if h is None:
                h = max(42, 18 + (size + 3) * len(lines))
            self.box(x, cy - h / 2, w, h, lines, accent=accent, size=size)
            if frac:
                yb = cy - 0.5
                self.parts.append(
                    f'<path d="M {x + w / 2 - tw / 2 - 4:.1f} {yb:.1f} L {x + w / 2 + tw / 2 + 4:.1f} {yb:.1f}" '
                    f'stroke="{self.t["ink"]}" stroke-width="1"/>')
            return N(x, cy - h / 2, w, h)

        def junc(self, x, cy, signs=None, mult=False):
            """A summing (or multiplying) junction whose left edge is at x."""
            r = self.R
            if mult:
                self.mult(x + r, cy, r)
            else:
                self.summing(x + r, cy, ("", ""), r)
            for side, s in (signs or {}).items():
                px, py = {"l": (x - 7, cy - 6), "t": (x + r + 9, cy - r - 3),
                          "b": (x + r + 9, cy + r + 12), "r": (x + 2 * r + 7, cy - 6)}[side]
                self.label(px, py, s, size=12)
            return N(x, cy - r, 2 * r, 2 * r)

        def gate(self, x, cy, kind):
            return self.blk(x, cy, [kind, "gate"], w=50, h=44, size=11)

        def lims(self, n, hi=None, lo=None):
            """Limits of a block: upper at its top right, lower at its bottom left."""
            if hi:
                self.label(n.r + 2, n.t - 3, hi, anchor="start", size=10, mono=True, muted=True)
            if lo:
                self.label(n.l + 2, n.b + 12, lo, anchor="start", size=10, mono=True, muted=True)

        # -- wiring ----------------------------------------------------------
        def poly(self, pts, arrow=True, dash=False):
            d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
            self.path(d, arrow=arrow, dash=dash)

        def link(self, a, b, text=None, accent=False):
            """a's right edge to b's left edge, both on a's centre line."""
            y = a.cy
            self.arrow(a.r, y, b.l, y)
            if text:
                self.sig(a.r + 5, y - 7, text, anchor="start", accent=accent, size=10)

        def row(self, x, cy, items, gap=30):
            """Place items left to right on one line and join them.

            An item is a list of strings (a block), "S" (a summing junction),
            "X" (a multiplier), "HV" or "LV" (a gate), or a dict with the
            key "t" (one of the above) and any of: w, h, accent, hi, lo
            (limits), sig (name of the wire into it), signs (of a junction),
            gap (before it).
            """
            nodes = []
            for i, it in enumerate(items):
                if not isinstance(it, dict):
                    it = {"t": it}
                g = it.get("gap", gap + (10 if it["t"] in ("S", "X") else 0))
                if i:
                    x += g
                t = it["t"]
                if t == "S":
                    n = self.junc(x, cy, it.get("signs"))
                elif t == "X":
                    n = self.junc(x, cy, it.get("signs"), mult=True)
                elif t in ("HV", "LV"):
                    n = self.gate(x, cy, t)
                else:
                    n = self.blk(x, cy, t, w=it.get("w"), h=it.get("h"),
                                 accent=it.get("accent", False), frac=it.get("frac", False))
                if i:
                    self.link(nodes[-1], n, it.get("sig"), it.get("sacc", False))
                self.lims(n, it.get("hi"), it.get("lo"))
                nodes.append(n)
                x = n.r
            return nodes

        def top_in(self, n, text, accent=False, length=30, dx=0, anchor="middle"):
            x = n.cx + dx
            self.arrow(x, n.t - length, x, n.t)
            self.sig(x + {"middle": 0, "end": 8, "start": -8}[anchor], n.t - length - 5,
                     text, accent=accent, anchor=anchor)

        def bot_in(self, n, text, accent=False, length=30, dx=0, anchor="middle"):
            x = n.cx + dx
            self.arrow(x, n.b + length, x, n.b)
            self.sig(x + {"middle": 0, "end": 8, "start": -8}[anchor], n.b + length + 13,
                     text, accent=accent, anchor=anchor)

        def left_in(self, n, text, length=40, accent=False):
            self.arrow(n.l - length, n.cy, n.l)
            self.sig(n.l - length - 4, n.cy + 4, text, anchor="end", accent=accent, size=12)

        def out(self, n, text, length=40):
            self.arrow(n.r, n.cy, n.r + length, n.cy)
            self.label(n.r + length + 5, n.cy + 4, text, anchor="start", size=12, mono=True)

        def start(self, x, cy, text):
            self.label(x, cy + 4, text, anchor="start", size=12, mono=True)

        def gates(self, x, cy, letter, gap=30, first=None, sig=None):
            """HV gate (UEL, SCL from below) and LV gate (OEL, SCL from above)."""
            hv, lv = self.row(x, cy, ["HV", "LV"], gap=gap)
            self.bot_in(hv, f"VUEL, VSCL ({letter})", accent=True)
            self.top_in(lv, f"VOEL, VSCL ({letter})", accent=True)
            return hv, lv

        def front(self, x, cy, vs="VS", lim="(a)", fb=True, gap=30):
            """VT, IT to the voltage error: compensation, transducer and the
            junctions for the reference, the stabilizer and the limiters at (a).
            Returns the junction nodes [ref, (pss), (lim)]."""
            self.start(x, cy, "VT, IT")
            items = [["Load compensation", "VC1 = |VT + (RC + jXC)·IT|"],
                     {"t": ["1", "1 + sTR"], "frac": True},
                     {"t": "S", "sig": "VC",
                      "signs": {"l": MINUS, "t": "+", **({"b": MINUS} if fb else {})}}]
            if vs:
                items.append({"t": "S", "signs": {"t": "+"}})
            if lim:
                items.append({"t": "S", "signs": {"t": "+"}})
            nodes = self.row(x + 56, cy, items, gap=gap)
            self.arrow(x + 50, cy, x + 56, cy)
            self.top_in(nodes[2], "VREF")
            js = nodes[2:]
            k = 1
            if vs:
                self.top_in(js[k], vs, accent="(" in vs)
                k += 1
            if lim:
                n = js[k]
                self.arrow(n.cx, n.t - 64, n.cx, n.t)
                self.acc(n.cx - 10, n.t - 69, "VOEL, VUEL, VSCL " + lim, anchor="start")
            return js

        def feedback(self, frm, to, lane, lines=None, tap=True, sig=None, bx=None):
            """From the point frm down to the lane, left, then up into to."""
            fx, fy = frm
            if tap:
                self.dot(fx, fy)
            if lines is None:
                self.poly([(fx, fy), (fx, lane), (to.cx, lane), (to.cx, to.b)])
                return None
            bw = max(60, int(max(len(_plain(s)) for s in lines) * 7.2) + 22)
            cx = bx if bx is not None else (fx + to.cx) / 2
            n = self.blk(cx - bw / 2, lane, lines, w=bw)
            self.poly([(fx, fy), (fx, lane), (n.r, lane)])
            self.poly([(n.l, lane), (to.cx, lane), (to.cx, to.b)])
            if sig:
                self.sig((n.l + to.cx) / 2, lane - 7, sig, size=10)
            return n

        def fbin(self, to, lane, lines, bx, inp, sig=None, frac=True):
            """A feedback block on a lane between rows: its input is the named
            signal arriving from the right, its output goes up into to."""
            n = self.blk(bx, lane, lines, frac=frac and len(lines) == 2)
            self.arrow(n.r + 36, lane, n.r, lane)
            self.label(n.r + 40, lane + 4, inp, anchor="start", size=11, mono=True)
            self.poly([(n.l, lane), (to.cx, lane), (to.cx, to.b)])
            if sig:
                self.sig(n.l - 6, lane - 7, sig, anchor="end", size=10)
            return n

        def render(self):
            self.parts = ['<g transform="translate(0 32)">'] + self.parts + ["</g>"]
            self.maxy += 32
            return super().render()

        def under(self, s, tx, y, lines, sig=None, drop=88):
            """A feedback block under junction s: fed from the tap at x = tx on
            the line y, its output rises into s from below."""
            lane = y + drop
            n = self.blk(s.cx - 70, lane, lines, w=tx - 22 - (s.cx - 70))
            self.dot(tx, y)
            self.poly([(tx, y), (tx, lane), (n.r, lane)])
            self.arrow(s.cx, n.t, s.cx, s.b)
            if sig:
                self.sig(s.cx + 6, n.t - 8, sig, anchor="start", size=10)
            return n

        def wrap(self, a, b, y):
            """End of one row (a) to the start of the next (b), through y."""
            self.poly([(a.r, a.cy), (a.r + 16, a.cy), (a.r + 16, y),
                       (b.l - 18, y), (b.l - 18, b.cy), (b.l, b.cy)])

    D.N = N
    from ieee_exc import exciters
    from ieee_slots import slots
    from ieee_tor import governors
    pid = "PID: KPR + KIR/s + s·KDR / (1 + s·TDR), with the output limits shown in the diagram."
    extra = {s: [pid] for s in ("exc-dc4c", "exc-ac3c", "exc-ac7c", "exc-ac8c", "exc-ac9c")}
    extra["exc-ac11c"] = [
        "PID: (KPA + KPA / (s·TIA))·(1 + s·KB·TB / (KB + s·TB)). The UEL regulator is the same with KPU and TIU.",
        "PI of the OEL regulator: KPO + KPO / (s·TIO).",
        "Each regulator output is limited to [VRMIN, VRMAX], and to [VRSMIN, VRSMAX] on the stabilizer path."]
    for s in ("oel-oel2c", "scl-scl2c"):
        extra[s] = ["PID: KPoel + KIoel/s + s·KDoel / (1 + s·TDoel), with the output limits shown in the diagram."]
    extra["scl-scl2c"].append("The UEL PID is the same with KPuel, KIuel, KDuel and TDuel.")

    def with_notes(fn, lines):
        def g(t):
            c = fn(t)
            c.notes(14, 0, lines)
            return c
        return g

    out = {}
    for group in (exciters, slots, governors):
        for stem, fn in group(D, MINUS).items():
            out[stem] = with_notes(fn, extra[stem]) if stem in extra else fn
    return out


def _plain(s):
    import re
    return re.sub(r"&#\d+;", "x", s)
