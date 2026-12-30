"""Governor diagrams. See ieee_diagrams.py."""

TM = "ω is the rotor speed (pu) and Δω = ω − 1 its deviation. The torque applied to the machine is Tm = Pm / ω."


def DB(datum):
    return (f"Deadband: the output is zero while the input is within ±{datum}. "
            f"Outside, it is the input reduced by {datum} in magnitude.")


CURVE = "Five-point curves are extended linearly beyond their first and last points."


def governors(D, M):
    def fr(a, b, **kw):
        return {"t": [a, b], "frac": True, **kw}

    def S(signs, **kw):
        return {"t": "S", "signs": signs, **kw}

    def lim(hi, lo, **kw):
        return {"t": ["Limit"], "hi": hi, "lo": lo, **kw}

    def width(lines, size=12):
        if isinstance(lines, str):
            lines = [lines]
        import ieee_diagrams
        return max(48, int(max(len(ieee_diagrams._plain(s)) for s in lines) * size * 0.6) + 22)

    def back(c, frm, to, lane, items, tap=True, sig=None):
        """From the point frm down to the lane, then right to left through
        the items (each lines, or (lines, frac)), and up into to."""
        fx, fy = frm
        if tap:
            c.dot(fx, fy)
        x = fx - 34
        prev = None
        nodes = []
        for it in items:
            lines, frac = it if isinstance(it, tuple) else (it, False)
            w = width(lines)
            n = c.blk(x - w, lane, lines, frac=frac)
            if prev is None:
                c.poly([(fx, fy), (fx, lane), (n.r, lane)])
            else:
                c.arrow(prev.l, lane, n.r, lane)
            prev = n
            nodes.append(n)
            x = n.l - 30
        c.poly([(prev.l, lane), (to.cx, lane), (to.cx, to.b if lane > to.cy else to.t)])
        if sig:
            c.sig(to.cx + 6, (to.b if lane > to.cy else to.t) + (14 if lane > to.cy else -6), sig,
                  anchor="start", size=10)
        return nodes

    def stages(c, x, y, blocks, gains, drop=80, out="Pm", sigs=None):
        """Turbine stages in a row; each output through its gain to a sum."""
        n = c.row(x, y, blocks, gap=50)
        bus = y + drop + 70
        taps = []
        for i, b in enumerate(n):
            tx = b.r + 18
            if i + 1 < len(n):
                taps.append(tx)
            else:
                c.poly([(b.r, y), (tx, y)], arrow=False)
                taps.append(tx)
            c.dot(tx, y)
            if sigs:
                c.sig(tx + 4, y - 7, sigs[i], anchor="start", size=10)
        s = c.junc(taps[-1] + 60, bus, {})
        for tx, g in zip(taps, gains):
            if g:
                gb = c.blk(tx - width(g) / 2, y + drop, [g])
                c.arrow(tx, y, tx, gb.t)
                c.poly([(tx, gb.b), (tx, bus)], arrow=False)
            else:
                c.poly([(tx, y), (tx, bus)], arrow=False)
        c.arrow(taps[0], bus, s.l, bus)
        c.out(s, out, 40)
        return n, s

    # ------------------------------------------------------------ steam
    def tgov1(t):
        c = D(600, 100, t)
        y = 80
        c.start(14, y, "Δω")
        n = c.row(64, y, [S({"l": M, "t": "+"}), {"t": ["1/R"]},
                          fr("1", "1 + sT1", hi="VMAX", lo="VMIN"), fr("1 + sT2", "1 + sT3"),
                          S({"l": "+", "b": M}, sig="Pt")])
        c.arrow(40, y, 64, y)
        c.top_in(n[0], "Ref")
        c.bot_in(n[-1], "Dt·Δω")
        c.out(n[-1], "Pm", 40)
        c.notes(14, 0, ["The valve lag 1/(1 + sT1) has non-windup limits.", TM])
        return c

    def ieeesgo(t):
        c = D(600, 100, t)
        y = 70
        c.start(14, y, "Δω")
        n = c.row(50, y, [fr("K1·(1 + sT2)", "1 + sT1"), fr("1", "1 + sT3"),
                          S({"l": M, "t": "+"}), lim("PMAX", "PMIN")])
        c.arrow(40, y, 50, y)
        c.top_in(n[2], "P0")
        y2 = 200
        st, s = stages(c, 110, y2, [fr("1", "1 + sT4"), fr("K2", "1 + sT5"), fr("K3", "1 + sT6")],
                       ["1 − K2", "1 − K3", None])
        c.wrap(n[-1], st[0], y + 60)
        c.notes(14, 0, [TM])
        return c

    def ieeeg1_body(c, x, y, top="Pref"):
        n = c.row(x, y, [["Deadband", "db1"], fr("K·(1 + sT2)", "1 + sT1"),
                         S({"l": M, "t": "+", "b": M}), {"t": ["1/T3"]},
                         lim("Uo", "Uc"), fr("1", "s", hi="Pmax", lo="Pmin")])
        c.arrow(x - 10, y, x, y)
        s = n[2]
        tx = n[-1].r + 16
        c.feedback((tx, y), s, y + 70)
        c.sig(tx + 4, y - 7, "P", anchor="start", size=10)
        y2 = y + 150
        st, _ = stages(c, 110, y2, [fr("1", "1 + sT4"), fr("1", "1 + sT5"), fr("1", "1 + sT6"),
                                    fr("1", "1 + sT7")],
                       ["K1 + K2", "K3 + K4", "K5 + K6", "K7 + K8"])
        c.wrap(D.N(tx - 16, y - 1, 0, 2), st[0], y + 100)
        return s

    def ieeeg1(t):
        c = D(600, 100, t)
        y = 70
        c.start(14, y, "Δω")
        s = ieeeg1_body(c, 50, y)
        c.top_in(s, "Pref")
        c.notes(14, 0, ["Uo and Uc limit the valve opening and closing rates. The valve position has the non-windup limits Pmax and Pmin.",
                          DB("db1"), TM])
        return c

    def ieeeg1_lcfb1(t):
        c = D(600, 100, t)
        y0, y = 60, 210
        c.start(14, y0, "PE")
        r = c.row(50, y0, [fr("1", "1 + sTpelec"), S({"l": M, "t": "+", "b": "+"}),
                           ["Deadband", "db"], lim("emax", "−emax"),
                           {"t": ["Kp + Ki/s"], "hi": "Irmax", "lo": "−Irmax"},
                           lim("Irmax", "−Irmax"), S({"l": "+", "t": "+"}, sig="dPr")])
        c.arrow(40, y0, 50, y0)
        c.top_in(r[1], "Pmwset")
        c.bot_in(r[1], "fb·(1 − ω)")
        c.top_in(r[-1], "Pref")
        c.start(14, y, "Δω")
        s = ieeeg1_body(c, 50, y)
        lane = y - 52
        c.poly([(r[-1].r, y0), (r[-1].r + 16, y0), (r[-1].r + 16, lane), (s.cx, lane), (s.cx, s.t)])
        c.notes(14, 0, ["LCFB1: the deadband db is followed by the error limit ±emax. The integrator and the output are limited to ±Irmax, without windup.",
                          "Uo and Uc limit the valve opening and closing rates. The valve position has the non-windup limits Pmax and Pmin.",
                          DB("db1") + " The deadband db of LCFB1 works in the same way.", TM])
        return c

    # ------------------------------------------------------------ gas
    def gast(t):
        c = D(600, 100, t)
        y = 70
        c.start(14, y, "Δω")
        n = c.row(50, y, [{"t": ["1/R"]}, S({"l": M, "t": "+"}), {"t": "LV", "gap": 50},
                          fr("1", "1 + sT1", hi="VMAX", lo="VMIN", gap=120), fr("1", "1 + sT2"),
                          S({"l": "+", "b": M}, sig="Pt", gap=56)])
        c.arrow(40, y, 50, y)
        c.top_in(n[1], "LR")
        tx = n[4].r + 18
        back(c, (tx, y), n[2], y + 90, [(["1", "1 + sT3"], True), ["AT + KT·(AT − x)"]])
        c.bot_in(n[-1], "DTURB·Δω")
        c.out(n[-1], "Pm", 40)
        c.notes(14, 0, ["The fuel demand cannot exceed the load limit AT + KT·(AT − x), where x is the measured turbine power. The low value (LV) gate passes the lower of the two.",
                          "The fuel valve lag has the non-windup limits VMAX and VMIN.", TM])
        return c

    def power_loop(c, y, kp="Kmwp", ki="Kmwi"):
        c.start(14, y, "PE")
        r = c.row(50, y, [fr("1", "1 + sTp"), S({"l": M, "t": "+"}),
                          {"t": [f"{kp} + {ki}/s"], "hi": "rfmax", "lo": "rfmin"}])
        c.arrow(40, y, 50, y)
        c.top_in(r[1], "MWset")
        c.out(r[-1], "rf", 40)
        return r

    def cigre_main(c, y1):
        """Rows of the CIGRE gas turbine: power loop, governor, select,
        fuel and turbine, acceleration and temperature controllers."""
        y0 = y1 - 110
        power_loop(c, y0)
        c.start(14, y1, "Δω")
        g = c.row(64, y1, [S({"l": M, "t": "+", "b": M}), ["Deadband", "dbd"],
                           lim("errlim", "−errlim"),
                           {"t": ["Kpg + Kig/s + s·Kdg/(1 + sTdg)"], "hi": "maxf", "lo": "minf"},
                           {"t": ["Low value", "select"], "sig": "yg", "gap": 46, "h": 64},
                           fr("1", "1 + sTv", hi="Vmax", lo="Vmin", sig="fsr", gap=46)])
        c.arrow(40, y1, 64, y1)
        c.top_in(g[0], "Lset + rf")
        c.bot_in(g[0], "Rp·PE + Rv·fsr")
        sel = g[4]
        c.top_in(sel, "ya", dx=-20)
        c.top_in(sel, "yt", dx=20)
        y2 = y1 + 110
        t = c.row(110, y2, [{"t": "X"}, S({"l": "+", "b": M}, sig="h"), {"t": ["Kt"]},
                            fr("1 + sTtn1 + s²·Ttn2", "1 + sTtd1 + s²·Ttd2")])
        c.wrap(g[-1], t[0], y1 + 60)
        c.bot_in(t[0], "ω^Fm", length=34)
        c.bot_in(t[1], "Wfo", length=34)
        c.out(t[-1], "Pgt", 40)
        y3 = y2 + 135
        c.start(14, y3, "Δω")
        a = c.row(50, y3, [fr("s", "1 + sTa"), S({"l": M, "t": "+"}),
                           {"t": ["Kpa + Kia/s"], "hi": "maxf", "lo": "minf"}])
        c.arrow(40, y3, 50, y3)
        c.top_in(a[1], "aset")
        c.out(a[-1], "ya", 40)
        y4 = y3 + 90
        c.start(14, y4, "h")
        h = c.row(50, y4, [{"t": ["÷ F(ω)"]}, fr("1 + sTn", "1 + sTd"), fr("1", "1 + sTthcp"),
                           S({"l": M, "t": "+"}), {"t": ["Kpt + Kit/s"], "hi": "maxf", "lo": "minf"}])
        c.arrow(40, y4, 50, y4)
        c.top_in(h[3], "Tlimit")
        c.out(h[-1], "yt", 40)
        return t

    CIGRE_NOTES = [
        "F(ω) is a five-point curve of the speed, extended linearly beyond its first and last points.",
        DB("dbd") + " The error is then limited to ±errlim."]

    def cigre_gt(t):
        c = D(600, 100, t)
        tt = cigre_main(c, 180)
        c.notes(14, 0, CIGRE_NOTES + ["Pm = Pgt. " + TM])
        return c

    def cigre_ccpp(t):
        c = D(600, 100, t)
        cigre_main(c, 180)
        y5 = c.maxy + 60
        c.start(14, y5, "Pgt")
        s = c.row(56, y5, [["Heat F(Pgt)"], S({"l": "+", "t": "+", "b": M}),
                           fr("1", "sTdrum"), {"t": ["Pt = Pd − Km·(qt + qb)²"], "sig": "Pd"},
                           {"t": "X", "sig": "Pt"}, fr("1 + sTns", "1 + sTds", sig="qt")])
        c.arrow(46, y5, 56, y5)
        c.top_in(s[1], "Qs")
        c.bot_in(s[1], "qt + qb", length=34)
        c.out(s[-1], "Pst", 40)
        y6 = y5 + 110
        c.start(14, y6, "Pt")
        p = c.row(56, y6, [S({"l": "+", "t": M}), {"t": ["Kps + Kis/s"], "hi": "1", "lo": "0"},
                           fr("1", "1 + sTvs", hi="1", lo="0")])
        c.arrow(36, y6, 56, y6)
        c.top_in(p[0], "Prefs")
        c.poly([(p[-1].r, y6), (s[4].cx, y6), (s[4].cx, s[4].b)])
        c.sig(p[-1].r + 5, y6 - 7, "vs", anchor="start", size=10)
        c.notes(14, 0, CIGRE_NOTES + [
            "Steam side: Pt is the pressure at the turbine inlet and the bypass flow is qb = Bv·√Pt. The heat F(Pgt) is a five-point curve, extended linearly beyond its first and last points.",
            "Pm = (1 − KST)·Pgt + KST·Pst. " + TM])
        return c

    def gt1(t):
        c = D(600, 100, t)
        y0, y1 = 70, 180
        power_loop(c, y0)
        c.start(14, y1, "−Δω")
        g = c.row(56, y1, [["Deadband", "dbd"], {"t": ["D"]}, S({"l": "+", "t": "+", "b": M}),
                           {"t": ["Limit"], "hi": "±lim1 or ±lim2"},
                           {"t": ["Kpg + Kig/s + s·Kdg/(1 + sTdg)"], "hi": "gmax", "lo": "minf"},
                           {"t": ["LV", "gate"], "sig": "yg", "gap": 46, "w": 50, "h": 44},
                           fr("1", "1 + sTv", hi="Vmax", lo="Vmin", sig="fsr", gap=46)])
        c.arrow(46, y1, 56, y1)
        c.top_in(g[2], "Lset + rf")
        c.bot_in(g[2], "PE")
        c.top_in(g[5], "yt")
        y2 = y1 + 110
        tr = c.row(110, y2, [{"t": "X"}, S({"l": "+", "b": M}, sig="h"), {"t": ["Kt"]},
                             fr("1 + sTtn1 + s²·Ttn2", "1 + sTtd1 + s²·Ttd2")])
        c.wrap(g[-1], tr[0], y1 + 60)
        c.bot_in(tr[0], "ω", length=34)
        c.bot_in(tr[1], "Wfo", length=34)
        c.out(tr[-1], "Pm", 40)
        y3 = y2 + 120
        c.start(14, y3, "h")
        h = c.row(50, y3, [{"t": ["÷ F"]}, fr("1 + sTn", "1 + sTd"), fr("1", "1 + sTthcp"),
                           S({"l": M, "t": "+"}), {"t": ["Kpt + Kit/s"], "hi": "tmax", "lo": "minf"}])
        c.arrow(40, y3, 50, y3)
        c.top_in(h[3], "Tlimit")
        c.out(h[-1], "yt", 40)
        c.notes(14, 0, [
            "The governor input is limited to ±lim2 while |Δω| > del, to ±lim1 otherwise.",
            DB("dbd"),
            "The temperature limit is Tlimit = 1/Kt + Wfo. The upper limit of the temperature controller is tmax = Tlimit·F and that of the governor gmax = tmax + 0.025. The lower limit of both is minf.",
            "F = [(a1 − a2·(Temp − To))·(1 + a3·x + a4·x² + a5·x³)/uo + Kt·Wfo] / [(1 + Kt·Wfo)·ω],",
            "with x = ω·√((273.15 + To)/(273.15 + Temp)) − 1 and uo the value of the cubic in x at ω = 1.",
            TM])
        return c

    def ggov1(t):
        c = D(600, 100, t)
        y0, y1 = 70, 190
        c.start(14, y0, "PE")
        r = c.row(50, y0, [fr("1", "1 + sTpelec"), S({"l": M, "t": "+"}),
                           {"t": ["Kimw/s"], "hi": "1.1·r", "lo": "−1.1·r"}, S({"l": "+", "t": "+"})])
        c.arrow(40, y0, 50, y0)
        c.top_in(r[1], "Pmwset")
        c.top_in(r[-1], "Pref")
        c.start(14, y1, "Δω")
        g = c.row(64, y1, [S({"l": M, "t": "+", "b": M}), ["Deadband", "db"],
                           lim("maxerr", "minerr"),
                           {"t": ["Kpgov + Kigov/s + s·Kdgov/(1 + sTdgov)"]},
                           {"t": ["Low value", "select"], "sig": "fsrn", "gap": 50, "h": 64},
                           lim("vmax", "vmin")])
        c.arrow(40, y1, 64, y1)
        lane = y1 - 52
        c.poly([(r[-1].r, y0), (r[-1].r + 16, y0), (r[-1].r + 16, lane), (g[0].cx, lane), (g[0].cx, g[0].t)])
        c.bot_in(g[0], "r·(PE, valve stroke or fsr)", anchor="start")
        c.top_in(g[4], "fsra", dx=-20)
        c.top_in(g[4], "fsrt", dx=20)
        y2 = y1 + 120
        a = c.row(110, y2, [S({"l": "+", "b": M}), {"t": ["1/Tact"]}, lim("ropen", "rclose"),
                            fr("1", "s"), {"t": "X", "sig": "s3"}, S({"l": "+", "b": M}, sig="wf"),
                            ["Engine delay", "e^(−sTeng)"], fr("Kturb·(1 + sTc)", "1 + sTb"),
                            S({"l": "+", "b": M})])
        c.wrap(g[-1], a[0], y1 + 60)
        c.sig(g[-1].r + 5, y1 - 7, "fsr", anchor="start", size=10)
        tx = a[3].r + 14
        c.feedback((tx, y2), a[0], y2 + 64)
        c.bot_in(a[4], "ω^flag", length=40)
        c.bot_in(a[5], "wfnl", length=40)
        c.bot_in(a[-1], "Dm·Δω", length=40)
        c.out(a[-1], "Pm", 30)
        y3 = y2 + 140
        c.start(14, y3, "wf·ω^Dm")
        l = c.row(84, y3, [fr("1 + sTsa", "1 + sTsb"), fr("1", "1 + sTfload"),
                           S({"l": M, "t": "+"}), {"t": ["Kpload + Kiload/s"]},
                           {"t": ["Rate limits", "rup, rdown"], "hi": "1"}])
        c.arrow(74, y3, 84, y3)
        c.top_in(l[2], "Ldref/Kturb + wfnl")
        c.out(l[-1], "fsrt", 40)
        y4 = y3 + 90
        c.start(14, y4, "Δω")
        ac = c.row(50, y4, [fr("s", "1 + sTa"), S({"l": M, "t": "+"}), {"t": ["Ka·Tacc"]},
                            S({"l": "+", "b": "+"})])
        c.arrow(40, y4, 50, y4)
        c.top_in(ac[1], "aset")
        c.bot_in(ac[-1], "fsr/(1 + sTacc), Tacc = 0.02 s", anchor="start")
        c.out(ac[-1], "fsra", 40)
        c.notes(14, 0, [
            "The droop r acts on the electrical power PE (rselect = 1), the valve stroke (rselect = −1) or the fuel demand fsr (rselect = −2). With rselect = 0 the governor is isochronous (no droop).",
            "While the governor or the load limiter is not selected, its integral term follows fsr, so that it takes over without a jump.",
            "With Dm &lt; 0 the load limiter input is wf·ω^Dm, which reduces the fuel flow at low speed. With Dm > 0 the damping term Dm·Δω is subtracted from Pm instead.",
            DB("db"), TM])
        return c

    # ------------------------------------------------------------ hydro
    def servo(c, x, y, lead):
        """lead items, then the servo, gate integrator and backlash to g.
        Returns the nodes and the x of the gate tap."""
        n = c.row(x, y, lead + [fr("1", "Tg·(1 + sTp)", hi="VELop", lo="VELcl"),
                                fr("1", "s", hi="Pmax", lo="Pmin"), ["Backlash", "db2"]])
        return n, n[-1].r + 16

    def water(c, x, y, sig="g"):
        n = c.row(x, y, [["Gate curve", "gv(g)"],
                         {"t": ["Water column", "h = (q/gv)² − β·Δω", "Tw·dq/dt = Ho − h"], "sig": "gv"},
                         {"t": ["At·h·(q − qnl)", "− Dt·Δω·g"]}])
        c.out(n[-1], "Pm", 40)
        return n

    HNOTES = ["q is the water flow and h the head at the turbine.",
              "The curve gv(g) between the gate g and the effective gate gv has five points and is extended linearly beyond them. Points on the line gv = g remove its effect.",
              "The head is h = (q/gv)² − beta·Δω and the turbine power Pm = At·h·(q − qnl) − Dt·Δω·g.",
              "The gate position has the non-windup limits Pmin and Pmax. Its velocity is limited to VELcl (closing) and VELop (opening).",
              "Backlash: the gate g does not move while the servo position is within db2/2 of it. Beyond that it follows at a distance of db2/2. db2 = 0 removes the backlash.",
              DB("db1"), TM]

    def hydro(t, lead, fb=None, droop="Rp·(Fpe·PE/(1 + sTt) + (1 − Fpe)·u)", pid=None):
        c = D(600, 100, t)
        y, y2 = 80, 230
        c.start(14, y, "Δω")
        items = [["Deadband", "db1"]] + lead
        n = c.row(50, y, items)
        c.arrow(40, y, 50, y)
        s = [m for m, it in zip(n, items) if isinstance(it, dict) and it.get("t") == "S"][0]
        c.top_in(s, "Pref")
        if droop:
            c.bot_in(s, droop, anchor="end")
        y1 = y
        u = n[-1]
        sv, tx = servo(c, 110, y2 - 0, [S({"l": "+", "b": M}, gap=30)])
        c.wrap(u, sv[0], y1 + 70)
        c.sig(u.r + 5, y1 - 7, "u", anchor="start", size=10)
        c.feedback((tx, y2), sv[0], y2 + 60)
        c.sig(tx + 4, y2 - 7, "g", anchor="start", size=10)
        w = water(c, tx + 30, y2)
        c.arrow(sv[-1].r, y2, w[0].l, y2)
        c.notes(14, 0, HNOTES)
        return c

    def hgov_pid(t):
        return hydro(t, [fr("1", "1 + sTd"), S({"l": M, "t": "+", "b": M}),
                         {"t": ["Kp + Ki/s + s·Kd/(1 + sTf)"]}])

    def hgov_dd(t):
        return hydro(t, [fr("1", "1 + sTd"), ["1 + s·Kd/(1 + sTf) + s²·Kd/(1 + sTf)²"],
                         S({"l": M, "t": "+", "b": M}), {"t": ["Ki/s"]}])

    def hgov_ll(t):
        return hydro(t, [fr("1", "1 + sTd"), fr("1 + sT1", "1 + sT2"), fr("1 + sT3", "1 + sT4"),
                         fr("1 + sT5", "1 + sT6"), S({"l": M, "t": "+", "b": M}), {"t": ["Ki/s"]}])

    def hgov_mh(t):
        c = D(600, 100, t)
        y = 80
        c.start(14, y, "Δω")
        n, tx = servo(c, 50, y, [["Deadband", "db1"], S({"l": M, "t": "+", "b": M})])
        c.arrow(40, y, 50, y)
        c.top_in(n[1], "Pref")
        back(c, (tx, y), n[1], y + 80, [["Rp + Rt·sTr/(1 + sTr)"]])
        c.sig(tx + 4, y - 7, "g", anchor="start", size=10)
        y2 = 230
        w = water(c, 110, y2)
        c.wrap(D.N(tx - 16, y - 1, 0, 2), w[0], y + 115)
        c.notes(14, 0, HNOTES)
        return c

    def hgov_pid_kaplan(t):
        c = D(600, 100, t)
        y, y2, y3 = 80, 230, 360
        c.start(14, y, "Δω")
        n = c.row(50, y, [["Deadband", "db1"], fr("1", "1 + sTd"), S({"l": M, "t": "+", "b": M}),
                          {"t": ["Kp + Ki/s + s·Kd/(1 + sTf)"]}])
        c.arrow(40, y, 50, y)
        c.top_in(n[2], "Pref")
        c.bot_in(n[2], "Rp·(Fpe·PE/(1 + sTt) + (1 − Fpe)·u)")
        sv, tx = servo(c, 110, y2, [S({"l": "+", "b": M})])
        c.wrap(n[-1], sv[0], y + 70)
        ux = n[-1].r + 16
        c.sig(n[-1].r + 5, y - 7, "u", anchor="start", size=10)
        c.feedback((tx, y2), sv[0], y2 + 60)
        c.sig(tx + 4, y2 - 7, "g", anchor="start", size=10)
        k = c.row(tx + 30, y2, [["Flow curve", "qg(g)"], {"t": "X"},
                                {"t": ["Water column", "h = (q/gv)²", "Tw·dq/dt = Ho − h"], "sig": "gv"},
                                {"t": ["q·h·(eff(g) − Keff·(bs − b)²)", "− Dt·Δω·g"]}])
        c.arrow(sv[-1].r, y2, k[0].l, y2)
        c.out(k[-1], "Pm", 40)
        c.start(14, y3, "u")
        b = c.row(50, y3, [["Blade setting", "bs(u)"], fr("1", "1 + sTblade", sig="bs")])
        c.arrow(32, y3, 50, y3)
        c.poly([(b[-1].r, y3), (k[1].cx, y3), (k[1].cx, k[1].b)])
        c.sig(b[-1].r + 5, y3 - 7, "b", anchor="start", size=10)
        c.notes(14, 0, [
            "q is the water flow and h the head at the turbine. The flow coefficient qg(g), the blade setting bs(u) and the efficiency eff(g) are five-point curves of the gate g or of the gate command u, extended linearly beyond their first and last points.",
            "Backlash: the gate g does not move while the servo position is within db2/2 of it. Beyond that it follows at a distance of db2/2. db2 = 0 removes the backlash.",
            "The gate position has the non-windup limits Pmin and Pmax. Its velocity is limited to VELcl (closing) and VELop (opening).", DB("db1"), TM])
        return c

    def hygov(t):
        c = D(600, 100, t)
        y, y2 = 80, 220
        c.start(14, y, "Δω")
        n = c.row(64, y, [S({"l": M, "t": "+", "b": M}), fr("1", "1 + sTf"), fr("1 + sTr", "r·Tr"),
                          lim("VELM", "−VELM"), fr("1", "s", hi="Gmax", lo="Gmin")])
        c.arrow(40, y, 64, y)
        c.top_in(n[0], "R·Po")
        tx = n[-1].r + 16
        back(c, (tx, y), n[0], y + 80, [["R"]])
        c.sig(tx + 4, y - 7, "c", anchor="start", size=10)
        w = c.row(110, y2, [fr("1", "1 + sTg"),
                            {"t": ["Water column", "h = (q/g)²", "Tw·dq/dt = 1 − h"], "sig": "g"},
                            {"t": ["At·h·(q − qnl)", "− Dturb·Δω·g"]}])
        c.wrap(D.N(tx - 16, y - 1, 0, 2), w[0], y + 110)
        c.out(w[-1], "Pm", 40)
        c.notes(14, 0, ["q is the water flow and h the head at the turbine.",
                        "The gate position c has the non-windup limits Gmin and Gmax. Its velocity is limited to ±VELM.",
                              "Po is the gate opening at the initial operating point. " + TM])
        return c

    def degov1(t):
        c = D(600, 100, t)
        y = 80
        c.start(14, y, "Δω")
        n = c.row(64, y, [S({"l": M, "t": "+", "b": M}), fr("1 + sT3", "1 + sT1 + s²·T1·T2"),
                          fr("K·(1 + sT4)", "1 + sT6"), fr("1", "1 + sT5"),
                          fr("1", "s", hi="TMAX", lo="TMIN"), ["Dead time", "e^(−sTD)"]])
        c.arrow(40, y, 64, y)
        c.top_in(n[0], "REF")
        tx = n[4].r + 15
        c.dot(tx, y)
        k = c.blk(tx - 300, y + 90, ["R·PE/(1 + sTE) (SWM = 1)", "or R·actuator output (SWM = 0)"])
        c.poly([(tx, y), (tx, y + 90), (k.r, y + 90)])
        c.poly([(k.l, y + 90), (n[0].cx, y + 90), (n[0].cx, n[0].b)])
        c.out(n[-1], "Tm", 40)
        c.notes(14, 0, ["The actuator integrator has the non-windup limits TMIN and TMAX.",
                          "The engine dead time TD is represented by a second-order Padé approximation.",
                          "ω is the rotor speed (pu) and Δω = ω − 1 its deviation. The output is the torque Tm applied to the machine, and Pm = Tm·ω."])
        return c

    return {
        "tor-tgov1": tgov1, "tor-ieesgo": ieeesgo, "tor-ieeeg1": ieeeg1, "tor-ieeeg1_lcfb1": ieeeg1_lcfb1,
        "tor-gast": gast, "tor-gt1": gt1, "tor-ggov1": ggov1, "tor-cigre_gt": cigre_gt,
        "tor-cigre_ccpp": cigre_ccpp,
        "tor-hygov": hygov, "tor-hgov_mh": hgov_mh, "tor-hgov_pid": hgov_pid, "tor-hgov_dd": hgov_dd,
        "tor-hgov_ll": hgov_ll, "tor-hgov_pid_kaplan": hgov_pid_kaplan, "tor-degov1": degov1,
    }
