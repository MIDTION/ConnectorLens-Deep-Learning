import { ChevronDown, CircleCheck, CircleHelp, ImageOff, ScanLine } from "lucide-react";
import type { ReactNode } from "react";
import { noMatch, retryPhoto } from "./connector-data";
import type { Result } from "./connector-data";

type Props = {
  result: Result;
  modelName?: string;
  imageUrl?: string;
  filename?: string;
  cropNote?: string;
  credit?: ReactNode;
};

export function DecisionDetails({ result, modelName, imageUrl, filename, cropNote, credit }: Props) {
  const [first, second] = result.similarities;
  const { minimum_score, minimum_margin, margin } = result.decision;
  const criteria = first ? [
    { label: "คะแนนอันดับแรก", value: first.score, minimum: minimum_score },
    { label: "ส่วนต่างจากอันดับสอง", value: margin, minimum: minimum_margin },
  ] : [];
  const StatusIcon = result.connector ? CircleCheck : CircleHelp;

  return (
    <div className="decision-layout">
      <section className={`decision-verdict${result.connector ? " identified" : ""}`} aria-labelledby="decision-verdict-title">
        <div className="decision-status"><StatusIcon aria-hidden="true" /> ผลการวิเคราะห์</div>
        <h1 id="decision-verdict-title">{result.connector ?? noMatch}</h1>
        <p>{result.connector ? "ชนิดหัวเสียบที่ได้คะแนนสูงสุดและผ่านเกณฑ์" : retryPhoto}</p>
        {modelName && <span className="decision-model">{modelName}</span>}
      </section>

      <figure className="decision-photo">
        <div className="decision-photo-well">
          {imageUrl ? <img src={imageUrl} alt="ภาพหัวเสียบที่ส่งมาวิเคราะห์" /> : <ImageOff aria-hidden="true" />}
        </div>
        <figcaption>
          <strong>ภาพที่วิเคราะห์</strong>
          {filename && <span className="filename">{filename}</span>}
          {cropNote && <span className="caption">{cropNote}</span>}
          {credit}
        </figcaption>
      </figure>

      {first && result.prompt_matches?.length ? (
        <section className="decision-evidence" aria-labelledby="decision-evidence-title">
          <div className="decision-heading">
            <h2 id="decision-evidence-title">ป้ายกำกับประกอบผล</h2>
            <p>{result.connector ? `คำอธิบายของ ${first.connector} ที่โมเดลใช้เทียบกับภาพ`
              : `คำอธิบายของ ${first.connector} ซึ่งได้คะแนนสูงสุดและยังต้องยืนยันชนิด`}</p>
          </div>
          <table className="decision-score-table" aria-labelledby="decision-evidence-title">
            <thead><tr><th scope="col">ป้ายกำกับ</th><th scope="col">คะแนน</th><th scope="col">สเกล %</th></tr></thead>
            <tbody>
              {result.prompt_matches.map(({ labels, score }) => (
                <tr key={labels[0]}>
                  <th scope="row"><div className="decision-tags">{labels.map((label) => <span key={label}>{label}</span>)}</div></th>
                  <SimilarityScore score={score} />
                </tr>
              ))}
            </tbody>
          </table>
          <p className="caption">หนึ่งแถวคือหนึ่งคำอธิบาย ป้ายในแถวเดียวกันใช้คะแนนร่วมกัน</p>
        </section>
      ) : null}

      <section className="decision-panel decision-ranking" aria-labelledby="decision-ranking-title">
        <div className="decision-heading">
          <h2 id="decision-ranking-title">คะแนนความคล้าย</h2>
          <p>เรียงคะแนนของหัวชาร์จแต่ละชนิดจากมากไปน้อย</p>
          {!!result.decision.image_weight && <p>คะแนนรวมมาจากความคล้ายกับภาพฝึก {Math.round(result.decision.image_weight * 100)}% และคำอธิบาย {Math.round((1 - result.decision.image_weight) * 100)}%</p>}
        </div>
        <table className="decision-score-table" aria-labelledby="decision-ranking-title">
          <thead><tr><th scope="col">ชนิดหัวเสียบ</th><th scope="col">คะแนน</th><th scope="col">สเกล %</th></tr></thead>
          <tbody>
            {result.similarities.map(({ connector, score }, rank) => (
              <tr key={connector} className={rank === 0 ? "leading" : undefined}>
                <th scope="row"><span className="decision-rank-label"><span className="mono rank-number">{rank + 1}</span>{connector}</span></th>
                <SimilarityScore score={score} />
              </tr>
            ))}
          </tbody>
        </table>
        <p className="caption">สเกล % แสดงคะแนนความคล้ายคูณ 100 ช่วงคะแนนเดิมคือ −1 ถึง 1</p>
      </section>

      <section className="decision-panel decision-criteria" aria-labelledby="decision-criteria-title">
        <div className="decision-heading">
          <h2 id="decision-criteria-title">เกณฑ์การตัดสินใจ</h2>
          <p>ระบบสรุปชนิดหัวเสียบเมื่อผ่านทุกเกณฑ์</p>
          {result.auto_crop && <p>ระบบตัดขอบพื้นหลังอัตโนมัติก่อนวิเคราะห์</p>}
          {result.decision.other_score != null && result.decision.text_score != null &&
            <p>คะแนนคำอธิบายหัวชาร์จ ({result.decision.text_score.toFixed(3)}) ต้องสูงกว่าวัตถุอื่น ({result.decision.other_score.toFixed(3)}) · {result.rejection === "unknown" ? "ไม่ผ่าน" : "ผ่าน"}</p>}
        </div>
        {first && second && <p className="decision-pair">{first.connector} เทียบกับ {second.connector}</p>}
        <dl className="decision-checks">
          {criteria.map(({ label, value, minimum }) => {
            const passed = value >= minimum;
            const Icon = passed ? CircleCheck : ScanLine;
            return (
              <div key={label}>
                <dt>{label}</dt>
                <dd className={passed ? "passed" : undefined}><Icon aria-hidden="true" />{passed ? "ผ่าน" : "ต่ำกว่าเกณฑ์"}</dd>
                <dd className="decision-threshold">
                  <span className="mono">{value.toFixed(3)}</span> / ขั้นต่ำ <span className="mono">{minimum.toFixed(3)}</span>
                </dd>
              </div>
            );
          })}
        </dl>
      </section>

      {first && second && <ScoreCalculation result={result} first={first} second={second} />}
    </div>
  );
}

const percentFormat = new Intl.NumberFormat("en-US", { style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1 });

function SimilarityScore({ score }: { score: number }) {
  return <>
    <td className="mono">{score.toFixed(3)}</td>
    <td className="mono">{percentFormat.format(score)}</td>
  </>;
}

function ScoreCalculation({ result, first, second }: {
  result: Result;
  first: Result["similarities"][number];
  second: Result["similarities"][number];
}) {
  const usesText = Boolean(result.prompt_matches);
  const { minimum_score, minimum_margin, margin } = result.decision;

  return (
    <details className="decision-panel decision-calculation">
      <summary>
        <h2>วิธีคำนวณคะแนน</h2>
        <ChevronDown aria-hidden="true" />
      </summary>
      <ol className="decision-calculation-steps">
        <li>
          <h3>แปลงเป็นเวกเตอร์</h3>
          <p>{usesText
            ? "u คือเวกเตอร์ของภาพที่วิเคราะห์ ส่วน v คือเวกเตอร์ตัวแทนของหัวเสียบแต่ละชนิด โมเดลหา v โดยเฉลี่ยเวกเตอร์หน่วยของคำอธิบายทั้ง 3 แบบ แล้วปรับความยาวของผลเฉลี่ยให้เป็น 1"
            : "u คือเวกเตอร์ภาพจาก S2 ที่ฝึกเพิ่ม ส่วน v คือน้ำหนักของตัวจำแนกแต่ละชนิด ระบบใช้ S2 รุ่นเดิมแยกตรวจว่าภาพคล้ายหัวชาร์จมากกว่าวัตถุอื่นหรือไม่"}</p>
        </li>
        <li>
          <h3>คำนวณความคล้ายด้วย Cosine Similarity</h3>
          <code className="decision-equation" dir="ltr">cos(u, v) = (u · v) / (‖u‖ × ‖v‖)</code>
          <p>นำผลคูณจุดของสองเวกเตอร์มาหารด้วยผลคูณของความยาวเวกเตอร์ เมื่อปรับให้ทั้งคู่ยาว 1 ผลคูณจุดจะเป็นคะแนนความคล้ายได้เลย</p>
          <p>ค่าจริงเท่ากับ 1 เมื่อเวกเตอร์ชี้ทิศเดียวกัน ตัวเลขที่แสดงเป็น 1.000 อาจมาจากการปัดทศนิยม คะแนนนี้มีช่วง −1 ถึง 1 และวัดความคล้ายของเวกเตอร์</p>
        </li>
        <li>
          <h3>แทนค่าจากผลของภาพนี้</h3>
          <p>คะแนนอันดับแรกของ <strong>{first.connector}</strong> คือ <span className="mono">{first.score.toFixed(6)}</span> และอันดับสองคือ <strong>{second.connector}</strong> ที่ <span className="mono">{second.score.toFixed(6)}</span></p>
          <code className="decision-equation" dir="ltr">{first.score.toFixed(6)} − {second.score.toFixed(6)} ≈ {margin.toFixed(6)}</code>
          <p>ระบบเทียบคะแนนอันดับแรกกับขั้นต่ำ <span className="mono">{minimum_score.toFixed(3)}</span> และเทียบส่วนต่างกับขั้นต่ำ <span className="mono">{minimum_margin.toFixed(3)}</span> โดยใช้ค่าก่อนปัดเศษ</p>
          <p><strong>{result.connector ? `ผ่านทุกเกณฑ์ จึงสรุปเป็น ${result.connector}` : "ยังผ่านเกณฑ์ไม่ครบ จึงยังระบุชนิดหัวสายไม่ได้"}</strong></p>
        </li>
      </ol>
    </details>
  );
}
