"""Envolve os SVGs gerados numa janela de terminal (moldura) com o mesmo estilo do cabecalho."""
import re, sys, html
from pathlib import Path

FONT = "font-family:'Fira Code','JetBrains Mono','SFMono-Regular',Menlo,Consolas,'Courier New',monospace"
GREEN, DIM, BG, BAR_BG = "#00FF9C", "#3FB27F", "#000000", "#0A1A12"


def parse(svg_text):
    m = re.search(r"<svg\b([^>]*)>(.*)</svg>\s*$", svg_text, re.S)
    attrs, inner = m.group(1), m.group(2)
    def get(name):
        a = re.search(rf"""\b{name}\s*=\s*["']([^"']*)["']""", attrs)
        return a.group(1) if a else None
    vb = get("viewBox")
    w, h = get("width"), get("height")
    if vb:
        vx, vy, vw, vh = [float(x) for x in vb.replace(",", " ").split()]
    num = lambda v: float(re.sub(r"[^\d.]", "", v)) if v and "%" not in v else None
    w, h = num(w) or vw, num(h) or vh
    if not vb:
        vb = f"0 0 {w} {h}"
    keep = re.sub(r"""\b(width|height|x|y|viewBox|style|role|aria-labelledby)\s*=\s*["'][^"']*["']""", "", attrs)
    return w, h, vb, keep, inner


def window(title, inner_svg, out, min_h=None, bg=BG):
    try:
        w, h, vb, keep, inner = parse(inner_svg)
    except Exception as e:  # ficheiro vazio ou invalido: mantem a janela anterior
        print("skip", out, e)
        return
    k = max(1.0, w / 900)          # janelas grandes: barra proporcional
    BAR, PAD = 34 * k, 14 * k
    W = w + 2 * PAD
    content_h = max(h, (min_h or 0))
    H = BAR + content_h + 2 * PAD
    oy = BAR + PAD + (content_h - h) / 2
    t = html.escape(title)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">
  <defs><pattern id="wf-scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="{GREEN}" fill-opacity="0.03"/></pattern></defs>
  <rect width="{W:.0f}" height="{H:.0f}" rx="{12*k:.0f}" fill="{bg}"/>
  <rect x="1" y="1" width="{W-2:.0f}" height="{BAR:.1f}" rx="{11*k:.0f}" fill="{BAR_BG}"/>
  <rect x="1" y="{BAR-12*k:.1f}" width="{W-2:.0f}" height="{12*k:.1f}" fill="{BAR_BG}"/>
  <line x1="1" y1="{BAR:.1f}" x2="{W-1:.0f}" y2="{BAR:.1f}" stroke="{GREEN}" stroke-opacity="0.25" stroke-width="{k:.2f}"/>
  <circle cx="{22*k:.1f}" cy="{BAR/2:.1f}" r="{6*k:.1f}" fill="#FF5F56"/><circle cx="{42*k:.1f}" cy="{BAR/2:.1f}" r="{6*k:.1f}" fill="#FFBD2E"/><circle cx="{62*k:.1f}" cy="{BAR/2:.1f}" r="{6*k:.1f}" fill="#27C93F"/>
  <text x="{W/2:.0f}" y="{BAR/2+5*k:.1f}" text-anchor="middle" font-size="{13*k:.1f}" fill="{DIM}" style="{FONT}">{t}</text>
  <svg x="{PAD}" y="{oy:.1f}" width="{w:.0f}" height="{h:.0f}" viewBox="{vb}"{keep}>{inner}</svg>
  <rect width="{W:.0f}" height="{H:.0f}" rx="{12*k:.0f}" fill="url(#wf-scan)" pointer-events="none"/>
  <rect x="1" y="1" width="{W-2:.0f}" height="{H-2:.0f}" rx="{12*k:.0f}" fill="none" stroke="{GREEN}" stroke-opacity="0.35" stroke-width="{2*k:.1f}"/>
</svg>
'''
    Path(out).write_text(svg, encoding="utf-8")
    print("framed", out, f"{W:.0f}x{H:.0f}")


def whoami():
    lines = [
        ("p", "cat sobre.txt"),
        ("o", "Desenvolvedor focado em soluções escaláveis, arquitetura de"),
        ("o", "software robusta e implementação de código limpo."),
        ("", ""),
        ("p", "ls ./foco"),
        ("d", "backend/          <c># C#, Python</c>"),
        ("d", "frontend/         <c># React, JavaScript, Web Design</c>"),
        ("d", "nexum-domotics/   <c># colaborador</c>"),
        ("", ""),
        ("p", "echo $STATUS"),
        ("ok", "sempre a aprender algo novo"),
    ]
    y, rows = 28, []
    for kind, txt in lines:
        if kind == "p":
            rows.append(f'<text x="0" y="{y}" fill="{GREEN}">ricardo@portugal:~$ <tspan fill="#E6EDF3">{html.escape(txt)}</tspan></text>')
        elif kind == "o":
            rows.append(f'<text x="18" y="{y}" fill="#C9D1D9">{html.escape(txt)}</text>')
        elif kind == "d":
            t = html.escape(txt).replace("&lt;c&gt;", f'<tspan fill="{DIM}">').replace("&lt;/c&gt;", "</tspan>")
            rows.append(f'<text x="18" y="{y}" fill="{GREEN}" xml:space="preserve">{t}</text>')
        elif kind == "ok":
            rows.append(f'<text x="18" y="{y}" fill="#C9D1D9">[ <tspan fill="{GREEN}">OK</tspan> ] {html.escape(txt)}<tspan class="wf-cur" fill="{GREEN}">█</tspan></text>')
        y += 26
    body = "\n".join(rows)
    inner = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{y}" viewBox="0 0 900 {y}">
<style>.wf-cur{{animation:wfblink 1s steps(1) infinite}}@keyframes wfblink{{50%{{opacity:0}}}}</style>
<g font-size="17" style="{FONT}">{body}</g></svg>'''
    return inner


if __name__ == "__main__":
    P = Path("profile")
    pairs = [("$ git stats", "stats.svg", "win-stats.svg"), ("$ top --langs", "top-langs.svg", "win-langs.svg")]
    # stats + linguagens lado a lado com a mesma altura
    hs = [parse((P / s).read_text())[1] for _, s, _ in pairs]
    for title, src, dst in pairs:
        window(title, (P / src).read_text(), P / dst, min_h=max(hs))
    if (P / "streak.svg").exists():
        window("~/scripts/streak.sh", (P / "streak.svg").read_text(), P / "win-streak.svg")
    d3 = Path("profile-3d-contrib/profile-night-green.svg")
    if d3.exists():
        window("render --3d contribuicoes", d3.read_text(), P / "win-3d.svg", bg="#00000f")
    for name, title in [("skills.svg", "ls ~/stack"), ("snake.svg", "./snake.sh")]:
        f = P / ("_" + name)
        if f.exists():
            txt = f.read_text()
            if name == "snake.svg":
                txt = txt.replace("--cs:purple", "--cs:#00FF9C")
            window(title, txt, P / ("win-" + name.replace("skills", "stack")))
            f.unlink()
    window("ricardo@portugal: ~ — whoami", whoami(), P / "win-whoami.svg")
