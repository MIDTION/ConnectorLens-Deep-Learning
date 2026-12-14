# แหล่งที่มาของรูป ConnectorLens

ชุดข้อมูลใน [labels.csv](labels.csv) มี 75 ภาพ แบ่งเป็นชุดฝึก 50 ภาพ ชุด validation 10 ภาพ และชุดทดสอบ 15 ภาพ ทุกชุดครอบคลุมหัวเสียบครบ 4 ชนิด ภาพจากสายเส้นเดียวกันอยู่ในชุดเดียวกัน และช่องลักษณะที่ดูไม่ชัดจากมุมภาพจะเว้นว่างไว้

ภาพ 67 ภาพมาจากรายการ [commons-candidates.csv](commons-candidates.csv) ซึ่งระบุผู้สร้าง สัญญาอนุญาต แหล่งที่มา และการครอปไว้ตามไฟล์ ภาพใน `reviewed-crops/` และภาพที่ระบุว่าครอปใน `commons-second-round/` จัดกรอบให้เห็นหัวเสียบเดียว ภาพที่เหลืออีก 8 ภาพเป็นชุดเริ่มต้นตามตารางนี้

เมื่อเทรนด้วยชุดนี้ สคริปต์ใช้ค่า loss บน validation เลือกรอบเทรนก่อนประเมินผลบน test การเปิด `--augment` จะเพิ่มการพลิก หมุน เลื่อน และปรับคอนทราสต์เฉพาะชุดฝึก

เทรน Simple CNN ซ้ำจากรากโปรเจกต์ใน PowerShell โดยเก็บไฟล์ทดลองแยกจากโมเดลที่เว็บโหลด

```powershell
$env:CONNECTORLENS_MODELS_DIR = "backend/weights/experiments/retrain"
.\.venv\Scripts\python.exe -m backend.train dataset/labels.csv --model simple-cnn --augment --epochs 100 --batch-size 8
Remove-Item Env:CONNECTORLENS_MODELS_DIR
```

เทรนตัวเปรียบเทียบที่ทำนายชนิดหัวเสียบโดยตรงจากคอลัมน์ `connector` ด้วย Simple CNN โครงสร้างเดียวกันและชุดข้อมูลเดิม

```powershell
.\.venv\Scripts\python.exe -m backend.train dataset/labels.csv --model simple-cnn --task connector --augment --epochs 100 --batch-size 8
```

คำสั่งจะแสดงจำนวนภาพที่ทายถูกและตารางชนิดจริงเทียบกับชนิดที่ทำนาย โดยเลือกคลาสที่ได้คะแนนสูงสุดทุกภาพ ลำดับผลลัพธ์ของโมเดลคือ USB-C, Lightning, Micro-USB (Micro-B), USB-A และไฟล์ทดลองจะอยู่ที่ `backend/weights/experiments/simple-cnn-direct.keras`

| ไฟล์ | ผู้สร้าง | สัญญาอนุญาต | ต้นฉบับ |
| --- | --- | --- | --- |
| `usb-c-project-kei.jpg` | Project Kei | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Usb type-c plug socket.jpg](https://commons.wikimedia.org/wiki/File:Usb_type-c_plug_socket.jpg) |
| `lightning-wikideas1.webp` | Wikideas1 | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | [Apple Lightning Connector.webp](https://commons.wikimedia.org/wiki/File:Apple_Lightning_Connector.webp) |
| `micro-usb-masamic.jpg` | masamic | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | [MicroB USB Plug.jpg](https://commons.wikimedia.org/wiki/File:MicroB_USB_Plug.jpg) |
| `usb-a-emil.jpg` | Emil (Emilio_13) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | [USB-A.jpg](https://commons.wikimedia.org/wiki/File:USB-A.jpg) |
| `usb-c-viinamaki.jpg` | Santeri Viinamäki | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [USB Type-C plug 20170626.jpg](https://commons.wikimedia.org/wiki/File:USB_Type-C_plug_20170626.jpg) |
| `lightning-ryse93.jpg` | Ryse93 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | [Lightning connector 01.jpg](https://commons.wikimedia.org/wiki/File:Lightning_connector_01.jpg) |
| `micro-usb-mexxin.jpg` | Mexxin | สาธารณสมบัติ | [Micro USB.jpg](https://commons.wikimedia.org/wiki/File:Micro_USB.jpg) |
| `usb-a-frank.jpg` | Andreas Frank | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) | [USB TypeA Plug.JPG](https://commons.wikimedia.org/wiki/File:USB_TypeA_Plug.JPG) |

เปลี่ยนชื่อไฟล์เพื่ออ้างอิงจาก CSV ชุดข้อมูลใช้ทั้งไฟล์ต้นฉบับและภาพขนาดย่อจาก Wikimedia Commons
