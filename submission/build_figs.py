"""전이 사다리 리포트 → 발표용 그림(SVG). 갈래마다 단별 향상(Δ1·Δ2·Δ3) 막대와 95% 구간.

    python submission/build_figs.py
    → submission/img/final_delta_exp1.svg, final_delta_exp2.svg

수치는 evolve/reports/ladder-exp{1,2}-week09.json 에서 그대로 읽는다(손으로 옮기지 않는다).
PNG 는 브라우저로 SVG 를 열어 캡처한다(PPTX 에 넣기 위해).
"""
import html
import json
from pathlib import Path

D = Path(__file__).parent
REPORTS = D.parent / "evolve" / "reports"

# 색: 단(1·2·3)은 정체성 구분이므로 범주형 3색. 색각 이상 구분 검증 통과(연두는 대비가 낮아 막대마다 라벨을 붙인다)
RUNGS = [("d1", "1단 기출", "#2a78d6"), ("d2", "2단 바꿔 쓴 기출", "#eb6834"), ("d3", "3단 다른 측면", "#1baf7a")]
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
FONT = "'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif"
ARMS = {
    "exp1": [("seen", "기출을 봄"), ("concept", "개념만 봄")],
    "exp2": [("seen", "기출을 봄 (처치 없음)"), ("seen+ce", "기출 + 반례"), ("seen+rev", "기출 + 고쳐 쓰기 (대조)")],
}
W, GAP, LABEL_W, VALUE_W = 1164, 32, 124, 62
ROW_H, BAR_H = 44, 22
X_MIN, X_MAX, TICKS = -4, 60, (0, 20, 40, 60)
SCALE = 2  # 캡처 해상도 배율
PAD = 14  # 그림 바깥 여백(슬라이드에서 테두리에 글자가 붙지 않게)


def pct(v):
    return ("%+.1f" % (v * 100)).replace("-", "−")


def bar(x0, x, y, h, color):
    """기준선 쪽은 직각, 값 쪽 끝만 4px 둥글게."""
    r = min(4, abs(x - x0))
    return f'<path d="M{x0:.1f},{y} H{x - r:.1f} Q{x:.1f},{y} {x:.1f},{y + r} V{y + h - r} Q{x:.1f},{y + h} {x - r:.1f},{y + h} H{x0:.1f} Z" fill="{color}"/>'


def figure(exp):
    r = json.loads((REPORTS / f"ladder-{exp}-week09.json").read_text(encoding="utf-8"))
    assert not r["mock"], "mock 리포트로는 그림을 만들지 않는다"
    arms = ARMS[exp]
    pw = (W - GAP * (len(arms) - 1)) / len(arms)
    top, head = 40, 58
    plot_h = ROW_H * len(RUNGS)
    H = top + head + plot_h + 52
    fw, fh = W + 2 * PAD, H + 2 * PAD
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{fw * SCALE}" height="{fh * SCALE}" viewBox="{-PAD} {-PAD} {fw} {fh}" font-family="{FONT}">',
           f'<rect x="{-PAD}" y="{-PAD}" width="{fw}" height="{fh}" fill="#ffffff"/>']
    # 범례: 색 + 이름, 막대와 선의 뜻
    x = 0
    for _, name, color in RUNGS:
        out.append(f'<rect x="{x}" y="6" width="14" height="14" rx="3" fill="{color}"/><text x="{x + 20}" y="18" font-size="14" fill="{INK2}">{html.escape(name)}</text>')
        x += 20 + sum(14 if ord(c) > 0x2000 else 7.5 for c in name) + 26
    out.append(f'<text x="{W}" y="18" font-size="13" fill="{MUTED}" text-anchor="end">막대 = 빈 노트 대비 정답률 향상(%p) · 가로선 = 95% 구간</text>')
    for i, (arm, title) in enumerate(arms):
        b = r["boot"][arm]
        px = i * (pw + GAP)
        x0, x1 = px + LABEL_W, px + pw - VALUE_W
        sx = lambda v: x0 + (v - X_MIN) / (X_MAX - X_MIN) * (x1 - x0)  # noqa: E731
        py = top + head
        o = b["O"]
        out.append(f'<text x="{px}" y="{top + 18}" font-size="18" font-weight="700" fill="{INK}">{html.escape(title)}</text>')
        out.append(f'<text x="{px}" y="{top + 42}" font-size="14" fill="{INK2}">O = Δ1 − Δ3 = <tspan font-weight="700" fill="{INK}">{pct(o["point"])}%p</tspan> [{pct(o["lo"])}, {pct(o["hi"])}]</text>')
        for t in TICKS:
            out.append(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="{py}" y2="{py + plot_h}" stroke="{AXIS if t == 0 else GRID}" stroke-width="1"/>')
            out.append(f'<text x="{sx(t):.1f}" y="{py + plot_h + 18}" font-size="12" fill="{MUTED}" text-anchor="middle">{t}</text>')
        for j, (key, name, color) in enumerate(RUNGS):
            st = b[key]
            y = py + j * ROW_H + (ROW_H - BAR_H) / 2
            cy = y + BAR_H / 2
            short = name.split(" ")[0] + " " + {"d1": "기출", "d2": "바꿔 씀", "d3": "다른 측면"}[key]
            out.append(f'<text x="{x0 - 10}" y="{cy + 5}" font-size="14" fill="{INK2}" text-anchor="end">{html.escape(short)}</text>')
            out.append(bar(sx(0), sx(st["point"] * 100), y, BAR_H, color))
            lo, hi = sx(st["lo"] * 100), sx(st["hi"] * 100)
            out.append(f'<path d="M{lo:.1f},{cy} H{hi:.1f} M{lo:.1f},{cy - 5} V{cy + 5} M{hi:.1f},{cy - 5} V{cy + 5}" stroke="{INK}" stroke-width="1.5" fill="none"/>')
            out.append(f'<text x="{px + pw}" y="{cy + 5}" font-size="15" font-weight="700" fill="{INK}" text-anchor="end">{pct(st["point"])}</text>')
    n = r["n"]
    out.append(f'<text x="0" y="{H - 8}" font-size="12" fill="{MUTED}">9주차 · 문항 {n["T1"]} / {n["T2"]} / {n["T3"]} · 문항당 {r["k"]}회 · {r["rounds"]}라운드 뒤 · {r["date"]} · 동결 커밋 {r["freeze"]["commit"]}</text>')
    out.append("</svg>")
    p = D / "img" / f"final_delta_{exp}.svg"
    p.write_text("\n".join(out), encoding="utf-8")
    print(p.name, f"{W}x{H}", {a: pct(r["boot"][a]["O"]["point"]) for a, _ in arms})


if __name__ == "__main__":
    for e in ("exp1", "exp2"):
        figure(e)
