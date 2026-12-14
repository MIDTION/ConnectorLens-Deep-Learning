import type { Metadata } from "next";
import type { ReactNode } from "react";
import { AnalysisProvider } from "./analysis-state";
import "./globals.css";

export const metadata: Metadata = {
  title: "จำแนกประเภทขั้วต่อสายชาร์จ — ConnectorLens",
  description: "จำแนกประเภทหัวเสียบจากภาพถ่ายด้วย Deep Learning",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return <html lang="th"><body><AnalysisProvider>{children}</AnalysisProvider></body></html>;
}
