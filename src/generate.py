"""Generate every Wisp Material theme from one OKLCH palette.

Run: python3 src/generate.py   (writes zed/, ghostty/, rex/, neovim/, xcode/)
"""
import json, math, os

def oklch_to_srgb(L, C, h):
    def conv(C):
        a, b = C*math.cos(math.radians(h)), C*math.sin(math.radians(h))
        l_ = L + 0.3963377774*a + 0.2158037573*b
        m_ = L - 0.1055613458*a - 0.0638541728*b
        s_ = L - 0.0894841775*a - 1.2914855480*b
        l, m, s = l_**3, m_**3, s_**3
        r = 4.0767416621*l - 3.3077115913*m + 0.2309699292*s
        g = -1.2684380046*l + 2.6097574011*m - 0.3413193965*s
        bb = -0.0041960863*l - 0.7034186147*m + 1.7076147010*s
        return r, g, bb
    while True:  # reduce chroma until in gamut
        rgb = conv(C)
        if all(-1e-4 <= x <= 1+1e-4 for x in rgb) or C <= 0: break
        C -= 0.002
    enc = lambda x: 12.92*x if x <= 0.0031308 else 1.055*x**(1/2.4) - 0.055
    return tuple(min(255, max(0, round(enc(max(0, x))*255))) for x in rgb)

def hx(L, C, h, a=None):
    r, g, b = oklch_to_srgb(L, C, h)
    s = f"#{r:02x}{g:02x}{b:02x}"
    return s + (f"{round(a*255):02x}" if a is not None else "ff")

def lin(c): c /= 255; return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
def rgbof(s): return [int(s[i:i+2], 16) for i in (1, 3, 5)]
def wcag(a, b):
    Y = lambda s: sum(w*lin(c) for w, c in zip((0.2126, 0.7152, 0.0722), rgbof(s)))
    y1, y2 = sorted((Y(a), Y(b)), reverse=True)
    return (y1+0.05)/(y2+0.05)
def apca(txt, bg):
    Y = lambda s: sum(w*(c/255)**2.4 for w, c in zip((0.2126729, 0.7151522, 0.0721750), rgbof(s)))
    clamp = lambda y: y + (0.022-y)**1.414 if y < 0.022 else y
    yt, yb = clamp(Y(txt)), clamp(Y(bg))
    if yb > yt:
        S = (yb**0.56 - yt**0.57)*1.14; return 0 if S < 0.1 else (S-0.027)*100
    S = (yb**0.65 - yt**0.62)*1.14; return 0 if S > -0.1 else (S+0.027)*100


def terminal_palette(p):
    """16 ANSI colors as #rrggbbff. Bright = a step lighter, same hue/chroma."""
    N, T = p["neutral"], p["term"]
    g = lambda L: hx(L, N["c"], N["h"])
    step = T["bright_step"]
    normal = [g(T["black"])] + [hx(*T[k]) for k in ("red","green","yellow","blue","magenta","cyan")] + [g(T["white"])]
    bright = [g(T["bright_black"])] + [hx(T[k][0]+step, T[k][1], T[k][2]) for k in ("red","green","yellow","blue","magenta","cyan")] + [g(T["bright_white"])]
    return normal + bright

def blend(top, bottom, a):
    t, b = rgbof(top), rgbof(bottom)
    return "#" + "".join(f"{round(x*a + y*(1-a)):02x}" for x, y in zip(t, b))

def ghostty(t, p):
    s = t["style"]; bg = s["editor.background"][:7]; fg = s["editor.foreground"][:7]
    cur = hx(*p["accent"]["cursor"])[:7]
    sel = blend(hx(*p["accent"]["selection"])[:7], bg, p["sel_a"] + 0.08)
    lines = [f"palette = {i}={c[:7]}" for i, c in enumerate(terminal_palette(p))]
    lines += [f"background = {bg}", f"foreground = {fg}", f"cursor-color = {cur}", f"cursor-text = {bg}",
              f"selection-background = {sel}", f"selection-foreground = {fg}"]
    return "\n".join(lines) + "\n"

def nvim_palette(t, p):
    """Opaque hex colors for Neovim (no alpha support), blended over the editor bg."""
    s = t["style"]; bg = s["editor.background"][:7]; A = p["accent"]
    o = lambda k: s[k][:7]
    a = lambda k: hx(*A[k])[:7]
    syn = lambda k: s["syntax"][k]["color"][:7]
    d = p["dark"]
    return {
        "bg": bg, "fg": o("editor.foreground"), "surface": o("panel.background"), "elev": o("elevated_surface.background"),
        "active_line": o("editor.active_line.background"), "border": o("border"), "element_sel": o("element.selected"),
        "muted": o("text.muted"), "dim": o("text.placeholder"), "lineno": o("editor.line_number"),
        "indent": o("editor.indent_guide"), "indent_active": o("editor.indent_guide_active"),
        "punct": syn("punctuation"), "comment": syn("comment"), "string": syn("string"), "keyword": syn("keyword"),
        "function": syn("function"), "type": syn("type"), "constant": syn("constant"),
        "error": o("error"), "warn": o("warning"), "info": o("info"), "hint": o("hint"),
        "focus": a("focus"), "cursor": a("cursor"),
        "selection": blend(a("selection"), bg, p["sel_a"] + 0.08),
        "search": blend(a("constant"), bg, 0.30 if d else 0.24),
        "highlight": blend(a("selection"), bg, 0.16), "highlight_write": blend(a("selection"), bg, 0.26),
        "add_bg": blend(a("string"), bg, 0.14), "change_bg": blend(a("function"), bg, 0.12),
        "change_text_bg": blend(a("function"), bg, 0.26), "delete_bg": blend(a("error"), bg, 0.14),
        "error_bg": blend(a("error"), bg, 0.10), "warn_bg": blend(a("constant"), bg, 0.10),
        "info_bg": blend(a("function"), bg, 0.10), "hint_bg": blend(a("comment"), bg, 0.10),
        "term": [x[:7] for x in terminal_palette(p)],
    }

def nvim_lua(pairs, template_path):
    out = []
    for mode, pal in pairs:
        items = []
        for k, v in pal.items():
            key = f"['{k}']" if k == "function" else k
            val = "{ " + ", ".join(f"'{x}'" for x in v) + " }" if isinstance(v, list) else f"'{v}'"
            items.append(f"    {key} = {val},")
        out.append(f"  {mode} = {{\n" + "\n".join(items) + "\n  },")
    return open(template_path).read().replace("  --PALETTES--", "\n".join(out))

def hex_to_oklch(h):
    r, g, b = (lin(x) for x in rgbof(h))
    l = (0.4122214708*r + 0.5363325363*g + 0.0514459929*b) ** (1/3)
    m = (0.2119034982*r + 0.6806995451*g + 0.1073969566*b) ** (1/3)
    s_ = (0.0883024619*r + 0.2817188376*g + 0.6299787005*b) ** (1/3)
    L = 0.2104542553*l + 0.7936177850*m - 0.0040720468*s_
    a = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s_
    bb = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s_
    return L, math.hypot(a, bb), math.atan2(bb, a) % (2*math.pi)

def xcode_theme(t, p):
    """Xcode 27+ workspace theme (.xcworkspacecolortheme). Colors are OKLCH of the exact sRGB hexes used elsewhere."""
    s = t["style"]; bg = s["editor.background"][:7]; A = p["accent"]
    syn = lambda k: s["syntax"][k]["color"][:7]
    def col(h):
        L, C, H = hex_to_oklch(h)
        return {"chroma": {"exact": C}, "gamut": "P3", "hue": {"radians": H}, "lightness": {"exact": L}, "opacity": 1}
    fg, kw, fn, ty, st, co, cm, pu = (s["editor.foreground"][:7], syn("keyword"), syn("function"), syn("type"),
                                      syn("string"), syn("constant"), syn("comment"), syn("punctuation"))
    m = {
        "plainText": fg, "comment": cm, "commentEmphasized": s["text.muted"][:7], "markdown": cm,
        "keyword": kw, "keyword.attribute": pu, "preprocessor": kw, "preprocessor.macro": co, "preprocessor.macroSystem": co,
        "string": st, "string.regex": st, "number": co, "number.character": st,
        "typeDeclaration": ty, "memberDeclaration": fn,
        "projectType": ty, "projectType.class": ty, "projectType.type": ty,
        "otherType": ty, "otherType.class": ty, "otherType.type": ty,
        "projectMember": fg, "projectMember.function": fn, "projectMember.variable": fg, "projectMember.constant": co,
        "otherMember": fg, "otherMember.function": fn, "otherMember.variable": fg, "otherMember.constant": co,
        "link": fn, "debugger": s["text.muted"][:7], "invisibles": s["editor.line_number"][:7],
        "insertionPointColor": hx(*A["cursor"])[:7],
    }
    overrides = {k: {"color": col(v)} for k, v in m.items()}
    overrides["currentLineHighlight"] = {"colorWithOpacity": col(s["editor.active_line.background"][:7])}
    overrides["selectedTextBackgroundColor"] = {"colorWithOpacity": col(blend(hx(*A["selection"])[:7], bg, p["sel_a"] + 0.08))}
    return {"fileVersion": 1, "recipe": {
        "background": {"customColor": col(bg)},
        "colorScheme": t["appearance"],
        "palette": {"colorOverrides": dict(sorted(overrides.items())),
                    "primary": {"custom": col(fn)}, "secondary": {"custom": col(s["panel.background"][:7])}}},
        "showsInAllColorSchemes": False}

def build(name, appearance, p):
    N, A = p["neutral"], p["accent"]
    n = lambda L, a=None: hx(L, N["c"], N["h"], a)
    acc = lambda k, a=None: hx(*A[k], a)
    d = p["dark"]
    bg, fg = n(p["bg"]), hx(*p["fg"])
    sur = n(p["bg"] + (0.025 if d else -0.025))     # panels/tabbar
    elev = n(p["bg"] + (0.045 if d else -0.012))
    border = n(p["bg"] + (0.09 if d else -0.11))
    bvar = n(p["bg"] + (0.055 if d else -0.065))
    muted = n(p["muted"]); dim = n(p["dim"]); lineno = n(p["lineno"])
    sel = acc("selection", p["sel_a"])
    status = lambda k: acc(k)
    c = {
      "background": sur, "surface.background": sur, "elevated_surface.background": elev,
      "border": border, "border.variant": bvar, "border.focused": acc("focus"),
      "border.selected": acc("focus"), "border.transparent": "#00000000", "border.disabled": bvar,
      "element.background": elev, "element.hover": n(p["bg"] + (0.07 if d else -0.05)),
      "element.active": n(p["bg"] + (0.10 if d else -0.08)), "element.selected": n(p["bg"] + (0.09 if d else -0.07)),
      "element.disabled": elev, "drop_target.background": acc("focus", 0.15),
      "ghost_element.background": "#00000000", "ghost_element.hover": n(p["bg"] + (0.06 if d else -0.045)),
      "ghost_element.active": n(p["bg"] + (0.09 if d else -0.07)), "ghost_element.selected": n(p["bg"] + (0.08 if d else -0.06)),
      "ghost_element.disabled": "#00000000",
      "text": fg, "text.muted": muted, "text.placeholder": dim, "text.disabled": dim, "text.accent": acc("focus"),
      "icon": muted, "icon.muted": dim, "icon.disabled": dim, "icon.placeholder": dim, "icon.accent": acc("focus"),
      "status_bar.background": sur, "title_bar.background": sur, "title_bar.inactive_background": sur,
      "toolbar.background": bg, "tab_bar.background": sur, "tab.inactive_background": sur, "tab.active_background": bg,
      "search.match_background": acc("constant", 0.28 if d else 0.22),
      "panel.background": sur, "panel.focused_border": acc("focus"), "pane.focused_border": "#00000000",
      "pane_group.border": border,
      "scrollbar.thumb.background": n(p["muted"], 0.22), "scrollbar.thumb.hover_background": n(p["muted"], 0.4),
      "scrollbar.thumb.border": "#00000000", "scrollbar.track.background": "#00000000", "scrollbar.track.border": "#00000000",
      "editor.foreground": fg, "editor.background": bg, "editor.gutter.background": bg,
      "editor.subheader.background": sur,
      "editor.active_line.background": n(p["bg"] + (0.025 if d else -0.018)),
      "editor.highlighted_line.background": n(p["bg"] + (0.04 if d else -0.03)),
      "editor.line_number": lineno, "editor.active_line_number": muted,
      "editor.invisible": n(p["lineno"], 0.6), "editor.wrap_guide": bvar, "editor.active_wrap_guide": border,
      "editor.indent_guide": n(p["bg"] + (0.05 if d else -0.05)), "editor.indent_guide_active": n(p["bg"] + (0.12 if d else -0.14)),
      "editor.document_highlight.read_background": acc("selection", 0.12),
      "editor.document_highlight.write_background": acc("selection", 0.2),
      "editor.document_highlight.bracket_background": acc("selection", 0.18),
      "link_text.hover": acc("focus"),
      "terminal.background": bg, "terminal.foreground": fg, "terminal.bright_foreground": fg, "terminal.dim_foreground": muted,
    }
    # ANSI derived from the syntax hues
    # shared 16-color terminal palette (also exported for Rex/Ghostty)
    ansi = terminal_palette(p)
    names = ["black","red","green","yellow","blue","magenta","cyan","white"]
    for i, k in enumerate(names):
        c[f"terminal.ansi.{k}"] = ansi[i]; c[f"terminal.ansi.bright_{k}"] = ansi[i+8]
        c[f"terminal.ansi.dim_{k}"] = ansi[i][:7] + "aa"
    for st, key in [("error","error"),("warning","constant"),("info","function"),("hint","comment"),("success","string"),
                    ("created","string"),("modified","function"),("deleted","error"),("conflict","constant"),
                    ("renamed","type"),("predictive","comment"),("unreachable","comment"),("hidden","comment"),("ignored","comment")]:
        c[st] = status(key); c[f"{st}.background"] = acc(key, 0.12); c[f"{st}.border"] = acc(key, 0.4)
    for vc, key in [("added","string"),("modified","function"),("deleted","error"),("conflict","constant"),
                    ("renamed","type"),("ignored","comment")]:
        c[f"version_control.{vc}"] = acc(key)
    c["players"] = [{"cursor": acc("cursor"), "background": acc("cursor"), "selection": sel}] + [
        {"cursor": acc(k), "background": acc(k), "selection": acc(k, 0.2)} for k in ("string", "keyword", "type", "constant")]
    S = lambda k, **kw: {"color": acc(k), **kw}
    FG = {"color": fg}; PUNCT = {"color": hx(*p["punct"])}
    c["syntax"] = {
      # the only colored categories: comments, strings, keywords, functions, types, literals
      "comment": S("comment", font_style="italic"), "comment.doc": S("comment", font_style="italic"),
      "string": S("string"), "string.special": S("string"), "string.special.symbol": S("constant"),
      "string.escape": S("constant"), "string.regex": S("string"), "text.literal": S("string"),
      "keyword": S("keyword"), "preproc": S("keyword"), "tag": S("keyword"),
      "function": S("function"), "function.method": S("function"), "function.definition": S("function"),
      "constructor": S("type"), "type": S("type"), "type.builtin": S("type"), "enum": S("type"),
      "number": S("constant"), "boolean": S("constant"), "constant": S("constant"), "constant.builtin": S("constant"),
      "variant": S("constant"),
      # everything else stays plain text so the colors above stand out as structure
      "variable": FG, "variable.special": {"color": fg, "font_style": "italic"}, "variable.parameter": FG,
      "property": FG, "attribute": PUNCT, "label": FG, "embedded": FG, "primary": FG,
      "operator": PUNCT, "punctuation": PUNCT, "punctuation.bracket": PUNCT, "punctuation.delimiter": PUNCT,
      "punctuation.list_marker": S("keyword"), "punctuation.special": S("keyword"),
      "title": {"color": fg}, "emphasis": {"color": fg, "font_style": "italic"},
      "emphasis.strong": {"color": fg},
      "link_text": S("function"), "link_uri": S("type"), "hint": S("comment"), "predictive": S("comment", font_style="italic"),
    }
    return {"name": name, "appearance": appearance, "style": c}

light = dict(dark=False, bg=0.975, neutral=dict(c=0.004, h=250), fg=(0.33, 0.012, 255),
    muted=0.50, dim=0.66, lineno=0.72, ansi_black=0.30, ansi_white=0.85,
    term=dict(black=0.33, white=0.86, bright_black=0.56, bright_white=0.94, bright_step=0.06,
              red=(0.52, 0.17, 30), green=(0.46, 0.11, 145), yellow=(0.52, 0.11, 80),
              blue=(0.45, 0.12, 250), magenta=(0.46, 0.13, 315), cyan=(0.46, 0.08, 195)), punct=(0.47, 0.010, 255), sel_a=0.22,
    accent=dict(keyword=(0.48, 0.16, 18), function=(0.45, 0.12, 250), type=(0.46, 0.08, 195),
                string=(0.46, 0.11, 145), constant=(0.47, 0.11, 55), comment=(0.56, 0.025, 160),
                error=(0.52, 0.17, 30), focus=(0.55, 0.12, 250), selection=(0.60, 0.12, 250), cursor=(0.50, 0.15, 250)))
dark = dict(dark=True, bg=0.251, neutral=dict(c=0.0025, h=70), fg=(0.87, 0.012, 80),
    muted=0.73, dim=0.58, lineno=0.53, ansi_black=0.32, ansi_white=0.87,
    term=dict(black=0.33, white=0.80, bright_black=0.60, bright_white=0.93, bright_step=0.06,
              red=(0.72, 0.14, 25), green=(0.78, 0.08, 125), yellow=(0.82, 0.10, 85),
              blue=(0.76, 0.07, 230), magenta=(0.74, 0.09, 320), cyan=(0.77, 0.06, 185)), punct=(0.74, 0.009, 75), sel_a=0.28,
    accent=dict(keyword=(0.78, 0.13, 15), function=(0.815, 0.065, 230), type=(0.815, 0.055, 185),
                string=(0.815, 0.08, 125), constant=(0.82, 0.085, 60), comment=(0.70, 0.016, 100),
                error=(0.72, 0.14, 32), focus=(0.70, 0.07, 60), selection=(0.60, 0.07, 60), cursor=(0.82, 0.11, 65)))

NAME = "Wisp Material"
themes = [build(f"{NAME} Light", "light", light), build(f"{NAME} Dark", "dark", dark)]


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    here = os.path.dirname(os.path.abspath(__file__))

    # Zed (also a valid Zed extension: zed/extension.toml + zed/themes/)
    zed = {"$schema": "https://zed.dev/schema/themes/v0.2.0.json", "name": NAME, "author": "charliewkelley", "themes": themes}
    write(os.path.join(root, "zed", "themes", "wisp-material.json"), json.dumps(zed, indent=2) + "\n")

    # Ghostty, and Rex (which imports Ghostty theme files)
    for t, p in zip(themes, (light, dark)):
        for app in ("ghostty", "rex"):
            write(os.path.join(root, app, t["name"]), ghostty(t, p))

    # Neovim
    lua = nvim_lua([("light", nvim_palette(themes[0], light)), ("dark", nvim_palette(themes[1], dark))],
                   os.path.join(here, "nvim_template.lua"))
    write(os.path.join(root, "neovim", "colors", "wisp-material.lua"), lua)

    # Xcode 27+ (.xcworkspacecolortheme)
    for t, p in zip(themes, (light, dark)):
        write(os.path.join(root, "xcode", t["name"] + ".xcworkspacecolortheme"), json.dumps(xcode_theme(t, p), indent=2) + "\n")

    # Contrast report
    for t in themes:
        s = t["style"]; bg = s["editor.background"]
        print(f"\n{t['name']}  bg {bg[:7]}  fg {s['text'][:7]}")
        for k in ["text", "comment", "string", "keyword", "function", "type", "constant", "punctuation", "text.muted", "editor.line_number"]:
            col = s["syntax"][k]["color"] if k in s["syntax"] else s[k]
            print(f"  {k:20s} {col[:7]}  WCAG {wcag(col[:7], bg):5.1f}  APCA Lc {abs(apca(col[:7], bg)):5.1f}")
