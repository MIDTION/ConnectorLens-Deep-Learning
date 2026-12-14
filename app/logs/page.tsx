import { ArrowLeft, ArrowRight, CircleAlert, History } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";
import { models } from "../connector-data";

export const metadata: Metadata = { title: "ประวัติการวิเคราะห์ | ConnectorLens" };

const outcomeLabels = {
  identified: "ระบุได้",
  undecided: "ยังระบุไม่ได้",
  error: "เกิดข้อผิดพลาด",
};

type LogEntry = {
  id: string;
  created_at_utc: string;
  model_id: string;
  outcome: keyof typeof outcomeLabels;
  connector: string | null;
  top_score: number | null;
  score_margin: number | null;
  elapsed_ms: number;
  http_status: number;
};

type LogPage = { entries: LogEntry[]; next_before: string | null };

const thaiTime = new Intl.DateTimeFormat("th-TH", {
  dateStyle: "medium",
  timeStyle: "medium",
  timeZone: "Asia/Bangkok",
});
const number = new Intl.NumberFormat("th-TH");

function logsUrl(before: string | null) {
  return before ? `/logs?before=${encodeURIComponent(before)}` : "/logs";
}

async function loadLogs(before: string | null): Promise<LogPage | null> {
  try {
    const url = new URL("/logs", process.env.CONNECTORLENS_API_URL ?? "http://127.0.0.1:8000");
    if (before) url.searchParams.set("before", before);
    const response = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(8_000) });
    return response.ok ? await response.json() : null;
  } catch {
    return null;
  }
}

function LogTable({ entries }: { entries: LogEntry[] }) {
  return (
    <div className="logs-scroll" role="region" aria-label="ตารางประวัติการวิเคราะห์" tabIndex={0}>
      <table className="logs-table">
        <thead>
          <tr>
            <th scope="col">วันเวลาไทย</th>
            <th scope="col">โมเดล</th>
            <th scope="col">ผลการวิเคราะห์</th>
            <th scope="col">หัวต่อ</th>
            <th scope="col" className="logs-number">คะแนนสูงสุด</th>
            <th scope="col" className="logs-number">ส่วนต่างคะแนน</th>
            <th scope="col" className="logs-number">เวลา (ms)</th>
            <th scope="col" className="logs-number">HTTP</th>
          </tr>
        </thead>
        <tbody>
          {entries.map((entry) => (
            <tr key={entry.id}>
              <td><time className="logs-time" dateTime={entry.created_at_utc}>{thaiTime.format(new Date(entry.created_at_utc))}</time></td>
              <td>{models.find((model) => model.id === entry.model_id)?.name ?? entry.model_id}</td>
              <td><span className={`logs-outcome logs-${entry.outcome}`}>{outcomeLabels[entry.outcome]}</span></td>
              <td>{entry.connector ?? "—"}</td>
              <td className="logs-number mono">{entry.top_score?.toFixed(3) ?? "—"}</td>
              <td className="logs-number mono">{entry.score_margin?.toFixed(3) ?? "—"}</td>
              <td className="logs-number mono">{number.format(entry.elapsed_ms)}</td>
              <td className="logs-number mono">{entry.http_status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function LogsPage({ searchParams }: {
  searchParams: Promise<{ before?: string | string[] }>;
}) {
  const { before } = await searchParams;
  const cursor = typeof before === "string" && /^[1-9][0-9]{0,19}$/.test(before)
    && BigInt(before) <= BigInt("18446744073709551615") ? before : null;
  const logs = await loadLogs(cursor);

  return (
    <>
      <header className="site-header glass">
        <div className="frame logs-frame header-content">
          <Link href="/" className="button"><ArrowLeft /> กลับหน้าหลัก</Link>
          <span className="brand"><span className="brand-mark"><History /></span><strong>ConnectorLens</strong></span>
        </div>
      </header>
      <main className="frame logs-frame main">
        <div className="heading">
          <h1>ประวัติการวิเคราะห์</h1>
          <p>ดูผลจากแต่ละโมเดลและเวลาที่ใช้ประมวลผล เรียงรายการล่าสุดก่อน</p>
        </div>
        <section className="logs-panel glass" aria-label="รายการบันทึกการวิเคราะห์">
          {logs === null ? (
            <div className="logs-state">
              <CircleAlert aria-hidden="true" />
              <h2>โหลดประวัติไม่ได้</h2>
              <p>ลองโหลดหน้าใหม่เพื่อเชื่อมต่อระบบบันทึกอีกครั้ง</p>
              <a href={logsUrl(cursor)} className="button">โหลดใหม่</a>
            </div>
          ) : logs.entries.length > 0 ? (
            <LogTable entries={logs.entries} />
          ) : (
            <div className="logs-state">
              <History aria-hidden="true" />
              <h2>{cursor ? "ไม่มีรายการที่เก่ากว่านี้" : "ยังไม่มีประวัติการวิเคราะห์"}</h2>
              {!cursor && <Link href="/upload" className="button">ไปหน้าอัปโหลด</Link>}
            </div>
          )}
          {logs && (cursor || logs.next_before) && (
            <nav className="logs-pagination" aria-label="หน้าประวัติการวิเคราะห์">
              {cursor && <Link href="/logs" className="button" prefetch={false}><ArrowLeft /> กลับไปล่าสุด</Link>}
              {logs.next_before && (
                <Link href={logsUrl(logs.next_before)} className="button logs-older" prefetch={false}>
                  รายการเก่ากว่า <ArrowRight />
                </Link>
              )}
            </nav>
          )}
        </section>
      </main>
    </>
  );
}
