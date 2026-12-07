"""make_visuals.py - writes the animated README pictures into docs/.

Run from the repository root:  python tools/make_visuals.py
Standard library only. All text, bytes and timings live in this file,
so the pictures can be rebuilt after the assembler changes.
"""

from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"

MONO = "Consolas, Menlo, 'DejaVu Sans Mono', monospace"
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"

# terminal theme
TERM_TOP = "#0B0F14"
TERM_BOTTOM = "#16202B"
TERM_TEXT = "#E6EDF3"
TERM_DIM = "#7D8590"
AMBER = "#FFB000"

# light diagrams
LIGHT_BG = "#F6F8FA"
BORDER = "#D0D7DE"
INK = "#1F2328"
INK_DIM = "#57606A"

GREEN = "#1E9E4A"
ORANGE = "#E37400"
RED = "#D93025"

REDUCED = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


# ---------- small helpers ----------

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, css, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}">\n<style>\n{css}\n{REDUCED}\n</style>\n{body}\n</svg>\n')


def text(x, y, s, size=14, fill=INK, weight="normal", anchor="start", font=MONO, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def keyframes(name, stops):
    """stops: list of (percent, css) pairs."""
    inner = " ".join(f"{p}% {{ {css} }}" for p, css in stops)
    return f"@keyframes {name} {{ {inner} }}"


def appear(name, start, loop_end=96, length=2):
    """fade in at start%, stay until loop_end%, then fade out so the loop restarts clean."""
    return keyframes(name, [(0, "opacity:0"), (start, "opacity:0"), (start + length, "opacity:1"),
                            (loop_end, "opacity:1"), (100, "opacity:0")])


def pop(name, start, loop_end=96):
    """scale-in with a small overshoot."""
    return keyframes(name, [
        (0, "opacity:0; transform:scale(.4)"), (start, "opacity:0; transform:scale(.4)"),
        (start + 2, "opacity:1; transform:scale(1.15)"), (start + 3.5, "opacity:1; transform:scale(1)"),
        (loop_end, "opacity:1; transform:scale(1)"), (100, "opacity:0; transform:scale(1)")])


def anim(name, loop, timing="ease-in-out"):
    return f"animation: {name} {loop}s {timing} infinite;"


# ---------- real encodings (checked below) ----------

def encode_r(opcode, rs, rt, rd, funct):
    return (opcode << 26) | (rs << 21) | (rt << 16) | (rd << 11) | (funct << 6)


def encode_i(opcode, rs, rt, immed):
    return (opcode << 26) | (rs << 21) | (rt << 16) | (immed & 0xFFFF)


def encode_j(opcode, reg, address):
    return (opcode << 26) | (reg << 25) | (address & 0x1FFFFFF)


def le_bytes(word):
    return [f"{(word >> (8 * i)) & 0xFF:02X}" for i in range(4)]


# the same words the assembler writes for test-files/valid1.as and valid2.as
assert le_bytes(encode_r(0, 1, 2, 3, 1)) == ["40", "18", "22", "00"]   # add $1, $2, $3
assert le_bytes(encode_i(10, 5, 6, 10)) == ["0A", "00", "A6", "28"]    # addi $5, 10, $6
assert le_bytes(encode_i(15, 5, 6, -8)) == ["F8", "FF", "A6", "3C"]    # bne $5, $6, LOOP
assert le_bytes(encode_j(30, 0, 116)) == ["74", "00", "00", "78"]      # jmp DONE


# ---------- hero.svg ----------

def make_hero():
    w, h, loop = 1200, 400, 10
    css = [f"text {{ white-space: pre; }}",
           f".blink {{ animation: blink 1s steps(1) infinite; }}",
           keyframes("blink", [(0, "opacity:1"), (50, "opacity:0"), (100, "opacity:0")])]
    body = [f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{TERM_TOP}"/><stop offset="1" stop-color="{TERM_BOTTOM}"/></linearGradient>'
            f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
            f'<rect width="4" height="1" fill="#FFFFFF" opacity=".035"/></pattern>'
            f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter></defs>',
            f'<rect width="{w}" height="{h}" rx="14" fill="url(#bg)"/>',
            f'<rect width="{w}" height="{h}" rx="14" fill="url(#scan)"/>']

    # left side: name, tagline, file pills
    body.append(text(60, 70, "$ ./assembler program.as", 16, TERM_DIM))
    body.append(text(60, 135, "Two-Pass", 54, TERM_TEXT, "bold"))
    body.append(text(60, 195, "Assembler", 54, AMBER, "bold"))
    body.append(f'<rect class="blink" x="352" y="155" width="26" height="44" fill="{AMBER}"/>')
    body.append(text(60, 240, "Assembly source in, machine code out.", 19, TERM_TEXT, font=SANS))
    body.append(text(60, 266, "ANSI C90 · 12 modules · 27 instructions · 35 error checks", 15, TERM_DIM, font=SANS))

    pills = [(".as", TERM_DIM), (".am", TERM_DIM), (".ob", GREEN), (".ent", GREEN), (".ext", GREEN)]
    x = 60
    for i, (name, color) in enumerate(pills):
        pw = 62
        cls = f"pill{i}"
        css.append(f".{cls} {{ transform-box: fill-box; transform-origin: center; {anim(cls, loop)} }}")
        css.append(pop(cls, 2 + i * 2))
        body.append(f'<g class="{cls}"><rect x="{x}" y="305" width="{pw}" height="32" rx="16" fill="none" '
                    f'stroke="{color}" stroke-width="2"/>{text(x + pw / 2, 327, name, 16, color, "bold", "middle")}</g>')
        if i < len(pills) - 1:
            body.append(text(x + pw + 10, 327, "→" if i < 1 else ("→" if i == 1 else "·"), 16, TERM_DIM, anchor="middle"))
        x += pw + 20

    # right side: editor (source) next to the hex dump it becomes
    px, py, pw_, ph = 590, 34, 580, 332
    body.append(f'<rect x="{px}" y="{py}" width="{pw_}" height="{ph}" rx="10" fill="#0D1117" stroke="#30363D"/>')
    body.append(f'<rect x="{px}" y="{py}" width="{pw_}" height="30" rx="10" fill="#161B22"/>')
    body.append(f'<rect x="{px}" y="{py + 20}" width="{pw_}" height="10" fill="#161B22"/>')
    for i, c in enumerate([RED, ORANGE, GREEN]):
        body.append(f'<circle cx="{px + 18 + i * 18}" cy="{py + 15}" r="5" fill="{c}" opacity=".8"/>')
    body.append(text(px + 90, py + 20, "valid1.as", 13, TERM_DIM))
    body.append(text(px + 370, py + 20, "valid1.ob", 13, TERM_DIM))
    body.append(f'<line x1="{px + 352}" y1="{py + 30}" x2="{px + 352}" y2="{py + ph - 36}" stroke="#30363D"/>')
    body.append(f'<line x1="{px}" y1="{py + ph - 36}" x2="{px + pw_}" y2="{py + ph - 36}" stroke="#30363D"/>')
    body.append(f'<clipPath id="codeclip"><rect x="{px}" y="{py + 30}" width="350" height="{ph - 66}"/></clipPath>')
    code = []

    source = ["MAIN: add $1, $2, $3", "      sub $4, $1, $3", "      addi $5, 10, $6",
              "LOOP: sw $0, 4, $6", "      lw $0, 4, $5", "      bne $5, $6, LOOP",
              "      hlt", "NUM:  .dw 100, -50"]
    hexrows = [["0100 40 18 22 00"], ["0104 80 18 81 00"], ["0108 0A 00 A6 28"], ["0112 04 00 06 58"],
               ["0116 04 00 05 54"], ["0120 F8 FF A6 3C"], ["0124 00 00 00 FC"],
               ["0128 64 00 00 00", "0132 CE FF FF FF"]]
    line_h = 26
    top = py + 74
    hx = px + 368
    body.append(text(hx, py + 52, "28 8", 15, TERM_DIM))          # .ob header: code bytes, data bytes
    css.append(".hdr { " + anim("hdr", loop) + " }")
    css.append(appear("hdr", 56))
    row = 0
    for i, src in enumerate(source):
        y = top + row * line_h
        start = 4 + i * 6
        # source line, revealed left to right by a sliding cover
        body.append(text(px + 16, y, f"{i + 2:>2}", 15, "#484F58"))
        code.append(text(px + 48, y, src, 15, TERM_TEXT))
        cover = f"cov{i}"
        css.append(f".{cover} {{ {anim(cover, loop, 'linear')} transform: translateX(300px); }}")
        css.append(keyframes(cover, [(0, "transform:translateX(0)"), (start, "transform:translateX(0)"),
                                     (start + 4, "transform:translateX(300px)"), (96, "transform:translateX(300px)"),
                                     (100, "transform:translateX(0)")]))
        code.append(f'<rect class="{cover}" x="{px + 46}" y="{y - 17}" width="300" height="24" fill="#0D1117"/>')
        # flash the line while it is being encoded
        flash = f"fl{i}"
        css.append(f".{flash} {{ opacity:0; {anim(flash, loop)} }}")
        css.append(keyframes(flash, [(0, "opacity:0"), (start + 3, "opacity:0"), (start + 4.5, "opacity:.22"),
                                     (start + 7, "opacity:0"), (100, "opacity:0")]))
        body.append(f'<rect class="{flash}" x="{px + 4}" y="{y - 19}" width="346" height="26" rx="4" fill="{AMBER}"/>')
        for j, hexrow in enumerate(hexrows[i]):
            hy = top + (row + j) * line_h
            cls = f"hx{i}_{j}"
            css.append(f".{cls} {{ {anim(cls, loop)} }}")
            css.append(appear(cls, start + 4))
            if i == 5:
                # bne: the first pass cannot know LOOP's distance yet, so its two low bytes stay blank
                body.append(f'<g class="{cls}">{text(hx, hy, hexrow[:5] + "      " + hexrow[11:], 15, TERM_TEXT)}</g>')
                css.append(f".unk {{ opacity:0; {anim('unk', loop)} }}")
                css.append(keyframes("unk", [(0, "opacity:0"), (start + 4, "opacity:0"), (start + 6, "opacity:1"),
                                             (70, "opacity:1"), (71, "opacity:0"), (100, "opacity:0")]))
                body.append(f'<g class="unk">{text(hx, hy, "     ?? ??", 15, ORANGE, "bold")}</g>')
                css.append(".fix { transform-box: fill-box; transform-origin: center; " + anim("fix", loop) + " }")
                css.append(pop("fix", 70))
                body.append(f'<g class="fix">{text(hx, hy, "     F8 FF", 15, AMBER, "bold")}</g>')
                fix_y = hy
            else:
                body.append(f'<g class="{cls}">{text(hx, hy, hexrow, 15, TERM_TEXT)}</g>')
        row += len(hexrows[i]) if i == len(source) - 1 else 1

    body.append('<g clip-path="url(#codeclip)">' + "".join(code) + '</g>')

    # second pass: LOOP's address is known, so the branch distance is filled in
    loop_y = top + 3 * line_h
    css.append(".lbl { opacity:0; " + anim("lbl", loop) + " }")
    css.append(keyframes("lbl", [(0, "opacity:0"), (63, "opacity:0"), (64, "opacity:.9"), (74, "opacity:.9"),
                                 (76, "opacity:0"), (100, "opacity:0")]))
    body.append(f'<rect class="lbl" x="{px + 44}" y="{loop_y - 18}" width="52" height="25" rx="4" fill="none" '
                f'stroke="{AMBER}" stroke-width="2"/>')
    body.append(f'<path class="lbl" d="M{px + 98} {loop_y - 6} C {px + 330} {loop_y - 6}, {hx - 60} {fix_y - 6}, '
                f'{hx + 38} {fix_y - 6}" fill="none" stroke="{AMBER}" stroke-width="2" stroke-dasharray="5 4"/>')

    # status bar: what the assembler is doing right now
    sy = py + ph - 14
    statuses = [("pass 1 · encoding, labels left blank", TERM_DIM, 2, 60),
                ("pass 2 · LOOP = 0112, distance -8", AMBER, 61, 77),
                ("✓ 0 errors · valid1.ob written", GREEN, 78, 96)]
    for k, (msg, color, a, b) in enumerate(statuses):
        cls = f"st{k}"
        last = k == len(statuses) - 1
        css.append(f".{cls} {{ {'' if last else 'opacity:0;'} {anim(cls, loop)} }}")
        css.append(keyframes(cls, [(0, "opacity:0"), (a, "opacity:0"), (a + 1, "opacity:1"), (b, "opacity:1"),
                                   (b + 1, "opacity:0"), (100, "opacity:0")]))
        body.append(f'<g class="{cls}">{text(px + 16, sy, msg, 14, color, "bold")}</g>')

    label = ("Animated banner: the Two-Pass Assembler name next to an editor. Lines of valid1.as are typed in and "
             "each one turns into hexadecimal bytes in valid1.ob. The branch bytes stay blank in the first pass and are "
             "filled in by the second pass, then a green status says 0 errors.")
    return svg(w, h, "\n".join(css), "\n".join(body), label)


# ---------- pipeline.svg ----------

def doc_shape(x, y, w, h, label, color=INK_DIM):
    fold = 12
    return (f'<path d="M{x} {y} h{w - fold} l{fold} {fold} v{h - fold} h{-w} z" fill="#FFFFFF" stroke="{BORDER}" '
            f'stroke-width="1.5"/><path d="M{x + w - fold} {y} v{fold} h{fold}" fill="none" stroke="{BORDER}" '
            f'stroke-width="1.5"/>' + text(x + w / 2, y + h / 2 + 5, label, 14, color, "bold", "middle"))


def make_pipeline():
    w, h, loop = 1200, 450, 10
    css = ["text { white-space: pre; }"]
    body = [f'<defs><filter id="glow" x="-100%" y="-100%" width="300%" height="300%">'
            f'<feGaussianBlur stdDeviation="4"/></filter>'
            f'<marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0 0 L10 5 L0 10 z" fill="#8C959F"/></marker></defs>',
            f'<rect width="{w}" height="{h}" rx="12" fill="{LIGHT_BG}"/>']

    by, bh = 150, 110
    cy = by + bh / 2
    stages = {"pre": (160, "Pre-assembler", ["expands mcro … mcroend", "writes the .am file"]),
              "first": (495, "First pass", ["builds symbol table", "encodes, leaves blanks"]),
              "second": (690, "Second pass", ["fills label addresses", "marks .entry, .extern"]),
              "out": (885, "Output writer", ["runs only on 0 errors", "writes hex and lists"])}
    sw = 155

    # error path along the top
    body.append(f'<rect x="160" y="40" width="880" height="44" rx="10" fill="#FDECEA" stroke="{RED}" '
                f'stroke-opacity=".35"/>')
    body.append(text(600, 67, "any error → print  file:line: error: message  → stop this file, go on to the next",
                     14, RED, "bold", "middle"))
    for key in ("pre", "first", "second"):
        x = stages[key][0] + sw / 2
        body.append(f'<line x1="{x}" y1="{by}" x2="{x}" y2="84" stroke="{RED}" stroke-opacity=".45" '
                    f'stroke-width="1.5" stroke-dasharray="4 4"/>')

    # input and middle documents
    body.append(doc_shape(20, by + 25, 100, 60, "valid2.as"))
    body.append(doc_shape(355, by + 25, 100, 60, "valid2.am"))

    # outputs pop in at the end
    outs = [(".ob", "hex code"), (".ent", "entries"), (".ext", "externals")]
    for i, (name, _) in enumerate(outs):
        oy = by + 2 + i * 37
        cls = f"out{i}"
        css.append(f".{cls} {{ transform-box: fill-box; transform-origin: center; {anim(cls, loop)} }}")
        css.append(pop(cls, 68 + i * 3))
        body.append(f'<g class="{cls}">' + doc_shape(1080, oy, 100, 32, "valid2" + name, GREEN) + '</g>')
    css.append(".done { " + anim("done", loop) + " }")
    css.append(appear("done", 78))
    body.append(f'<g class="done">{text(1130, by + bh + 32, "✓ 0 errors", 15, GREEN, "bold", "middle", SANS)}</g>')

    # stage boxes, each lights up while the dot is inside it
    glow_times = {"pre": (7, 15), "first": (29, 37), "second": (42, 50), "out": (55, 63)}
    for key, (x, title, lines) in stages.items():
        a, b = glow_times[key]
        cls = f"g_{key}"
        css.append(f".{cls} {{ opacity:0; {anim(cls, loop)} }}")
        css.append(keyframes(cls, [(0, "opacity:0"), (a, "opacity:0"), (a + 1, "opacity:1"), (b, "opacity:1"),
                                   (b + 2, "opacity:0"), (100, "opacity:0")]))
        body.append(f'<rect class="{cls}" x="{x - 3}" y="{by - 3}" width="{sw + 6}" height="{bh + 6}" rx="14" '
                    f'fill="none" stroke="{AMBER}" stroke-width="5" filter="url(#glow)"/>')
        body.append(f'<rect x="{x}" y="{by}" width="{sw}" height="{bh}" rx="12" fill="#FFFFFF" stroke="{BORDER}" '
                    f'stroke-width="1.5"/>')
        body.append(f'<rect class="{cls}" x="{x}" y="{by}" width="{sw}" height="{bh}" rx="12" fill="none" '
                    f'stroke="{AMBER}" stroke-width="2.5"/>')
        body.append(text(x + sw / 2, by + 38, title, 16, INK, "bold", "middle", SANS))
        for k, line in enumerate(lines):
            body.append(text(x + sw / 2, by + 66 + k * 20, line, 12, INK_DIM, anchor="middle", font=SANS))

    # arrows, each fills with amber while the dot travels it
    arrows = [(120, 160, 2), (315, 355, 15), (455, 495, 24), (650, 690, 37), (845, 885, 50), (1040, 1080, 63)]
    for i, (x1, x2, t) in enumerate(arrows):
        L = x2 - x1 - 4
        body.append(f'<line x1="{x1}" y1="{cy}" x2="{x2 - 2}" y2="{cy}" stroke="#8C959F" stroke-width="2" '
                    f'marker-end="url(#head)"/>')
        cls = f"ar{i}"
        css.append(f".{cls} {{ stroke-dasharray:{L} {L}; stroke-dashoffset:{L}; opacity:0; {anim(cls, loop, 'linear')} }}")
        css.append(keyframes(cls, [(0, f"stroke-dashoffset:{L}; opacity:0"), (t, f"stroke-dashoffset:{L}; opacity:1"),
                                   (t + 5, "stroke-dashoffset:0; opacity:1"), (t + 12, "stroke-dashoffset:0; opacity:0"),
                                   (100, "stroke-dashoffset:0; opacity:0")]))
        body.append(f'<line class="{cls}" x1="{x1}" y1="{cy}" x2="{x2 - 4}" y2="{cy}" stroke="{AMBER}" '
                    f'stroke-width="7" stroke-linecap="round" filter="url(#glow)"/>')
        body.append(f'<line class="{cls}" x1="{x1}" y1="{cy}" x2="{x2 - 4}" y2="{cy}" stroke="{AMBER}" '
                    f'stroke-width="3" stroke-linecap="round"/>')

    # the travelling dot: visible on arrows, hidden while a box works on it
    stops = [(0, 120, 0)]
    for x1, x2, t in arrows:
        stops += [(t, x1, 0), (t + .5, x1, 1), (t + 4.5, x2 - 6, 1), (t + 5, x2 - 6, 0)]
    stops += [(100, 1074, 0)]
    frames = [(p, f"transform:translate({x}px,{cy}px); opacity:{o}") for p, x, o in stops]
    for k, (r, op, delay) in enumerate([(7, 1, 0), (5.5, .5, .06), (4.5, .35, .12), (3.5, .2, .18)]):
        css.append(f".dot{k} {{ opacity:0; animation: dot 10s linear {delay}s infinite; }}")
        body.append(f'<g class="dot{k}"><circle r="{r}" fill="{AMBER}" fill-opacity="{op}"/></g>')
    css.append(keyframes("dot", frames))
    body.append(f'<g class="dot0"><circle r="12" fill="{AMBER}" opacity=".45" filter="url(#glow)"/></g>')

    # side tables: macro table and symbol table
    body.append(f'<rect x="160" y="310" width="155" height="112" rx="12" fill="#FFFFFF" stroke="{BORDER}"/>')
    body.append(text(237, 334, "Macro table", 14, INK, "bold", "middle", SANS))
    for k, line in enumerate(["PRINT_SETUP", "  la MSG", "  call helper"]):
        body.append(text(176, 360 + k * 20, line, 13, INK_DIM if k else INK))
    body.append(f'<rect x="495" y="310" width="350" height="112" rx="12" fill="#FFFFFF" stroke="{BORDER}"/>')
    body.append(text(670, 334, "Symbol table", 14, INK, "bold", "middle", SANS))
    symbols = [("START", "0100", "code"), ("DONE", "0116", "code"), ("MSG", "0120", "data"), ("helper", "0000", "external")]
    for k, (name, addr, kind) in enumerate(symbols):
        sx = 515 + (k % 2) * 170
        sy = 362 + (k // 2) * 34
        cls = f"sym{k}"
        css.append(f".{cls} {{ {anim(cls, loop)} }}")
        css.append(appear(cls, 31 + k * 1.5))
        body.append(f'<g class="{cls}">{text(sx, sy, f"{name:<7}{addr}", 13, INK)}'
                    f'{text(sx, sy + 15, kind, 11, INK_DIM, font=SANS)}</g>')
    css.append(".ent { transform-box: fill-box; transform-origin: center; " + anim("ent", loop) + " }")
    css.append(pop("ent", 45))
    body.append(f'<g class="ent"><rect x="555" y="366" width="46" height="18" rx="9" fill="{GREEN}"/>'
                f'{text(578, 379, "entry", 11, "#FFFFFF", "bold", "middle", SANS)}</g>')

    links = [("pre", 237, 237, (7, 15)), ("first", 572, 572, (29, 37)), ("second", 767, 767, (42, 50))]
    for key, x1, x2, (a, b) in links:
        body.append(f'<line x1="{x1}" y1="{by + bh}" x2="{x2}" y2="310" stroke="#8C959F" stroke-width="1.5" '
                    f'stroke-dasharray="5 5"/>')
        cls = f"ln_{key}"
        css.append(f".{cls} {{ opacity:0; {anim(cls, loop, 'linear')} }}")
        css.append(keyframes(cls, [(0, "opacity:0; stroke-dashoffset:0"), (a, "opacity:0; stroke-dashoffset:0"),
                                   (a + 1, "opacity:1; stroke-dashoffset:-10"), (b, "opacity:1; stroke-dashoffset:-60"),
                                   (b + 1, "opacity:0; stroke-dashoffset:-60"), (100, "opacity:0; stroke-dashoffset:-60")]))
        body.append(f'<line class="{cls}" x1="{x1}" y1="{by + bh}" x2="{x2}" y2="310" stroke="{AMBER}" '
                    f'stroke-width="3" stroke-dasharray="5 5"/>')


    label = ("Animated pipeline: valid2.as goes through the pre-assembler, the .am file, the first pass, the second pass "
             "and the output writer, which writes the .ob, .ent and .ext files. A glowing dot moves along the arrows "
             "and each stage lights up in turn. The pre-assembler uses the macro table, both passes use the symbol "
             "table, and any error stops that file and moves on to the next one.")
    return svg(w, h, "\n".join(css), "\n".join(body), label)


# ---------- encode.svg ----------

def make_encode():
    w, h, loop = 1200, 500, 12
    css = ["text { white-space: pre; }"]
    body = [f'<rect width="{w}" height="{h}" rx="12" fill="{LIGHT_BG}"/>',
            text(30, 40, "What you write", 18, INK, "bold", font=SANS),
            text(300, 40, "How the 32 bits are filled", 18, INK, "bold", font=SANS),
            text(920, 40, "What the .ob file gets", 18, INK, "bold", font=SANS)]

    bit = 17.5
    bar_x = 300
    rows = [
        ("R", "add $1, $2, $3", "0100", encode_r(0, 1, 2, 3, 1),
         [("opcode", 6, 0), ("rs", 5, 1), ("rt", 5, 2), ("rd", 5, 3), ("funct", 5, 1), ("unused", 6, 0)]),
        ("I", "addi $5, 10, $6", "0108", encode_i(10, 5, 6, 10),
         [("opcode", 6, 10), ("rs", 5, 5), ("rt", 5, 6), ("immediate", 16, 10)]),
        ("J", "jmp DONE", "0112", encode_j(30, 0, 116),
         [("opcode", 6, 30), ("reg", 1, 0), ("address of DONE", 25, 116)]),
    ]
    colors = {"R": "#0969DA", "I": "#8250DF", "J": "#BF3989"}
    for r, (fmt, src, addr, word, fields) in enumerate(rows):
        y = 80 + r * 135
        base = 3 + r * 28
        rc = f"row{r}"
        css.append(f".{rc} {{ {anim(rc, loop)} }}")
        css.append(keyframes(rc, [(0, "opacity:0; transform:translateX(-30px)"),
                                  (base, "opacity:0; transform:translateX(-30px)"),
                                  (base + 3, "opacity:1; transform:translateX(0)"),
                                  (96, "opacity:1; transform:translateX(0)"), (100, "opacity:0; transform:translateX(0)")]))
        c = colors[fmt]
        body.append(f'<g class="{rc}"><rect x="20" y="{y}" width="1160" height="115" rx="12" fill="#FFFFFF" '
                    f'stroke="{BORDER}"/>'
                    f'<rect x="34" y="{y + 16}" width="30" height="30" rx="8" fill="{c}"/>'
                    f'{text(49, y + 37, fmt, 17, "#FFFFFF", "bold", "middle")}'
                    f'{text(76, y + 37, fmt + " format", 13, INK_DIM, font=SANS)}'
                    f'{text(36, y + 80, src, 20, INK, "bold")}</g>')

        # fields drop into the bar, high bits first
        x = bar_x
        shift = 32
        for k, (name, bits, value) in enumerate(fields):
            fw = bits * bit
            shift -= bits
            cls = f"f{r}_{k}"
            t = base + 4 + k * 2.2
            css.append(f".{cls} {{ {anim(cls, loop)} }}")
            css.append(keyframes(cls, [(0, "opacity:0; transform:translateY(-18px)"),
                                       (t, "opacity:0; transform:translateY(-18px)"),
                                       (t + 2, "opacity:1; transform:translateY(0)"),
                                       (96, "opacity:1; transform:translateY(0)"), (100, "opacity:0; transform:translateY(0)")]))
            binary = format(value & ((1 << bits) - 1), f"0{bits}b")
            body.append(f'<g class="{cls}">'
                        f'{text(x + fw / 2, y + 30, name, 12, INK_DIM, anchor="middle", font=SANS)}'
                        f'<rect x="{x + 1}" y="{y + 38}" width="{fw - 2}" height="34" rx="6" fill="{c}" '
                        f'fill-opacity="{.10 + .08 * (k % 2)}" stroke="{c}" stroke-opacity=".5"/>'
                        f'{text(x + fw / 2, y + 61, str(value), 16, INK, "bold", "middle")}'
                        f'{text(x + fw / 2, y + 92, binary, 10, INK_DIM, anchor="middle")}</g>')
            x += fw

        # arrow, then the four bytes, lowest byte first
        t_arrow = base + 4 + len(fields) * 2.2 + 2
        ac = f"a{r}"
        css.append(f".{ac} {{ {anim(ac, loop)} }}")
        css.append(appear(ac, t_arrow))
        body.append(f'<g class="{ac}"><path d="M{bar_x + 32 * bit + 14} {y + 55} h36" stroke="{AMBER}" '
                    f'stroke-width="3" fill="none"/><path d="M{bar_x + 32 * bit + 50} {y + 49} l10 6 l-10 6 z" '
                    f'fill="{AMBER}"/></g>')
        bx = 940
        body.append(f'<g class="{ac}">{text(bx - 6, y + 30, addr, 12, INK_DIM, font=SANS)}'
                    f'{text(bx + 30, y + 30, "low byte first", 12, INK_DIM, font=SANS)}</g>')
        for j, byte in enumerate(le_bytes(word)):
            cls = f"b{r}_{j}"
            css.append(f".{cls} {{ transform-box: fill-box; transform-origin: center; {anim(cls, loop)} }}")
            css.append(pop(cls, t_arrow + 2 + j * 1.5))
            body.append(f'<g class="{cls}"><rect x="{bx + j * 56}" y="{y + 38}" width="48" height="34" rx="6" '
                        f'fill="{TERM_TOP}"/>{text(bx + j * 56 + 24, y + 61, byte, 16, AMBER, "bold", "middle")}</g>')

    label = ("Animated encoding table: three source lines, add $1, $2, $3 (R format), addi $5, 10, $6 (I format) "
             "and jmp DONE (J format). For each line the opcode, register and number fields drop into a 32-bit bar, "
             "and then the four bytes appear lowest byte first: 40 18 22 00, 0A 00 A6 28 and 74 00 00 78.")
    return svg(w, h, "\n".join(css), "\n".join(body), label)


# ---------- terminal cards (real output from test-files) ----------

def make_card(title, lines, label):
    w, lh = 480, 22
    h = 60 + len(lines) * lh
    css = ["text { white-space: pre; }", ".cur { animation: blink 1s steps(1) infinite; }",
           keyframes("blink", [(0, "opacity:1"), (50, "opacity:0"), (100, "opacity:0")])]
    body = [f'<rect width="{w}" height="{h}" rx="12" fill="{TERM_TOP}"/>',
            f'<rect width="{w}" height="{h}" rx="12" fill="none" stroke="#30363D"/>']
    for i, c in enumerate([RED, ORANGE, GREEN]):
        body.append(f'<circle cx="{20 + i * 18}" cy="20" r="5" fill="{c}" opacity=".8"/>')
    body.append(text(w / 2, 25, title, 13, TERM_DIM, anchor="middle"))
    y = 58
    for kind, s in lines:
        color = {"cmd": TERM_TEXT, "out": TERM_DIM, "err": "#FF7B72", "ok": "#56D364", "hex": AMBER}[kind]
        if kind == "cmd":
            body.append(f'<text x="18" y="{y}" font-family="{MONO}" font-size="15">'
                        f'<tspan fill="{AMBER}">$ </tspan><tspan fill="{TERM_TEXT}">{esc(s)}</tspan></text>')
        else:
            body.append(text(18, y, s, 15, color))
        y += lh
    # the last line is an empty prompt, so the cursor sits right after its "$ "
    body.append(f'<rect class="cur" x="36" y="{y - lh - 15}" width="9" height="18" fill="{AMBER}"/>')
    return svg(w, h - lh + 8, "\n".join(css), "\n".join(body), label)


def make_cards():
    clean = make_card("clean run", [
        ("cmd", "./assembler valid2.as"),
        ("cmd", "ls valid2.*"),
        ("ok", "valid2.am   valid2.as   valid2.ent"),
        ("ok", "valid2.ext  valid2.ob"),
        ("cmd", "cat valid2.ent"),
        ("out", "START 0100"),
        ("cmd", ""),
    ], "Terminal: running the assembler on valid2.as prints nothing, and four new files appear next to it: "
       "valid2.am, valid2.ob, valid2.ent and valid2.ext.")
    errors = make_card("error run", [
        ("cmd", "./assembler file1.as file4.as"),
        ("err", "file1.am:22: error: unknown operation name"),
        ("err", "file4.am:5: error: not a legal quoted string"),
        ("out", "... 13 more errors in file4.am"),
        ("cmd", "ls file4.*"),
        ("out", "file4.am  file4.as"),
        ("cmd", ""),
    ], "Terminal: running the assembler on two invalid files prints each error with its file and line number, "
       "and no .ob file is written.")
    output = make_card("valid2.ob", [
        ("cmd", "cat valid2.ob"),
        ("out", "20 3"),
        ("hex", "0100 40 10 21 00"),
        ("hex", "0104 78 00 00 7C"),
        ("hex", "0108 00 00 00 80"),
        ("hex", "0112 74 00 00 78"),
        ("hex", "0116 00 00 00 FC"),
        ("hex", "0120 68 69 00"),
        ("cmd", ""),
    ], "Terminal: the valid2.ob file, a header with 20 code bytes and 3 data bytes, then each address with up to "
       "four bytes in hexadecimal.")
    return clean, errors, output


def main():
    DOCS.mkdir(exist_ok=True)
    clean, errors, output = make_cards()
    files = {"hero.svg": make_hero(), "pipeline.svg": make_pipeline(), "encode.svg": make_encode(),
             "run-clean.svg": clean, "run-errors.svg": errors, "run-output.svg": output}
    for name, content in files.items():
        (DOCS / name).write_text(content, encoding="utf-8")
        print(f"docs/{name}: {len(content.encode('utf-8')) // 1024} KB")


if __name__ == "__main__":
    main()
