# MobileCLIP2-S2 · Partial fine-tuning

ใช้ Python 3.14.6 และ PyTorch 2.15.0+cpu บนเครื่อง RAM 15.2 GiB มี RTX 3050 Laptop 4 GiB แต่ PyTorch รุ่นนี้ไม่มี CUDA จึงเก็บ feature map หลัง FastViT stages ใน RAM แล้วฝึกด้วย CPU

## ทำซ้ำจากโฟลเดอร์โครงการ

ติดตั้ง OpenCLIP และน้ำหนัก S2 ตาม README หลักก่อน คำสั่งฝึกจะเขียนผลทับในโฟลเดอร์นี้

```powershell
.venv/Scripts/python.exe -m backend.audit_tips
.venv/Scripts/python.exe -m backend.finetune_s2
.venv/Scripts/python.exe -m backend.check_s2
```

ใช้ [ชุดหลัก](../labels-11.csv) กับ [ภาพเพิ่มเฉพาะ S2](../s2-extra.csv) จาก [Wikimedia Commons](../commons-credits.json) รวม train 129 ภาพ validation 24 ภาพ test 29 ภาพ แต่ละภาพฝึกมีภาพเดิมและภาพหมุนปรับแสงอีกหนึ่งภาพ รวม 258 ตัวอย่างต่อรอบ ไม่มีการเพิ่มภาพใน validation หรือ test ตรวจพบภาพคล้ายกันในชุด train คู่เดียวที่ correlation ≥ 0.95 การตรวจนี้ไม่รับประกันว่าคัดภาพจากแหล่งซ้ำออกได้ทั้งหมด

ล็อก stem และ stages ทั้งหมด คงสถิติ BatchNorm เดิม ฝึก final_conv กับ projection ที่ learning rate 0.00001 และหัวจำแนก cosine 11 คลาสที่เริ่มจากเวกเตอร์ข้อความ ที่ learning rate 0.0001 ใช้ AdamW, weighted cross-entropy, batch 8 และ seed 2026 เลือก validation loss ต่ำสุดภายใน 30 รอบ โดยหยุดถ้าไม่ดีขึ้น 5 รอบติดกัน [best.pt](best.pt) เก็บเฉพาะชั้นท้ายและหัวจำแนก ต้องโหลดร่วมกับ S2 revision เดิม

## ผล

[ตรวจโหลดซ้ำ](verification.json) ได้ผลรายภาพตรงกันครบ 29 ภาพ เมื่อบังคับเลือกอันดับหนึ่ง S2 เดิมถูก 25/29 และหลังฝึกถูก 27/29 แก้ได้ 3 ภาพและพลาดเพิ่ม 1 ภาพ สองภาพที่ยังผิดมาจาก Micro-USB ชุดเดียวกัน ดู [ผลรายภาพ](predictions.csv) และ [ประวัติฝึก](history.csv)

ผลนี้ไม่รวมการปฏิเสธวัตถุอื่น และใช้ชุดทดสอบเดิมที่เคยประเมินโมเดลก่อนหน้า ข้อมูลต่อคลาสมีน้อย จึงยังสรุปความแม่นยำในงานจริงไม่ได้ เว็บไซต์ใช้ checkpoint นี้ในโมเดลที่ 4 และประเมินแยกเมื่อเปิดการปฏิเสธวัตถุอื่น ดู [ผลการทดลอง](../../public/s2-results.html) และ [ผลรายภาพผ่านระบบวิเคราะห์](../evaluation/mobileclip2-s2-finetuned.csv)
