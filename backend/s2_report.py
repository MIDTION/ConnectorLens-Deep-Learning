"""Generate the public, offline S2 results page from measured CSVs."""
import csv
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "dataset/s2-finetune"
EVAL = ROOT / "dataset/evaluation"
MODEL = "mobileclip2-s2-finetuned"


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def curve(history, key, ticks):
    is_acc = key == "accuracy"
    def x(i):
        return 58 + 414*i/(len(history)-1)

    def y(v):
        return 207 - 182*(v-ticks[0])/(ticks[-1]-ticks[0])

    def label(v):
        return f"{v*100:.1f}%" if is_acc else f"{v:.3f}"

    title = "Accuracy" if is_acc else "Loss"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 252" role="img" aria-label="{title} by epoch" font-family="Arial,sans-serif" font-size="13" fill="#c8d4dd">',
           '<rect width="500" height="252" rx="12" fill="#161e24"/>']
    for t in ticks:
        svg.append(f'<path stroke="#364752" d="M58 {y(t)}H472"/><text x="51" y="{y(t)+4}" text-anchor="end">{label(t)}</text>')
    for i in range(len(history)):
        if not i or (i+1)%5 == 0:
            svg.append(f'<text x="{x(i)}" y="226" text-anchor="middle">{i+1}</text>')
    svg.append('<text x="265" y="245" text-anchor="middle">Epoch</text>')
    for series,color,dash in [("train","#ffb953","none"),("val","#80e4ec","6 4")]:
        values = [float(r[series+"_"+key]) for r in history]
        pts = " ".join(f"{x(i):.2f},{y(v):.2f}" for i,v in enumerate(values))
        svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" points="{pts}"/>')
        for i,v in enumerate(values):
            svg.append(f'<circle cx="{x(i)}" cy="{y(v)}" r="2" fill="{color}"><title>{series} · {i+1} · {v:.5f}</title></circle>')
    svg.append('</svg>')
    chart = "".join(svg)
    (RUN / f"{key}.svg").write_text(chart,encoding="utf8")
    return f'<section><h3>{title}</h3>{chart}</section>'


def matrix():
    records = read(EVAL / f"{MODEL}-test-matrix.csv")
    names = list(records[0])[1:]
    short = ["Micro-USB" if n.startswith("Micro-") else n.split(" (")[0] for n in names]
    head = "".join(f'<th scope="col">{escape(n)}</th>' for n in short)
    rows = []
    for i,row in enumerate(records):
        if not sum(int(row[n]) for n in names):
            continue
        cells = []
        for j,n in enumerate(names):
            v = int(row[n])
            style = "hit" if i==j else "miss" if v else ""
            cells.append(f'<td class="{style}" title="{escape(short[i])} → {escape(short[j])}">{v or "·"}</td>')
        rows.append(f'<tr><th scope="row">{escape(short[i])}</th>{"".join(cells)}</tr>')
    return f'<table class="matrix"><thead><tr><th>จริง / ทำนาย</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def main():
    history = read(RUN / "history.csv")
    curves = curve(history,"loss",[0,.05,.1,.15,.2,.25]) + curve(history,"accuracy",[.975,.98,.985,.99,.995,1])
    summary = read(EVAL / "summary.csv")
    groups = {(r["model"],r["set"]):r for r in summary}
    rows = []
    for mid,name in [(MODEL,"S2 Fine-tuned"),("mobileclip2-s2","S2"),("mobileclip2-s0","S0"),("openclip-convnext-large-320","ConvNeXt-Large")]:
        test, camera, other = [groups[mid,s] for s in ("test","camera","other")]
        rows.append(f'<tr><th>{name}</th><td>{test["correct"]}/{test["total"]} · {float(test["accuracy"]):.2%}</td>'
                    f'<td>{float(test["macro_f1"]):.2%}</td><td>{camera["correct"]}/{camera["total"]}</td><td>{other["correct"]}/{other["total"]}</td></tr>')
    best = json.loads((RUN/"summary.json").read_text())["best_epoch"]
    html = f"""<!doctype html><html lang="th"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ConnectorLens · ผลการทดลอง S2</title>
<style>
*{{box-sizing:border-box}}body{{background:#13171c;color:#eef4fa;font:16px/1.55 system-ui,sans-serif;margin:auto;max-width:1120px;padding:clamp(14px,4vw,42px)}}
h1{{font-size:clamp(26px,4vw,42px);margin:12px 0}}h2{{margin:32px 0 6px}}p{{color:#becbd7;margin:8px 0 15px}}
b,a,strong{{color:#ffb953}}em{{color:#80e4ec;font-style:normal}}.plots{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:20px}}
svg{{width:100%;display:block}}section,.scroll{{min-width:0;background:linear-gradient(#2d363f,#212831);border:1px solid #48525b;border-radius:15px;box-shadow:0 4px 8px #0006}}section{{padding:14px}}h3{{margin:0 0 8px}}
.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;white-space:nowrap}}
td,th{{padding:12px;text-align:center;border:1px solid #414d58}}th:first-child{{background:#28323a;text-align:left;position:sticky;left:0}}
.matrix thead th:not(:first-child){{writing-mode:vertical-rl;text-align:left;font-size:13px}}
.matrix td{{padding:7px;min-width:40px;color:#9aaab8}}.matrix .hit{{background:#17554d;color:#fff}}.matrix .miss{{background:#803d2f;color:#fff}}
</style><a href="/">ConnectorLens</a><h1>MobileCLIP2-S2 Fine-tuned</h1>
<p>ฝึกด้วยภาพ 129 ภาพและภาพปรับแสงกับมุมอีก 129 ภาพ ใช้ชุดตรวจสอบ 24 ภาพเพื่อเลือกรอบที่มี Validation Loss ต่ำที่สุด (รอบที่ {best})</p>
<h2>ผลทดสอบเมื่อเปิดการคัดภาพที่ไม่รองรับ</h2>
<p>ชุดหลักมี 11 ชนิด ชุดภาพกล้องมี 4 ชนิด ทั้งสองชุดนับการไม่ตอบเป็นพลาด ส่วนคอลัมน์สุดท้ายนับจำนวนภาพวัตถุอื่นที่ระบบปฏิเสธได้ถูกต้อง</p>
<div tabindex="0" class="scroll"><table><thead><tr><th>โมเดล</th><th>ชุดหลัก</th><th>Macro F1 ชุดหลัก</th><th>ภาพกล้อง</th><th>ปฏิเสธถูก</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<h2>การเรียนรู้ตลอด {len(history)} รอบ</h2>
<p><b>━━ ชุดฝึก</b>　<em>┄┄ ชุดตรวจสอบ</em>　กราฟ Accuracy ขยายช่วง 97.5–100% เส้นซ้อนกันในรอบที่ได้คะแนนเท่ากัน</p>
<div class="plots">{curves}</div>
<h2>Confusion Matrix · ชุดหลัก</h2>
<p>แถวคือชนิดจริง คอลัมน์คือผลทำนาย จุดแทนศูนย์ สีเขียวคือทายถูก สีแดงคือทายผิด Unknown คือไม่สรุปชนิด</p>
<div tabindex="0" class="scroll">{matrix()}</div>
<p>ภาพทดสอบมีเพียง 2–4 ภาพต่อชนิด และใช้ชุดเดิมวัดผลหลายรอบ ผลนี้ยังไม่สะท้อนความแม่นยำในทุกสภาพแสงและทุกอุปกรณ์</p></html>"""
    (ROOT/"public/s2-results.html").write_text(html,encoding="utf8")


if __name__ == "__main__":
    main()
