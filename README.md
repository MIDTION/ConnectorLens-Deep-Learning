# ConnectorLens

**[🗺️ แผนพัฒนาระบบด้วย Docker, Supabase และ Vercel](#roadmap)** · ขณะนี้ยังใช้ MySQL ตาม Quick Start ด้านล่าง

## 🚀 เปิดโปรเจกต์ทันที (Quick Start)

> [!IMPORTANT]
> **เปิด PowerShell 2 แท็บใน VS Code แล้วรันคำสั่งแยกกัน** เปิดทั้งสองแท็บค้างไว้ระหว่างใช้งาน
>
> ถ้าเพิ่งติดตั้งครั้งแรก ให้เริ่มที่ [วิธีติดตั้งหรือรัน](#วิธีติดตั้งหรือรัน)

### 1️⃣ Terminal 1 — Backend (FastAPI + AI)

```powershell
Set-Location "$HOME\ConnectorLens-Deep-Learning"
$env:KERAS_HOME = Join-Path (Get-Location) ".venv/keras-cache"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --reload-dir backend
```

### 2️⃣ Terminal 2 — Frontend (Next.js)

```powershell
Set-Location "$HOME\ConnectorLens-Deep-Learning"
npm run dev
```

### 🌐 [เปิดเว็บไซต์ที่ localhost:3000](http://localhost:3000)

- [ดูเอกสาร API](http://127.0.0.1:8000/docs)
- **บันทึกและดูประวัติ** ต้องตั้งค่าและเปิด MySQL ก่อน หากไม่มี MySQL ยังวิเคราะห์ภาพได้
- **หยุดเซิร์ฟเวอร์** กด `Ctrl + C` ในแต่ละแท็บ

---

ConnectorLens เป็นเว็บสำหรับจำแนกหัวเสียบจากภาพถ่ายในรายวิชา Deep Learning รองรับ USB-C, Lightning, Micro-USB (Micro-B) และ USB-A โดย MobileCLIP และ OpenCLIP เปรียบเทียบได้ 11 ชนิด โดยเพิ่ม DC Barrel, Mini-USB (Mini-B), MagSafe 3, Apple Watch, Xiaomi Smart Band แบบสองจุด, Garmin แบบเสียบ และ Philips HQ8505  ควรถ่ายหัวเสียบทีละหนึ่งหัว ให้ปลายหัวอยู่ใกล้กลางภาพและเห็นรายละเอียดชัด

## วิธีวิเคราะห์ภาพ

1. อัปโหลดภาพ JPG, PNG หรือ WebP ขนาดไม่เกิน 8 MB หรือเลือกภาพตัวอย่าง
2. ถ้าในภาพมีหลายหัวหรือเห็นสายยาว ให้กด **เลือกหัวเสียบหนึ่งหัว** แล้วแตะสองมุมตรงข้ามรอบปลายโลหะ เลือกมุมหมุนทวนเข็มนาฬิกาได้ก่อนวิเคราะห์
3. ใช้ **MobileCLIP2-S0** ซึ่งเป็นค่าเริ่มต้นเมื่อติดตั้งพร้อม หรือเลือกโมเดลเปรียบเทียบ แล้วกด **วิเคราะห์**
4. ดูชนิดหัวเสียบและคะแนนความคล้ายของแต่ละชนิด หน้า **ดูรายละเอียดการตัดสินใจ** แสดงเกณฑ์และส่วนต่างระหว่างสองอันดับแรก

- **MobileCLIP2-S0** ใช้เวกเตอร์ภาพจาก encoder แบบ FastViT และเวกเตอร์คำอธิบายหัวเสียบภาษาอังกฤษ 3 แบบต่อชนิด รวมคะแนนความคล้ายกับคำอธิบาย 50% และเวกเตอร์เฉลี่ยของภาพฝึก 50% เมื่อมี backend/tips-s0.npz ถ้าไม่มีไฟล์นี้จะใช้เฉพาะคำอธิบาย ภาพถูกย่อเป็น 256×256 โดยรักษาสัดส่วนและเติมขอบ ระบบสรุปเมื่อคะแนนแรกถึง **0.20** และนำอันดับสองอย่างน้อย **0.008** [โมเดลของ Apple](https://huggingface.co/apple/MobileCLIP2-S0) · [ไฟล์ ONNX ที่ใช้](https://huggingface.co/felixhrdyn/mobileclip2-s0-onnx/tree/99ca0cd)
- **MobileCLIP2-S2** และ **OpenCLIP ConvNeXt-Large 320** ใช้คำอธิบายและเกณฑ์ตัดสินชุดเดียวกับ S0 โดยใช้ขนาดภาพ 256×256 และ 320×320 ตามลำดับ ตัวเข้ารหัสภาพของทั้งคู่ใช้ FastViT และ ConvNeXt [MobileCLIP2-S2 สำหรับ OpenCLIP](https://huggingface.co/timm/MobileCLIP2-S2-OpenCLIP) · [OpenCLIP ConvNeXt-Large 320](https://huggingface.co/laion/CLIP-convnext_large_d_320.laion2B-s29B-b131K-ft-soup)
ทุกโมเดลใช้ตัวเข้ารหัสสำเร็จรูป คะแนนอยู่ระหว่าง −1 ถึง 1 หากไม่ผ่านเกณฑ์ของโมเดล ระบบจะแสดง **“ยังระบุชนิดหัวสายไม่ได้”**

## MobileCLIP2-S2 Fine-tuned

เลือกโมเดลที่ 4 บนหน้าอัปโหลด ใช้น้ำหนัก S2 เดิมร่วมกับ [ชั้นท้ายที่ฝึกแล้ว](dataset/s2-finetune/best.pt) ซึ่งฝึกจากชุดหลักและ [ภาพเพิ่ม 5 ภาพ](dataset/s2-extra.csv) ระบบจัดอันดับจาก cosine similarity ของชั้นจำแนก 11 ชนิดและใช้เวกเตอร์ S2 เดิมตรวจวัตถุอื่น หลังฝึกใหม่ให้รีสตาร์ต FastAPI และรัน benchmark ก่อนสร้างกราฟด้วย `python -m backend.s2_report` เปิด [ผลการทดลอง](public/s2-results.html) จากเมนูบนเว็บไซต์

## ภาพอ้างอิงและผลทดสอบ

- [ชุดข้อมูล 11 คลาส](dataset/labels-11.csv) มี 177 ภาพ แบ่งเป็น train 124 ภาพ validation 24 ภาพ และ test 29 ภาพ รักษาชุดทดสอบเดิมไว้ ภาพสินค้า 88 ภาพใน charging-tips อาจเป็นภาพเรนเดอร์หรืออุปกรณ์ทดแทน ต้องตรวจสิทธิ์ก่อนเผยแพร่
- [เครดิต Wikimedia Commons](dataset/commons-credits.json) ระบุชื่อผู้สร้าง ใบอนุญาต และต้นทางสำหรับภาพฝึกเพิ่ม 14 ภาพและภาพวัตถุอื่น 20 ภาพ แปลงเป็น RGB JPEG และย่อให้ด้านยาวไม่เกิน 1000 พิกเซล ภาพแต่ละภาพใช้สัญญาอนุญาตตามต้นทาง สคริปต์ `dataset/commons_search.py` เก็บภาพผู้สมัครในแคชเพื่อคัดด้วยตาเท่านั้น
- ระบบตัดขอบเมื่อพื้นหลังเรียบและไม่ได้เลือกกรอบเอง ไม่ระบุตำแหน่งหัวเสียบในฉากซับซ้อนโดยตรง ทั้งสี่โมเดลต้องผ่านเกณฑ์คะแนน ส่วนต่าง และคะแนนความคล้ายกับข้อความหัวชาร์จต้องสูงกว่าข้อความวัตถุอื่น ผล Unknown รวมทั้งกรณีไม่ผ่านเกณฑ์และภาพคล้ายวัตถุอื่น
- หลังติดตั้งโมเดล รัน `python -m backend.audit_tips` ตรวจ SHA-256 กลุ่ม cable_id และคู่ภาพใกล้เคียง ตามด้วย `python -m backend.train_tips` เพื่อสร้าง backend/tips-s0.npz แล้วรีสตาร์ต API การฝึกใช้ตัวเข้ารหัสเดิมและสร้าง 500 ตัวอย่างต่อคลาสระหว่างรัน ปรับแสง มุม ความเบลอและความเอียงเฉพาะชุด train เลือกน้ำหนักด้วยค่าเฉลี่ย recall รายคลาสบน validation
- รัน `python -m backend.benchmark_tips` แล้ว `python -m backend.report_tips` เพื่อสร้าง [รายงานเปรียบเทียบแบบโต้ตอบ](dataset/evaluation/report.html) และ [สรุป CSV](dataset/evaluation/summary.csv) เปิด HTML จากโฟลเดอร์เดิมเพื่อดูภาพ แต่ละโมเดลทดสอบชุดหลัก 29 ภาพ ชุดกล้อง 16 ภาพที่มีเพียง 4 คลาส และวัตถุอื่น 20 ภาพแยกกัน ไม่ตอบนับเป็นพลาดในภาพหัวชาร์จ ส่วนชุดวัตถุอื่นวัดอัตราปฏิเสธเท่านั้น
- S2 Fine-tuned ถูก 27/29 ภาพในชุดหลัก และ 15/16 ภาพในชุดกล้อง ปฏิเสธวัตถุอื่นได้ 17/20 ภาพ ผลยังไม่ใช่ค่าประมาณการใช้งานทั่วไป คลาสใหม่มีภาพทดสอบเพียงชนิดละ 2 ภาพ ใช้ชุดเดิมวัดผลหลายรอบ และภาพต่างเว็บไซต์อาจมีต้นฉบับร่วมกัน
- [ผลทดสอบและคำสั่งรันซ้ำ](dataset/phone-benchmark/README.md) ใช้ภาพจากชุด benchmark ที่เก็บแยกจากรายการภาพอ้างอิง
- [ต้นแบบ Stitch](https://stitch.google.com/projects/14697424174161848801) แสดงแนวทางหน้าจอเดิมที่ใช้คะแนนรายลักษณะ

<a id="roadmap"></a>

## 🗺️ แผนพัฒนาระบบด้วย Docker, Supabase และ Vercel

> [!NOTE]
> **สถานะ — อยู่ระหว่างวางแผน** เป้าหมายคือเปิดระบบพัฒนาด้วยคำสั่งเดียว และเผยแพร่เว็บสำหรับการศึกษาในงบ **0 บาทต่อเดือน** ยังต้องทดสอบว่าโฮสต์ AI รองรับภาระงานจริงในโควตาฟรีได้หรือไม่

### ระบบที่วางแผนไว้

| ส่วนประกอบ | ระหว่างพัฒนา | เมื่อเผยแพร่ |
|---|---|---|
| เว็บ Next.js | Docker Compose พอร์ต 3000 | Vercel Hobby |
| FastAPI และโมเดล AI | Docker Compose พอร์ต 8000 ใช้ Volume เก็บโมเดล | ทดลองโฮสต์แยกจาก Vercel และประมวลผลบางส่วนในเบราว์เซอร์ |
| ประวัติการวิเคราะห์ | Supabase PostgreSQL สำหรับทดสอบ | Supabase PostgreSQL แยกข้อมูลจริงจากข้อมูลทดสอบ |
| บัญชีและรูปภาพ | ทดสอบสิทธิ์ผู้ใช้ | Supabase Auth และใช้ Storage เฉพาะเมื่อเลือกเก็บภาพ |

### ขั้นตอนดำเนินงาน

1. **จัดสภาพแวดล้อมด้วย Docker Compose**
   - [ ] สร้าง Dockerfile สำหรับ Next.js และ FastAPI พร้อม `compose.yaml` และ `.dockerignore`
   - [ ] แยกไฟล์โมเดลและข้อมูลลับออกจากอิมเมจ ทดสอบว่าเปิดระบบใหม่ได้โดยไม่ต้องดาวน์โหลดโมเดลซ้ำ
   - [ ] ทดสอบคำสั่งเป้าหมาย `docker compose up -d --build` และตรวจสถานะด้วย `docker compose ps` หลังสร้างไฟล์ครบ
2. **ย้ายประวัติจาก MySQL ไป Supabase PostgreSQL**
   - [ ] สำรอง MySQL ออกแบบตาราง `analysis_logs` และเปลี่ยนไดรเวอร์ฝั่ง FastAPI
   - [ ] กำหนดสิทธิ์และเปิด Row Level Security (RLS) ก่อนให้เว็บเข้าถึงข้อมูล เก็บกุญแจสิทธิ์สูงไว้ฝั่งเซิร์ฟเวอร์เท่านั้น
   - [ ] ย้ายข้อมูล ตรวจจำนวนแถว เวลา และผลวิเคราะห์เทียบกับต้นฉบับ ทดสอบอ่านและเขียนผ่าน API ก่อนสลับระบบ เก็บ MySQL เดิมไว้สำหรับย้อนกลับ
3. **กำหนดสิทธิ์เข้าถึงประวัติ**
   - [ ] ทดสอบ Supabase Auth และ Google OAuth รวมถึงการใช้งานแบบ Guest
   - [ ] ทดสอบว่าผู้ใช้ต่างบัญชีอ่านประวัติของกันและกันไม่ได้ แยกประวัติเดิมที่ยังไม่มีเจ้าของไว้จนกว่าจะกำหนดสิทธิ์
4. **ทดสอบการประมวลผล AI**
   - [ ] เปรียบเทียบการรันทั้ง 4 โมเดลบน Hugging Face Docker Spaces กับการรัน S0 ผ่าน ONNX Runtime Web และส่งงานโมเดลใหญ่ไปยัง FastAPI
   - [ ] วัด RAM เวลาเริ่มระบบ เวลาวิเคราะห์ และความแม่นยำ ทดสอบส่งรูปสูงสุด 8 MB จากเบราว์เซอร์ไป FastAPI โดยตรง เพราะ [Vercel Functions](https://vercel.com/docs/functions/limitations) จำกัดขนาดคำขอที่ 4.5 MB
5. **เผยแพร่และตรวจสอบระบบ**
   - [ ] เชื่อม GitHub กับ Vercel ตั้งค่า Environment Variables และจำกัด CORS ให้ตรงกับโดเมนเว็บ
   - [ ] ทดสอบตั้งแต่อัปโหลดภาพจนถึงเปิดประวัติ ตรวจโควตา [Vercel Hobby](https://vercel.com/docs/plans/hobby) และ [Supabase Free](https://supabase.com/pricing) ก่อนเปิดใช้งานจริง
   - [ ] อัปเดต Quick Start ด้วยคำสั่งที่ผ่านการทดสอบแล้ว

### เรื่องที่ยังรอตัดสินใจ

| เรื่อง | ข้อเสนอเบื้องต้น | ทางเลือกอื่น |
|---|---|---|
| บัญชี | ทุกคนวิเคราะห์ได้ เข้าสู่ระบบเพื่อบันทึกประวัติ | บังคับเข้าสู่ระบบ หรือใช้ประวัติร่วมกัน |
| รูปภาพ | เก็บเฉพาะผลวิเคราะห์ | เก็บภาพย่อหรือภาพต้นฉบับใน Supabase Storage |
| การรัน AI | แบ่งงานระหว่างเบราว์เซอร์กับคลาวด์ | รันทั้งหมดบนคลาวด์ หรือให้บริการเฉพาะโมเดลเล็กในเบราว์เซอร์ |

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

คำสั่ง `backend.mobileclip` ดาวน์โหลดไฟล์ ONNX และ tokenizer ประมาณ 112 MB ไปที่ `backend/weights/mobileclip2-s0/` แล้วตรวจ SHA-256 การวิเคราะห์ทำใน FastAPI บนเครื่องและไม่ส่งภาพไปที่บริการภายนอก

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

### ประวัติการวิเคราะห์

FastAPI อ่านและเขียนประวัติผ่าน MySQL เท่านั้น ดูที่ [ประวัติการวิเคราะห์](http://localhost:3000/logs) ผู้ที่เข้าถึงหน้าเว็บได้จะเห็นประวัติร่วมกัน หากไม่มีการตั้งค่าฐานข้อมูล ระบบวิเคราะห์ภาพยังทำงานได้ แต่จะไม่บันทึกผลและหน้าอ่านประวัติจะไม่พร้อมใช้งาน

เครื่องพัฒนานี้ติดตั้ง MySQL Community Server 8.4 แบบต่อผู้ใช้ที่ `%LOCALAPPDATA%\ConnectorLens` และตั้งให้เริ่มเมื่อลงชื่อเข้า Windows ใช้ TCP `127.0.0.1:3307` เพื่อแยกจาก XAMPP ฐานข้อมูล `connectorlens` ตาราง `analysis_logs` บัญชี `cl_reader` มีสิทธิ์ SELECT และ `cl_writer` มีสิทธิ์ INSERT เท่านั้น

FastAPI อ่านการตั้งค่าจาก `%LOCALAPPDATA%\ConnectorLens\fastapi.json` หากไม่ได้ตั้งตัวแปร `CONNECTORLENS_MYSQL_DATABASE` ในเทอร์มินัล หากตั้งตัวแปรนี้แล้วจะใช้การตั้งค่าจาก environment ทั้งชุด เก็บไฟล์นี้และ `admin.ini` ไว้นอก Git และห้ามแนบกับงานส่ง ไฟล์ SQLite เดิมเก็บเป็นสำเนาสำรองหลังย้ายด้วย [migrate_history.py](backend/migrate_history.py)

ตรวจการเชื่อมต่อบนเครื่องนี้ใน PowerShell โดยไม่แสดงรหัสผ่าน

```powershell
$dbFolder = Join-Path $env:LOCALAPPDATA 'ConnectorLens'
& "$dbFolder\mysql-8.4.13.1-winx64\bin\mysql.exe" "--defaults-file=$dbFolder\admin.ini" -e "SELECT VERSION(), @@port, COUNT(*) FROM connectorlens.analysis_logs"
Invoke-RestMethod http://127.0.0.1:8000/logs
```

หากใช้ MySQL Workbench ให้เลือก Standard TCP/IP, Hostname `127.0.0.1`, Port `3307`, Username `cl_reader`, Default Schema `connectorlens` โดยใช้ค่าจากช่อง `CONNECTORLENS_MYSQL_READ_PASSWORD` ในไฟล์ตั้งค่าฝั่ง FastAPI บนเครื่องนี้ ห้ามส่งรหัสผ่านผ่านแชต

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

FastAPI ยังรองรับ `simple-cnn` สำหรับการทดลองทำนายลักษณะด้วยไฟล์ `.keras` เดิม ผลจากโมเดลนี้ใช้กฎใน [backend/connectors.py](backend/connectors.py) และเรียกใช้ได้ผ่าน API สคริปต์ทดลองเดิมอยู่ที่ [backend/train.py](backend/train.py)
