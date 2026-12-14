import type { Metadata } from "next";
import { UploadScreen } from "../connector-screens";

export const metadata: Metadata = { title: "อัปโหลดรูปภาพและเลือกโมเดล — ConnectorLens" };

export default function UploadPage() {
  return <UploadScreen />;
}
