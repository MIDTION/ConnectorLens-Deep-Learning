import type { Metadata } from "next";
import { DetailsScreen } from "../connector-screens";

export const metadata: Metadata = { title: "รายละเอียดการตัดสินใจ — ConnectorLens" };

export default function DetailsPage() {
  return <DetailsScreen />;
}
