export const models = [
  { id: "mobileclip2-s0", name: "MobileCLIP2-S0", description: "ใช้คำอธิบายร่วมกับภาพฝึกของหัวชาร์จทั้ง 11 ชนิด" },
  { id: "mobileclip2-s2", name: "MobileCLIP2-S2", description: "รุ่น FastViT ขนาดใหญ่ขึ้นสำหรับเทียบภาพกับคำอธิบาย" },
  { id: "openclip-convnext-large-320", name: "OpenCLIP ConvNeXt-Large 320", description: "ใช้ CNN แบบ ConvNeXt ภาพขนาด 320×320 และคำอธิบายหัวเสียบ" },
  { id: "mobileclip2-s2-finetuned", name: "MobileCLIP2-S2 Fine-tuned", description: "ฝึกชั้นท้ายสำหรับหัวชาร์จ 11 ชนิด และใช้ S2 เดิมตรวจวัตถุอื่น" },
] as const;

export type ModelId = typeof models[number]["id"];
export type Result = {
  rejection?: "unknown";
  auto_crop?: number[] | null;
  connector: string | null;
  similarities: { connector: string; score: number }[];
  prompt_matches?: { labels: string[]; score: number }[];
  decision: { minimum_score: number; minimum_margin: number; margin: number; text_score?: number; other_score?: number; image_weight?: number };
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
  {
    id: "barrel", name: "DC Barrel", connector: "DC Barrel", filename: "dc-barrel.jpg", asset: "dc-barrel.jpg",
    features: "ปลอกโลหะทรงกระบอก • มีรูกลาง • ปลายกลม",
    credit: "oomlout · CC BY-SA 2.0 · ย่อภาพ", source: "https://commons.wikimedia.org/wiki/File:2.1_mm_DC_Plug.jpg",
  },
  {
    id: "minib", name: "Mini-USB", connector: "Mini-USB (Mini-B)", filename: "mini-b.jpg", asset: "mini-b.jpg",
    features: "ปลอกโลหะหนา • ขอบหยักสองข้าง • ทรงคางหมู",
    credit: "masamic · CC BY-SA 3.0 · JPEG", source: "https://commons.wikimedia.org/wiki/File:Mini-B.jpg",
  },
  {
    id: "watch", name: "Apple Watch", connector: "Apple Watch", filename: "apple-watch.jpg", asset: "apple-watch.jpg",
    features: "แท่นชาร์จกลม • ผิวหน้าโค้งเว้า • ไม่มีขั้วโลหะโผล่",
    credit: "Fastily · CC BY-SA 4.0 · ย่อภาพ", source: "https://commons.wikimedia.org/wiki/File:Apple_Watch_Charger_1_2024-02-11.jpeg",
  },
] as const;

export const connectors = [
  ...samples,
  { name: "MagSafe 3", connector: "MagSafe 3", features: "หัวแม่เหล็กแบนกว้าง • ตัวหัวโลหะ • หน้าสัมผัสเรียงแถว" },
  { name: "Xiaomi Smart Band", connector: "Xiaomi Smart Band", features: "หัวแม่เหล็กขนาดเล็ก • ทรงรี • ขั้วสัมผัส 2 จุด" },
  { name: "Garmin", connector: "Garmin", features: "หัวเสียบสำหรับนาฬิกา • ช่องรีลึก • ขั้วสัมผัส 4 จุด" },
  { name: "Philips HQ8505", connector: "Philips HQ8505", features: "หัวชาร์จเครื่องโกนหนวด • ช่องเสียบคู่ • ขอบโค้งสองด้าน" },
] as const;

export type Sample = typeof samples[number];
export type SampleId = Sample["id"];

export const samplePath = (sample: Sample) => `/connector-samples/${sample.asset}`;
export const noMatch = "ยังระบุชนิดหัวสายไม่ได้";
export const retryPhoto = "กรุณาลองถ่ายให้เห็นปลายหัวชัดขึ้น";
