"""Table Kings picture (Dec 2026): black poster like the 'EPL table' reference Amisha sent.
League logo + huge league name top left, full table on the left (P / club / P / GD / Pts), green squares for the
top places, yellow points; on the right the LEADER's crest, big with a glow (no real player photos), and the
leader's name and points. Thin footer with the Table Kings mark.  render_tk(lg, rows, fetch) -> RGB 2160x2700."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageStat
import poster as P

K = 2
W, H = 1080, 1350
def s(v): return int(round(v * K))
def FT(name, size): return P.F(name, max(6, s(size)))

BLACK = "InterDisplay-Black.otf"; COND = "BarlowCondensed-ExtraBold.ttf"; CONDB = "BarlowCondensed-Bold.ttf"
YEL = (255, 222, 0); WHITE = (255, 255, 255); GREEN = (22, 150, 60); ORANGE = (230, 120, 20); RED = (200, 40, 40)
NAME = {"eng.1": "PREMIER LEAGUE", "esp.1": "LALIGA", "ita.1": "SERIE A", "ger.1": "BUNDESLIGA", "fra.1": "LIGUE 1",
        "ksa.1": "SAUDI PRO LEAGUE", "tur.1": "SÜPER LIG", "uefa.champions": "CHAMPIONS LEAGUE",
        "uefa.europa": "EUROPA LEAGUE", "uefa.europa.conf": "CONFERENCE LEAGUE"}
ZONES = {"eng.1": (4, 5, 3), "esp.1": (4, 5, 3), "ita.1": (4, 5, 3), "ger.1": (4, 5, 3), "fra.1": (3, 4, 2),
         "ksa.1": (3, 0, 3), "tur.1": (2, 3, 3), "uefa.champions": (8, 24, 0), "uefa.europa": (8, 24, 0), "uefa.europa.conf": (8, 24, 0)}


def _bg():
    im = Image.new("RGB", (s(W), s(H)), (10, 10, 12)); d = ImageDraw.Draw(im)
    for y in range(0, s(H), 2):
        t = y / s(H); v = int(12 + 10 * (1 - abs(t - .4)))
        d.line([(0, y), (s(W), y)], fill=(v, v, v + 2), width=2)
    for x in range(-s(1400), s(W), s(26)):
        d.line([(x, s(H)), (x + s(1400), 0)], fill=(18, 18, 21), width=s(2))
    return im.convert("RGBA")


def _logo(fetch, url, size):
    lg = fetch(url, s(size)) if (fetch and url) else None
    if lg is None: return None
    lg = lg.convert("RGBA"); lg.putalpha(lg.split()[3].point(lambda v: 0 if v < 24 else v))   # drop ESPN's faint box
    return lg


def _white(lg):
    al = lg.split()[3].point(lambda v: 0 if v < 24 else v)
    w = Image.new("RGBA", lg.size, (255, 255, 255, 0)); w.putalpha(al); return w


def _crest_small(im, lg, cx, cy):
    if lg is None: return
    al = lg.split()[3].point(lambda v: 255 if v > 128 else 0)
    lum = ImageStat.Stat(lg.convert("L"), al).mean[0] if al.getbbox() else 255
    x, y = s(cx) - lg.width // 2, s(cy) - lg.height // 2
    if lum < 70:
        g = Image.new("RGBA", lg.size, (255, 255, 255, 0))
        g.putalpha(al.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, int(v * 1.2))))
        im.alpha_composite(g, (x, y))
    im.alpha_composite(lg, (x, y))


def _avg_colour(lg):
    al = lg.split()[3].point(lambda v: 255 if v > 128 else 0)
    if not al.getbbox(): return (200, 30, 40)
    r, g, b = [int(v) for v in ImageStat.Stat(lg.convert("RGB"), al).mean]
    m = max(r, g, b, 1); k = 230 / m
    return (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)))


def render_tk(lg, rows, fetch, mw=None):
    import stadium as ST
    for r in rows: r["total"] = len(rows)
    im = _bg(); d = ImageDraw.Draw(im)
    # ---- right: leader crest, huge, with a glow in the club's colour
    lead = rows[0]
    big = _logo(fetch, lead.get("logo"), 470)
    if big is not None:
        col = _avg_colour(big)
        glow = Image.new("RGB", (s(W) // 4, s(H) // 4), (0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.ellipse([s(640) // 4, s(300) // 4, s(1180) // 4, s(900) // 4], fill=tuple(int(c * .55) for c in col))
        glow = glow.filter(ImageFilter.GaussianBlur(s(70) // 4)).resize((s(W), s(H)), Image.BILINEAR)
        im = ImageChops.add(im.convert("RGB"), glow).convert("RGBA"); d = ImageDraw.Draw(im)
        sh = Image.new("RGBA", big.size, (0, 0, 0, 0)); sh.putalpha(big.split()[3].filter(ImageFilter.GaussianBlur(s(12))).point(lambda v: int(v * .8)))
        x, y = s(910) - big.width // 2, s(600) - big.height // 2
        im.alpha_composite(sh, (x + s(10), y + s(14))); im.alpha_composite(big, (x, y)); d = ImageDraw.Draw(im)
    d.text((s(910), s(880)), "LEADERS", font=FT(COND, 40), anchor="mm", fill=YEL)
    nm = lead["team"].upper(); f = FT(COND, 58)
    while d.textlength(nm, font=f) > s(320) and f.size > s(26): f = P.F(COND, f.size - 2)
    d.text((s(910), s(935)), nm, font=f, anchor="mm", fill=WHITE)
    d.text((s(910), s(990)), f"{lead['pts']} PTS", font=FT(BLACK, 44), anchor="mm", fill=YEL)
    if mw: d.text((s(910), s(1040)), f"AFTER MATCHWEEK {mw}", font=FT(CONDB, 28), anchor="mm", fill=(190, 190, 195))
    # ---- top left: league logo (white) + huge league name
    em = ST.STYLE.get(lg, {}).get("emblem")
    elog = _logo(fetch, ST.LEAGUE_LOGO.format(id=em), 140) if em else None
    if elog is not None:
        w = _white(elog); im.alpha_composite(w, (s(96) - w.width // 2, s(88) - w.height // 2)); d = ImageDraw.Draw(im)
    title = NAME.get(lg, ""); f = FT(COND, 120)
    while d.textlength(title, font=f) > s(640) and f.size > s(50): f = P.F(COND, f.size - 2)
    d.text((s(186), s(90)), title, font=f, anchor="lm", fill=WHITE)
    # ---- table (left)
    x0, x1 = 22, 668
    cols = {"P": 48, "MP": 445, "GD": 535, "PTS": 625}
    hy = 168
    d.line([(s(x0), s(hy)), (s(x1), s(hy))], fill=(70, 70, 75), width=s(2))
    fh = FT(CONDB, 34)
    d.text((s(cols["P"]), s(hy + 24)), "P", font=fh, anchor="mm", fill=WHITE)
    d.text((s(180), s(hy + 24)), "Team", font=fh, anchor="lm", fill=WHITE)
    d.text((s(cols["MP"]), s(hy + 24)), "P", font=fh, anchor="mm", fill=WHITE)
    d.text((s(cols["GD"]), s(hy + 24)), "GD", font=fh, anchor="mm", fill=WHITE)
    d.text((s(cols["PTS"]), s(hy + 24)), "Pts", font=fh, anchor="mm", fill=WHITE)
    ry = hy + 48; bottom = H - 62; n = len(rows); rh = (bottom - ry) / max(1, n)
    fn = FT(CONDB, min(40, rh * .72)); fp = FT(COND, min(44, rh * .8))
    ucl, uel, rel = ZONES.get(lg, (0, 0, 0))
    for i, r in enumerate(rows):
        y = ry + i * rh; cy = y + rh / 2; pos = r["pos"]
        d.line([(s(x0), s(y)), (s(x1), s(y))], fill=(55, 55, 60), width=s(1.5))
        zc = GREEN if ucl and pos <= ucl else (ORANGE if uel and pos <= uel else (RED if rel and pos > n - rel else None))
        if zc: d.rectangle([s(x0 + 2), s(y + 3), s(x0 + 54), s(y + rh - 3)], fill=zc)
        d.text((s(cols["P"]), s(cy)), str(pos), font=fn, anchor="mm", fill=WHITE)
        c = _logo(fetch, r.get("logo"), min(44, rh * .82)); _crest_small(im, c, 122, cy); d = ImageDraw.Draw(im)
        name = r["team"]; f = fn
        while d.textlength(name, font=f) > s(225) and f.size > s(18): f = P.F(CONDB, f.size - 2)
        d.text((s(180), s(cy)), name, font=f, anchor="lm", fill=WHITE)
        d.text((s(cols["MP"]), s(cy)), str(r["mp"]), font=fn, anchor="mm", fill=WHITE)
        gd = r.get("gd", 0); d.text((s(cols["GD"]), s(cy)), f"{gd:+d}" if gd else "0", font=fn, anchor="mm", fill=WHITE)
        d.text((s(cols["PTS"]), s(cy)), str(r["pts"]), font=fp, anchor="mm", fill=YEL)
    d.line([(s(x0), s(bottom)), (s(x1), s(bottom))], fill=(55, 55, 60), width=s(1.5))
    # ---- footer: Table Kings mark
    fy = H - 30
    d.line([(s(40), s(fy - 26)), (s(W - 40), s(fy - 26))], fill=(60, 60, 64), width=s(2))
    cx = 300
    d.polygon([(s(cx - 16), s(fy + 8)), (s(cx - 18), s(fy - 12)), (s(cx - 8), s(fy - 2)), (s(cx), s(fy - 16)),
               (s(cx + 8), s(fy - 2)), (s(cx + 18), s(fy - 12)), (s(cx + 16), s(fy + 8))], fill=YEL)
    ftk = FT(COND, 34); d.text((s(cx + 30), s(fy)), "Table Kings", font=ftk, anchor="lm", fill=YEL)
    tx = s(cx + 30) + d.textlength("Table Kings", font=ftk) + s(14)
    d.text((tx, s(fy)), "|  Full league standings, every matchweek", font=FT(CONDB, 30), anchor="lm", fill=WHITE)
    return im.convert("RGB")


def render_tk_fixtures(lg, ms, mw, mode, tzinfo, zone, fetch):
    """Fixtures / results so far / results, black Table Kings look."""
    import stadium as ST
    im = _bg(); d = ImageDraw.Draw(im)
    em = ST.STYLE.get(lg, {}).get("emblem")
    elog = _logo(fetch, ST.LEAGUE_LOGO.format(id=em), 140) if em else None
    if elog is not None:
        w = _white(elog); im.alpha_composite(w, (s(96) - w.width // 2, s(88) - w.height // 2)); d = ImageDraw.Draw(im)
    title = NAME.get(lg, ""); f = FT(COND, 112)
    while d.textlength(title, font=f) > s(820) and f.size > s(50): f = P.F(COND, f.size - 2)
    d.text((s(186), s(90)), title, font=f, anchor="lm", fill=WHITE)
    allplayed = all(m.get("score") for m in ms)
    kind = {"fixtures": "FIXTURES", "results": "RESULTS"}.get(mode, "RESULTS" if allplayed else "RESULTS SO FAR")
    head = (f"MATCHWEEK {mw}  " if mw else "") + kind
    d.rectangle([s(22), s(168), s(W - 22), s(226)], fill=YEL)
    d.text((s(540), s(198)), head, font=FT(COND, 46), anchor="mm", fill=(12, 12, 14))
    note = f"Dates in {zone}" if mode == "results" else f"Kick-off times: {zone}"
    d.text((s(540), s(252)), note, font=FT(CONDB, 30), anchor="mm", fill=(190, 190, 195))
    days = []
    for m in ms:
        k = m["t"].astimezone(tzinfo).date()
        if not days or days[-1][0] != k: days.append((k, []))
        days[-1][1].append(m)
    DH = 46; y = 276; bottom = H - 62
    rh = min(92, (bottom - y - DH * len(days)) / max(1, len(ms)))
    fn = FT(CONDB, min(44, rh * .62)); fbox = FT(COND, min(46, rh * .64)); cr = min(58, rh * .8)
    for k, lst in days:
        d.text((s(40), s(y + DH / 2)), f"{k:%A}, {k.day} {k:%B}".upper(), font=FT(COND, 32), anchor="lm", fill=YEL)
        d.line([(s(22), s(y + DH - 2)), (s(W - 22), s(y + DH - 2))], fill=(70, 70, 75), width=s(2))
        y += DH
        for m in lst:
            cy = y + rh / 2
            d.line([(s(22), s(y + rh)), (s(W - 22), s(y + rh))], fill=(50, 50, 55), width=s(1.5))
            _crest_small(im, _logo(fetch, m.get("hl"), cr), 70, cy); _crest_small(im, _logo(fetch, m.get("al"), cr), 1010, cy)
            d = ImageDraw.Draw(im)
            for name, x, anc in ((m["h"], 448, "rm"), (m["a"], 632, "lm")):
                ff = fn
                while d.textlength(name, font=ff) > s(320) and ff.size > s(18): ff = P.F(CONDB, ff.size - 2)
                d.text((s(x), s(cy)), name, font=ff, anchor=anc, fill=WHITE)
            if m.get("score"):
                txt, bg, fg = m["score"].replace(" ", "").replace("-", " - "), WHITE, (12, 12, 14)
            else:
                txt, bg, fg = ("TBD" if m.get("tbd") else m["t"].astimezone(tzinfo).strftime("%H:%M")), YEL, (12, 12, 14)
            bh = min(56, rh * .72)
            d.rounded_rectangle([s(472), s(cy - bh / 2), s(608), s(cy + bh / 2)], radius=s(8), fill=bg)
            d.text((s(540), s(cy + 1)), txt, font=fbox, anchor="mm", fill=fg)
            y += rh
    fy = H - 30
    d.line([(s(40), s(fy - 26)), (s(W - 40), s(fy - 26))], fill=(60, 60, 64), width=s(2))
    cx = 300
    d.polygon([(s(cx - 16), s(fy + 8)), (s(cx - 18), s(fy - 12)), (s(cx - 8), s(fy - 2)), (s(cx), s(fy - 16)),
               (s(cx + 8), s(fy - 2)), (s(cx + 18), s(fy - 12)), (s(cx + 16), s(fy + 8))], fill=YEL)
    ftk = FT(COND, 34); d.text((s(cx + 30), s(fy)), "Table Kings", font=ftk, anchor="lm", fill=YEL)
    tx = s(cx + 30) + d.textlength("Table Kings", font=ftk) + s(14)
    d.text((tx, s(fy)), "|  Full league standings, every matchweek", font=FT(CONDB, 30), anchor="lm", fill=WHITE)
    return im.convert("RGB")
