# ConnectorLens

ConnectorLens เป็นเว็บสำหรับจำแนกหัวเสียบจากภาพถ่ายในรายวิชา Deep Learning รองรับ **USB-C, Lightning, Micro-USB (Micro-B) และ USB-A** ควรถ่ายหัวเสียบทีละหนึ่งหัว ให้ปลายหัวอยู่ใกล้กลางภาพและเห็นรายละเอียดชัด

## วิธีวิเคราะห์ภาพ

1. อัปโหลดภาพ JPG, PNG หรือ WebP ขนาดไม่เกิน 8 MB หรือเลือกภาพตัวอย่าง
2. ถ้าในภาพมีหลายหัวหรือเห็นสายยาว ให้กด **เลือกหัวเสียบหนึ่งหัว** แล้วแตะสองมุมตรงข้ามรอบปลายโลหะ เลือกมุมหมุนทวนเข็มนาฬิกาได้ก่อนวิเคราะห์
3. ใช้ **MobileCLIP2-S0** ซึ่งเป็นค่าเริ่มต้นเมื่อติดตั้งพร้อม หรือเลือกโมเดลเปรียบเทียบ แล้วกด **วิเคราะห์**
4. ดูชนิดหัวเสียบและคะแนนความคล้ายทั้ง 4 ชนิด หน้า **ดูรายละเอียดการตัดสินใจ** แสดงเกณฑ์และส่วนต่างระหว่างสองอันดับแรก

- **MobileCLIP2-S0** ใช้เวกเตอร์ภาพจาก encoder แบบ FastViT และเวกเตอร์คำอธิบายหัวเสียบภาษาอังกฤษ 3 แบบต่อชนิด คำนวณ cosine similarity ของภาพกับเวกเตอร์คำอธิบายเฉลี่ยของแต่ละชนิด ภาพถูกย่อเป็น 256×256 โดยรักษาสัดส่วนและเติมขอบ ระบบสรุปเมื่อคะแนนแรกถึง **0.20** และนำอันดับสองอย่างน้อย **0.008** [โมเดลของ Apple](https://huggingface.co/apple/MobileCLIP2-S0) · [ไฟล์ ONNX ที่ใช้](https://huggingface.co/felixhrdyn/mobileclip2-s0-onnx/tree/99ca0cd)
- **MobileCLIP2-S2** และ **OpenCLIP ConvNeXt-Large 320** ใช้คำอธิบายและเกณฑ์ตัดสินชุดเดียวกับ S0 โดยใช้ขนาดภาพ 256×256 และ 320×320 ตามลำดับ ตัวเข้ารหัสภาพของทั้งคู่ใช้ FastViT และ ConvNeXt [MobileCLIP2-S2 สำหรับ OpenCLIP](https://huggingface.co/timm/MobileCLIP2-S2-OpenCLIP) · [OpenCLIP ConvNeXt-Large 320](https://huggingface.co/laion/CLIP-convnext_large_d_320.laion2B-s29B-b131K-ft-soup)
- **MobileNetV3Small** และ **EfficientNet-B0** ใช้น้ำหนัก ImageNet และดึงเวกเตอร์ด้วย global average pooling ภาพใหม่และภาพอ้างอิงผ่านการเตรียมภาพแบบเดียวกันที่ 224×224 คะแนนต่อชนิดคือ cosine similarity สูงสุดกับภาพอ้างอิงของชนิดนั้น เกณฑ์คะแนนแรกคือ **0.55** และส่วนต่างคือ **0.04** [Keras MobileNetV3](https://keras.io/api/applications/mobilenet/mobilenet_models/) · [Keras EfficientNet](https://keras.io/api/applications/efficientnet/)

ทุกโมเดลใช้น้ำหนักสำเร็จรูปโดยไม่เทรนเพิ่ม คะแนนอยู่ระหว่าง −1 ถึง 1 หากไม่ผ่านเกณฑ์ของโมเดล ระบบจะแสดง **“ยังระบุชนิดหัวสายไม่ได้”**

## ภาพอ้างอิงและผลทดสอบ

- ใช้ 50 ภาพจากแถว `split=train` ใน [dataset/labels.csv](dataset/labels.csv) เป็นภาพอ้างอิง คำว่า `train` เป็นชื่อชุดข้อมูลเดิม ส่วนขั้นตอนนี้คำนวณเวกเตอร์โดยไม่เทรนโมเดล
- หากต้องการใช้ภาพอ้างอิงอื่น ตั้ง `CONNECTORLENS_REFERENCE_MANIFEST` ให้ชี้ไปยัง CSV ที่มีคอลัมน์ `image,split,connector` และใส่ภาพอย่างน้อยหนึ่งภาพต่อชนิดในแถว `train` รีสตาร์ต FastAPI หลังเปลี่ยนรายการหรือไฟล์ภาพเพื่อให้ระบบสร้างเวกเตอร์ใหม่
- [ผลทดสอบและคำสั่งรันซ้ำ](dataset/phone-benchmark/README.md) ใช้ภาพจากชุด benchmark ที่เก็บแยกจากรายการภาพอ้างอิง
- [ต้นแบบ Stitch](https://stitch.google.com/projects/14697424174161848801) แสดงแนวทางหน้าจอเดิมที่ใช้คะแนนรายลักษณะ

## วิธีติดตั้งหรือรัน

ใช้ Node.js 20.9 ขึ้นไป และ Python 3.10–3.14 บนแพลตฟอร์มที่มีแพ็กเกจ TensorFlow 2.22 ให้ติดตั้ง ตัวอย่างคำสั่งด้านล่างรันจาก root ด้วย PowerShell

เปิดเทอร์มินัลแรกสำหรับ FastAPI

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe -m backend.mobileclip
$env:KERAS_HOME = Join-Path (Get-Location) ".venv/keras-cache"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --reload-dir backend
```

คำสั่ง `backend.mobileclip` ดาวน์โหลดไฟล์ ONNX และ tokenizer ประมาณ 112 MB ไปที่ `backend/weights/mobileclip2-s0/` แล้วตรวจ SHA-256 ส่วน Keras ดาวน์โหลดน้ำหนัก ImageNet ครั้งแรกเมื่อเรียกใช้โมเดลเปรียบเทียบ การวิเคราะห์ทำใน FastAPI บนเครื่องและไม่ส่งภาพไปที่บริการภายนอก

เปิดอีกเทอร์มินัลสำหรับ Next.js

```powershell
npm ci
npm run dev
```

เปิด [หน้าเว็บ](http://localhost:3000) หรือ [เอกสาร API](http://127.0.0.1:8000/docs) ถ้ารัน FastAPI ที่ URL อื่น ให้คัดลอก `.env.example` เป็น `.env.local` แล้วแก้ `CONNECTORLENS_API_URL` ก่อนเปิด Next.js

### ติดตั้ง S2 และ ConvNeXt-Large 320 สำหรับเปรียบเทียบ

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-openclip.txt
.\.venv\Scripts\python.exe -m backend.openclip_models
```

คำสั่งนี้ดาวน์โหลดไฟล์โมเดลรวมประมาณ 1.81 GB ลงใน `backend/weights/` และใช้ CPU วิเคราะห์ในเครื่อง หากต้องการติดตั้งเพียงหนึ่งโมเดล ให้ใส่ `mobileclip2-s2` หรือ `openclip-convnext-large-320` ต่อท้ายคำสั่ง หลังติดตั้ง ให้เปิดเว็บใหม่เพื่ออัปเดตสถานะโมเดล

### เก็บประวัติการวิเคราะห์ด้วย MySQL

FastAPI เก็บประวัติเมื่อกำหนด `CONNECTORLENS_MYSQL_DATABASE` ติดตั้งไดรเวอร์เสริมด้วยคำสั่งนี้

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-mysql.txt
```

สร้างฐานข้อมูล `connectorlens` แล้วรัน [backend/schema.sql](backend/schema.sql) ในฐานข้อมูลนั้นด้วยบัญชีผู้ดูแล ให้บัญชีที่ FastAPI ใช้มีสิทธิ์ `INSERT` บน `connectorlens.analysis_logs` ตั้งตัวแปรต่อไปนี้ในเทอร์มินัลฝั่ง FastAPI แล้วเปิด API ใหม่

| ตัวแปร | ค่า |
| --- | --- |
| `CONNECTORLENS_MYSQL_HOST` | ค่าเริ่มต้น `127.0.0.1` |
| `CONNECTORLENS_MYSQL_PORT` | ค่าเริ่มต้น `3306` |
| `CONNECTORLENS_MYSQL_DATABASE` | ชื่อฐานข้อมูล เช่น `connectorlens` |
| `CONNECTORLENS_MYSQL_USER` | บัญชีสำหรับเขียน log |
| `CONNECTORLENS_MYSQL_PASSWORD` | รหัสผ่านบัญชีดังกล่าว |
| `CONNECTORLENS_MYSQL_READ_USER` | บัญชีที่มีสิทธิ์ `SELECT` บน `connectorlens.analysis_logs` สำหรับหน้าเว็บ |
| `CONNECTORLENS_MYSQL_READ_PASSWORD` | รหัสผ่านบัญชีอ่านประวัติ |

เปิดเมนู **ประวัติการวิเคราะห์** หรือไปที่ `/logs` เพื่อดูรายการจาก MySQL เรียงจากล่าสุดครั้งละ 20 รายการ หน้าเว็บแสดงเวลาไทย ส่วนเวลาที่เก็บในฐานข้อมูลเป็น UTC

แต่ละแถวเก็บวันเวลา UTC โมเดล ผลการวิเคราะห์ ชนิดหัวเสียบ คะแนนและส่วนต่างเมื่อมี เวลาประมวลผล และ HTTP status การเขียน log เริ่มหลังคำขอเข้าสู่ขั้นตอนวิเคราะห์และเก็บเฉพาะข้อมูลผลลัพธ์ หากเชื่อมต่อ MySQL ไม่สำเร็จ API ยังตอบผลให้ผู้ใช้ได้และออกคำเตือนในเทอร์มินัล

ใน MySQL Workbench หรือไคลเอนต์ MySQL ใช้บัญชีที่มีสิทธิ์ `SELECT` เพื่อตรวจประวัติล่าสุด

```sql
SELECT created_at_utc, model_id, outcome, connector, elapsed_ms
FROM connectorlens.analysis_logs
ORDER BY id DESC
LIMIT 10;
```

### โมเดลทดลองเดิม

FastAPI ยังรองรับ `simple-cnn` และ `mobilenet-v3-small` สำหรับการทดลองทำนายลักษณะด้วยไฟล์ `.keras` เดิม ผลจากสองโมเดลนี้ใช้กฎใน [backend/connectors.py](backend/connectors.py) และเรียกใช้ได้ผ่าน API สคริปต์ทดลองเดิมอยู่ที่ [backend/train.py](backend/train.py)
