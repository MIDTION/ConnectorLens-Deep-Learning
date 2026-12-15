"use client";

import {
  ArrowLeft, ArrowRight, Cable, Camera, ChartNoAxesCombined, CircleAlert,
  CircleCheck, CircleHelp, Crop as CropIcon, FileUp, History, Hourglass, ImagePlus, ScanLine, X,
} from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState } from "react";
import type { ReactNode } from "react";
import { allowedTypes, useAnalysis } from "./analysis-state";
import type { Crop } from "./analysis-state";
import {
  connectors, models, noMatch, retryPhoto, samplePath, samples,
} from "./connector-data";
import type { ModelId, Result, Sample, SampleId } from "./connector-data";
import { DecisionDetails } from "./decision-details";
import { CableDisplay } from "./cable-display";

const firstSample = samples[0];
const modelName = (id: ModelId) => models.find((model) => model.id === id)?.name;

function Header({ screen }: { screen: "results" | "upload" | "details" }) {
  return (
    <header className="site-header glass">
      <div className="frame header-content">
        {screen === "details" ? (
          <div className="brand">
            <Link href="/" className="button"><ArrowLeft /> กลับหน้าหลัก</Link>
            <div><strong>รายละเอียดการตัดสินใจ</strong><small>ConnectorLens</small></div>
          </div>
        ) : (
          <Link href="/" className="brand">
            <span className="brand-mark"><Cable /></span>
            <div><strong>ConnectorLens</strong><small>ระบบจำแนกหัวต่อสายชาร์จจากภาพ</small></div>
          </Link>
        )}
        <nav aria-label="นำทางระหว่างหน้า">
          {screen === "results" && <Link href="/upload" className="nav-pill"><FileUp /> อัปโหลด</Link>}
          {screen === "upload" && <Link href="/" className="nav-pill"><ChartNoAxesCombined /> หน้าผลลัพธ์</Link>}
          <Link href="/logs" className="nav-pill" prefetch={false}><History /> ประวัติ</Link>
          <a href="/s2-results.html" className="nav-pill" target="_blank" rel="noopener"><ChartNoAxesCombined /> ผลการทดลอง</a>
        </nav>
      </div>
    </header>
  );
}

function Heading({ title, children }: { title: string; children: ReactNode }) {
  return <div className="heading"><h1>{title}</h1><p>{children}</p></div>;
}

function SampleChoices({ selected, onSelect, thumbnails = false, disabled = false }: {
  selected?: SampleId; onSelect: (sample: Sample) => void; thumbnails?: boolean; disabled?: boolean;
}) {
  return (
    <div className={thumbnails ? "sample-grid" : "sample-pills"} role="group" aria-label="เลือกภาพตัวอย่าง">
      {samples.map((sample) => (
        <button key={sample.id} type="button" className={thumbnails ? "sample-thumbnail" : "sample-pill"}
          aria-pressed={selected === sample.id} disabled={disabled} onClick={() => onSelect(sample)}>
          {thumbnails && <img src={samplePath(sample)} alt="" width={40} height={40} />}
          {sample.name}
        </button>
      ))}
    </div>
  );
}

function PhotoCredit({ sample }: { sample?: Sample }) {
  if (!sample || !("credit" in sample)) return null;
  return <a className="photo-credit" href={sample.source} target="_blank" rel="noreferrer">{sample.credit}</a>;
}

const rotations = ["0", "90", "180", "270"] as const;

function CropPicker({ source, children }: { source: string; children?: ReactNode }) {
  const { busy, crop, rotation, changeCrop, changeRotation } = useAnalysis();
  const [open, setOpen] = useState(false);
  const [first, setFirst] = useState<[number, number]>();
  const [cursor, setCursor] = useState<[number, number]>([0.5, 0.5]);
  const [message, setMessage] = useState("");

  function chooseCorner(point: [number, number]) {
    if (!first) {
      setFirst(point);
      setMessage("");
      return;
    }
    const [x, y] = point;
    const [startX, startY] = first;
    const region: Crop = [Math.min(x, startX), Math.min(y, startY), Math.max(x, startX), Math.max(y, startY)];
    if (region[2] - region[0] < 0.03 || region[3] - region[1] < 0.03) {
      setMessage("กรอบเล็กเกินไป เลือกมุมใหม่ให้เห็นปลายโลหะครบทั้งหัว");
      return;
    }
    changeCrop(region);
    setFirst(undefined);
    setMessage("");
  }

  return (
    <div className="stack-small">
      <div className={children ? "controls image-actions" : "controls"}>
        {children}
        <button className="button compact crop-toggle" type="button" disabled={busy} aria-expanded={open}
          title={open ? "ปิดเครื่องมือ" : "ครอปภาพ"} onClick={() => {
          setOpen(!open);
          setFirst(undefined);
          setMessage("");
        }}><CropIcon /><span>{open ? "ปิดเครื่องมือ" : crop ? "ปรับกรอบหัวเสียบ" : "ครอปภาพ"}</span></button>
      </div>
      {crop && <div className="controls"><button className="button compact" type="button" disabled={busy} onClick={() => {
          changeCrop();
          setFirst(undefined);
          setMessage("");
        }}>ใช้ทั้งภาพ</button></div>}
      {open && <>
        <p role="status">{message || (first ? "เลือกมุมตรงข้ามให้กรอบครอบปลายโลหะของหัวเดียว" : "แตะสองมุมตรงข้ามรอบหัวเดียว หรือใช้ปุ่มลูกศรและ Enter")}</p>
        <button className="crop-target" type="button" disabled={busy} aria-label="กำหนดมุมของกรอบหัวเสียบ"
          onClick={(event) => {
            if (event.detail === 0) {
              chooseCorner(cursor);
              return;
            }
            const rect = event.currentTarget.getBoundingClientRect();
            chooseCorner([(event.clientX - rect.left) / rect.width, (event.clientY - rect.top) / rect.height]);
          }}
          onKeyDown={(event) => {
            const moves: Record<string, [number, number]> = { ArrowLeft: [-0.05, 0], ArrowRight: [0.05, 0], ArrowUp: [0, -0.05], ArrowDown: [0, 0.05] };
            const move = moves[event.key];
            if (!move) return;
            event.preventDefault();
            setCursor(([x, y]) => [Math.max(0, Math.min(1, x + move[0])), Math.max(0, Math.min(1, y + move[1]))]);
          }}>
          <img src={source} alt="" draggable={false} />
          {crop && <span className="crop-frame" aria-hidden="true" style={{ left: `${crop[0] * 100}%`, top: `${crop[1] * 100}%`, width: `${(crop[2] - crop[0]) * 100}%`, height: `${(crop[3] - crop[1]) * 100}%` }} />}
          {first && <span className="crop-point" aria-hidden="true" style={{ left: `${first[0] * 100}%`, top: `${first[1] * 100}%` }} />}
          <span className="crop-point crop-cursor" aria-hidden="true" style={{ left: `${cursor[0] * 100}%`, top: `${cursor[1] * 100}%` }} />
        </button>
      </>}
      {crop && <label className="controls crop-rotation">
        <span>หมุนเฉพาะกรอบก่อนวิเคราะห์</span>
        <select disabled={busy} value={rotation} onChange={(event) => {
          const next = rotations.find((angle) => angle === event.target.value);
          if (next) changeRotation(next);
        }}>{rotations.map((angle) => <option key={angle} value={angle}>{angle}°</option>)}</select>
      </label>}
    </div>
  );
}

function PictureControls({ upload = false, initialSample }: { upload?: boolean; initialSample?: Sample }) {
  const { imageUrl, filename, sample, busy, chooseFile, updateSelection } = useAnalysis();
  const input = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const source = imageUrl ?? (initialSample && samplePath(initialSample));
  const actions = <>
    <button type="button" className="button" disabled={busy} onClick={() => input.current?.click()}><FileUp /> อัปโหลดรูป</button>
    <select aria-label="เลือกภาพตัวอย่าง" disabled={busy} value={(sample ?? initialSample)?.id ?? ""}
      onChange={event => {
        const next = samples.find(item => item.id === event.target.value);
        if (next) updateSelection({ sample: next });
      }}>
      <option value="" disabled>เลือกภาพตัวอย่าง</option>
      {samples.map(item => <option key={item.id} value={item.id}>ตัวอย่าง · {item.name}</option>)}
    </select>
  </>;

  return (
    <div className="column">
      <div className="row">
        {upload ? <h2>1. รูปภาพหัวเสียบสายชาร์จ</h2> : <strong className="label">ภาพที่วิเคราะห์</strong>}
        <span className="filename mono">{filename ?? initialSample?.filename ?? "ยังไม่ได้เลือกไฟล์"}</span>
      </div>
      <input ref={input} type="file" hidden accept={allowedTypes.join(",")} disabled={busy}
        onChange={(event) => {
          chooseFile(event.currentTarget.files?.[0]);
          event.currentTarget.value = "";
        }} />
      <div className={`dropzone${upload ? " dropzone-large" : ""}${dragging ? " dragging" : ""}`}
        onDragOver={(event) => { event.preventDefault(); if (!busy) setDragging(true); }}
        onDragLeave={(event) => {
          if (!(event.relatedTarget instanceof Node) || !event.currentTarget.contains(event.relatedTarget)) {
            setDragging(false);
          }
        }}
        onDrop={(event) => {
          event.preventDefault();
          setDragging(false);
          if (busy) return;
          const { files } = event.dataTransfer;
          if (files.length === 1) chooseFile(files[0]);
          else if (files.length > 1) updateSelection(undefined, "กรุณาอัปโหลดทีละหนึ่งภาพ");
        }}>
        {source ? (
          <>
            <img className="preview" src={source} alt={sample || initialSample
              ? `ตัวอย่างหัวเสียบ ${(sample ?? initialSample)?.name}` : "ภาพหัวเสียบที่เลือก"} />
            <button type="button" className="button remove-photo" aria-label="ลบรูปภาพ"
              disabled={busy} onClick={() => updateSelection()}><X /></button>
          </>
        ) : (
          <div className="dropzone-empty">
            <span className="image-symbol"><ImagePlus /></span>
            <div>
              <strong>{upload ? "ยังไม่มีภาพ — ลากไฟล์มาวางหรือกดเลือกไฟล์" : "ยังไม่มีภาพ — เลือกไฟล์หรือภาพตัวอย่าง"}</strong>
              {upload && <p>รองรับ JPG, PNG, WebP สูงสุด 8 MB</p>}
            </div>
            {upload && <button type="button" className="button" disabled={busy}
              onClick={() => input.current?.click()}><FileUp /> เลือกไฟล์รูปภาพ</button>}
          </div>
        )}
      </div>
      {source && <CropPicker key={source} source={source}>{!upload && actions}</CropPicker>}
      {upload ? (
        <>
          <div className="photo-tip"><Camera /> <p>คำแนะนำ: ถ่ายหัวเสียบหนึ่งหัวแบบเฉียงเล็กน้อย ให้เห็นด้านหน้าและด้านบน</p></div>
          <div className="stack-small">
            <span className="caption">หรือเลือกภาพตัวอย่างจาก {samples.length} ชนิด</span>
            <SampleChoices selected={sample?.id} disabled={busy} thumbnails onSelect={(item) => updateSelection({ sample: item })} />
          </div>
          {source && <button type="button" className="button compact fit" disabled={busy}
            onClick={() => input.current?.click()}><FileUp /> เปลี่ยนไฟล์รูปภาพ</button>}
        </>
      ) : (
        !source && <div className="controls image-actions">{actions}</div>
      )}
      <PhotoCredit sample={sample} />
    </div>
  );
}

function ModelChoices({ expanded = false }: { expanded?: boolean }) {
  const { model, chooseModel, busy } = useAnalysis();
  const name = useId();
  if (!expanded) return (
    <label className="model-select">
      โมเดลวิเคราะห์
      <select value={model.id} disabled={busy} onChange={event => chooseModel(event.target.value as ModelId)}>
        {models.map(item => <option value={item.id} key={item.id}>{item.name}</option>)}
      </select>
    </label>
  );
  return (
    <fieldset className={`model-choices${expanded ? " expanded" : ""}`} disabled={busy}>
      <legend className={expanded ? "sr-only" : "caption"}>โมเดลที่ใช้วิเคราะห์ภาพ</legend>
      <div className="model-grid">
        {models.map((item) => (
          <label key={item.id} className="model-option">
            <input className="sr-only" type="radio" name={name} value={item.id} checked={model.id === item.id}
              onChange={() => chooseModel(item.id)} />
            <span>
              <span className="model-name mono">{item.name} · {connectors.length} ชนิด</span>
              {expanded && <span className="model-description">{item.description}</span>}
            </span>
            <span className="radio-mark" aria-hidden="true" />
          </label>
        ))}
      </div>
    </fieldset>
  );
}

function AnalyzeButton({ disabled = false }: { disabled?: boolean }) {
  const { busy } = useAnalysis();
  return (
    <button type="submit" className="button primary" disabled={disabled || busy}>
      {busy ? <Hourglass /> : <ScanLine />} {busy ? "กำลังวิเคราะห์…" : "วิเคราะห์ภาพ"}
    </button>
  );
}

function StatusBanner() {
  const { selection, model, modelReady, busy, error } = useAnalysis();
  const Icon = error ? CircleAlert : busy ? Hourglass : selection ? CircleCheck : ImagePlus;
  const title = error ? "วิเคราะห์ไม่สำเร็จ" : busy ? "กำลังวิเคราะห์ภาพ" : selection ? "พร้อมวิเคราะห์" : "ยังไม่มีภาพ";
  const note = modelReady === false ? `${model.name} ยังไม่พร้อมใช้งาน` : "";
  return (
    <div className="status-box">
      <span className="caption">สถานะการทำงานของหน้าอัปโหลด</span>
      <div className={`status-banner${error ? " failed" : busy || selection ? " ready" : ""}`}
        role={error ? "alert" : "status"}>
        <Icon />
        <div><strong>สถานะ: {title}</strong>
          <p>{error || (selection ? note || `ใช้โมเดล ${model.name} วิเคราะห์ภาพ`
            : "กรุณาอัปโหลดหรือเลือกภาพตัวอย่างก่อนกดวิเคราะห์")}</p>
        </div>
      </div>
    </div>
  );
}

export function UploadScreen() {
  const { selection, analyze } = useAnalysis();
  const router = useRouter();
  return (
    <>
      <Header screen="upload" />
      <main className="frame main">
        <section className="column">
          <Heading title="อัปโหลดภาพและเลือกโมเดล">
            เลือกภาพที่เห็นปลายหัวชาร์จชัดเจน แล้วเลือกโมเดลที่ต้องการทดลอง
          </Heading>
        </section>
        <form className="stage glass upload-stage" onSubmit={async (event) => {
          event.preventDefault();
          if (await analyze()) router.push("/");
        }}>
          <PictureControls upload />
          <div className="panel subtle upload-panel">
            <div className="column">
              <div className="heading"><h2>2. เลือกโมเดล</h2><p>เลือกโมเดลสำเร็จรูปที่ใช้วิเคราะห์ภาพ</p></div>
              <ModelChoices expanded />
              <StatusBanner />
            </div>
            <AnalyzeButton disabled={!selection} />
          </div>
        </form>
      </main>
    </>
  );
}

function Summary({ result, model }: { result: Result; model: ModelId }) {
  const [all, setAll] = useState(false);
  return (
    <div className="column summary">
      <div className="summary-title">
        <div className="row">
          <span className="caption">ชนิดหัวสายที่ระบบสรุป</span>
          <span className="badge mint mono">{modelName(model)}</span>
        </div>
        <h2 className={`display${result.connector ? " conclusion" : ""}`}>{result.connector ?? noMatch}</h2>
        {result.auto_crop && <p>ระบบตัดขอบพื้นหลังอัตโนมัติ</p>}
        {!result.connector && <p>{result.rejection === "unknown" ? "ภาพนี้อาจเป็นวัตถุอื่น ลองเลือกกรอบเฉพาะหัวชาร์จ" : retryPhoto}</p>}
      </div>
      <div className="stack-small">
        <div className="row"><h3>คะแนนความคล้าย</h3>
          <button className="toggle-scores" type="button" aria-expanded={all} onClick={() => setAll(!all)}>
            {all ? "แสดง 3 อันดับแรก" : `ดูทั้งหมด ${result.similarities.length} ชนิด`}
          </button>
        </div>
        <ul className="score-list">
          {result.similarities.slice(0, all ? undefined : 3).map(({ connector, score }) => (
            <li key={connector} className={`score-card${connector === result.connector ? " detected" : ""}`}>
              <div className="row score-row"><strong>{connector}</strong><span className="mono">{score.toFixed(3)}</span></div>
            </li>
          ))}
        </ul>
      </div>
      <div className="row summary-footer">
        <Link href="/details" className="button accent">ดูรายละเอียดการตัดสินใจ <ArrowRight /></Link>
      </div>
    </div>
  );
}
export function ResultsScreen() {
  const { selection, model, modelReady, result, busy, error, analyze } = useAnalysis();
  const panel = useRef<HTMLElement>(null);
  useEffect(() => {
    if (result && matchMedia("(max-width: 880px)").matches) {
      panel.current?.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });
    }
  }, [result]);
  const initialSample = selection === undefined && !error ? firstSample : undefined;
  const data = result?.data;
  return (
    <>
      <Header screen="results" />
      <main className="frame main">
        <Heading title="ตรวจชนิดหัวชาร์จ">
          อัปโหลดภาพหรือเลือกตัวอย่างเพื่อเทียบกับหัวชาร์จ {connectors.length} ชนิด
        </Heading>
        <div className="stage glass results-stage">
          <form className="column" onSubmit={(event) => { event.preventDefault(); void analyze(initialSample); }}>
            <PictureControls initialSample={initialSample} />
            <div className="panel subtle column compact-panel">
              <ModelChoices />
              {modelReady === false && <p className="caption">{model.name} ยังไม่พร้อมใช้งาน</p>}
              {error && <p className="form-error" role="alert"><CircleAlert /> {error}</p>}
              <AnalyzeButton disabled={!selection && !initialSample} />
            </div>
          </form>
          <section ref={panel} className="panel subtle result-panel" aria-label="ผลการวิเคราะห์" aria-busy={busy}>
            <div className="row meter">
              <strong>ผลการวิเคราะห์</strong>
              <span className="mono">{busy ? "SCANNING" : error ? "ERROR" : result ? "DONE" : "STANDBY"}</span>
            </div>
            {result ? <Summary result={result.data} model={result.model} /> : (
              <div className="empty-result" role="status">
                <CableDisplay busy={busy} />
                <strong>{busy ? "กำลังวิเคราะห์ภาพ" : error ? "ตรวจสอบภาพอีกครั้ง" : "พร้อมวิเคราะห์"}</strong>
                {!busy && <p>{error ? "ลองเปลี่ยนภาพหรือเลือกโมเดลอื่น" : "กดวิเคราะห์ภาพเพื่อดูชนิดหัวชาร์จและคะแนนความคล้าย"}</p>}
              </div>
            )}
          </section>
        </div>
        <details className="catalog">
          <summary>หัวชาร์จที่รองรับ {connectors.length} ชนิด</summary>
          <div className="classes-grid">
            {connectors.map((item) => (
              <article className={`glass class-card${item.connector === data?.connector ? " detected" : ""}`} key={item.connector}>
                <div className="row"><h3>{item.name}</h3>
                  {item.connector === data?.connector && <span className="badge mint">ชนิดที่สรุปได้</span>}
                </div>
                <p>{item.features}</p>
              </article>
            ))}
          </div>
        </details>
      </main>
    </>
  );
}

export function DetailsScreen() {
  const { result, imageUrl, filename, sample } = useAnalysis();
  const cropNote = result?.crop && (result.rotation === "0" ? "วิเคราะห์เฉพาะกรอบที่เลือก"
    : `วิเคราะห์เฉพาะกรอบที่เลือกและหมุน ${result.rotation}°`);
  return (
    <>
      <Header screen="details" />
      <main className="frame main">
        {result ? (
          <DecisionDetails result={result.data} modelName={modelName(result.model)}
            imageUrl={imageUrl} filename={filename} cropNote={cropNote} credit={<PhotoCredit sample={sample} />} />
        ) : (
          <section className="decision-panel empty-result">
            <CircleHelp />
            <h1>ยังไม่มีผลการวิเคราะห์</h1>
            <Link href="/" className="button accent">ไปวิเคราะห์ภาพ <ArrowRight /></Link>
          </section>
        )}
      </main>
    </>
  );
}
