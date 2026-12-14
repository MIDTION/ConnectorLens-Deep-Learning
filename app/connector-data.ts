export const models = [
  { id: "mobileclip2-s0", name: "MobileCLIP2-S0", description: "เปรียบเทียบภาพกับคำอธิบายหัวเสียบแต่ละชนิด" },
  { id: "mobileclip2-s2", name: "MobileCLIP2-S2", description: "รุ่น FastViT ขนาดใหญ่ขึ้นสำหรับเทียบภาพกับคำอธิบาย" },
  { id: "openclip-convnext-large-320", name: "OpenCLIP ConvNeXt-Large 320", description: "ใช้ CNN แบบ ConvNeXt ภาพขนาด 320×320 และคำอธิบายหัวเสียบ" },
  { id: "mobilenet-v3-small-imagenet", name: "MobileNetV3Small", description: "CNN ขนาดเล็กพร้อมน้ำหนัก ImageNet" },
  { id: "efficientnet-b0-imagenet", name: "EfficientNet-B0", description: "CNN พร้อมน้ำหนัก ImageNet สำหรับเปรียบเทียบผล" },
] as const;

export type ModelId = typeof models[number]["id"];
export type Result = {
  connector: string | null;
  similarities: { connector: string; score: number }[];
  prompt_matches?: { labels: string[]; score: number }[];
  decision: { minimum_score: number; minimum_margin: number; margin: number };
};

export const samples = [
  {
    id: "usbc", name: "USB-C", connector: "USB-C", filename: "sample_usbc.png", asset: "usb-c.png",
    features: "ทรงรีแบน • สมมาตรบน–ล่าง • ปลายหัวเป็นช่อง",
  },
  {
    id: "lightning", name: "Lightning", connector: "Lightning", filename: "sample_lightning.webp", asset: "lightning-wikideas1.webp",
    features: "มีแถบหน้าสัมผัสบนผิว • ปลายหัวแบนตัน • ขนาดกะทัดรัด",
    credit: "Wikideas1 · CC0 1.0", source: "https://commons.wikimedia.org/wiki/File:Apple_Lightning_Connector.webp",
  },
  {
    id: "microusb", name: "Micro-USB", connector: "Micro-USB (Micro-B)", filename: "sample_microusb.jpg", asset: "micro-usb-masamic.jpg",
    features: "ทรงสี่เหลี่ยมคางหมู • มีเขี้ยวล็อก • ปลายหัวเป็นช่อง",
    credit: "masamic · CC BY-SA 3.0", source: "https://commons.wikimedia.org/wiki/File:MicroB_USB_Plug.jpg",
  },
  {
    id: "usba", name: "USB-A", connector: "USB-A", filename: "sample_usba.jpg", asset: "usb-a-emil.jpg",
    features: "ทรงสี่เหลี่ยมผืนผ้าใหญ่ • แกนพลาสติกภายใน • ช่องเจาะบนปลอก",
    credit: "Emil (Emilio_13) · CC BY-SA 2.0", source: "https://commons.wikimedia.org/wiki/File:USB-A.jpg",
  },
] as const;

export type Sample = typeof samples[number];
export type SampleId = Sample["id"];

export const samplePath = (sample: Sample) => `/connector-samples/${sample.asset}`;
export const noMatch = "ยังระบุชนิดหัวสายไม่ได้";
export const retryPhoto = "กรุณาลองถ่ายให้เห็นปลายหัวชัดขึ้น";
