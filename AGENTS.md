# กติกาการทำงานใน repo `presentation-tayakorn-pm`

> คู่มือสำหรับ AI agent ทุกตัวที่เข้ามาทำงานใน repo สาธารณะนี้ (บัญชี GitHub `LOXMAN`)

## 1. ภาพรวมและโครงสร้างไฟล์

repo นี้เก็บ presentation HTML ไฟล์เดียวสำหรับสมัครงานตำแหน่ง Project Manager ของ Tayakorn Srisoem (ทยากร ศรีเสริม) เผยแพร่บน GitHub Pages (`https://loxman.github.io/presentation-tayakorn-pm/`) จาก branch `main` ราก `/` หากต้องการทำ presentation ชุดใหม่ในอนาคต ให้สร้าง repo แยกต่างหาก ไม่เพิ่มเข้ามาใน repo นี้

| พาธ | หน้าที่ |
| --- | --- |
| `index.html` | หน้า presentation หลัก ภาพทั้งหมดฝังอยู่แบบ base64 |
| `assets/images/` | สำเนาภาพประกอบสไลด์ 9 ไฟล์ |
| `assets/fonts/` | ฟอนต์ Google Sans, IBM Plex Sans Thai และใบอนุญาต `OFL-*.txt` |
| `assets/favicon.svg` | ไอคอนแท็บ browser สี navy และส้ม อ้างจาก `<link rel="icon">` ใน `index.html` |
| `assets/tayakorn-srisoem-pm-khaojai-it-resume.pdf` | ไฟล์ resume ฉบับ PDF |
| `scripts/check_site.py` | ตัวตรวจโครงสร้างและรายการไฟล์ `ALLOWED` |
| `.nojekyll` | สั่ง GitHub Pages ข้าม Jekyll เพื่อเสิร์ฟ static HTML ตรง ๆ |
| `LICENSE`, `README.md` | สัญญาอนุญาต CC BY-NC 4.0 และเอกสารแนะนำ repo |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` | กติกาการทำงานของ AI agent (ไฟล์นี้อ้างอิงร่วมกัน) |
| `.gitignore` | กันไฟล์ระบบ macOS, cache และไฟล์ร่าง |

## 2. ข้อเท็จจริงและเนื้อหา

- ห้ามแก้ไขข้อเท็จจริง ประวัติการทำงาน ตัวเลข หรือข้อมูลใน resume และสไลด์โดยไม่ได้รับคำสั่งจากเจ้าของ repo
- คงปุ่ม "กลับหน้า Landing" ในหน้า 11 และ HUD ที่ชี้ `../landing/site/index.html` ไว้ตามเดิม แม้ปลายทางยังไม่มี (จะแก้ใน feature branch เมื่อ repo landing พร้อม)

## 3. กติกาเทคนิคของเว็บ

- ใช้ relative path (`assets/...`) ใน HTML เท่านั้น เพื่อไม่ให้ลิงก์เสียบน GitHub Pages
- คง `<meta name="robots" content="noindex">` ไว้ใน `index.html` จนกว่าเจ้าของ repo จะสั่งเอาออก และห้ามสร้าง `robots.txt` ที่ใช้ `Disallow`
- ห้ามลบ `.nojekyll` หรือไฟล์ `assets/fonts/OFL-*.txt`
- ภาพใน `index.html` ฝังแบบ base64 ถ้าเปลี่ยนภาพต้องแก้ทั้งใน `index.html` และไฟล์ใน `assets/images/` ให้ตรงกัน
- หากเพิ่มไฟล์ใหม่ใน repo ต้องเพิ่มพาธเข้าใน `ALLOWED` ของ `scripts/check_site.py` ด้วย

## 4. ความปลอดภัยของ repo สาธารณะ

ประวัติ git ของ repo สาธารณะเปิดให้ทุกคนเห็นและลบย้อนหลังได้ยาก แม้ลบไฟล์ใน commit ถัดไปข้อมูลก็ยังค้างอยู่ใน history ดังนั้นห้ามนำไฟล์ต่อไปนี้เข้า repo:

- ไฟล์ร่าง บันทึกการทำงาน และไฟล์ชั่วคราว
- ภาพหน้าจอที่ยังไม่ปิดชื่อลูกค้าหรือข้อมูลงานของบริษัท
- ข้อมูลส่วนตัวอื่นนอกเหนือจากที่อยู่ใน resume และหน้า deck
- secret, token, API key, รหัสผ่าน หรือไฟล์ `.env`
- ภาพใหม่หรือภาพที่แก้ไขที่ยังไม่ได้ล้าง EXIF/GPS (ต้องล้างเฉพาะไฟล์ที่เพิ่มหรือแก้ด้วย `exiftool` หรือเครื่องมืออื่นที่ได้ผลเท่ากันก่อน stage โดยห้ามรันกับทั้งโฟลเดอร์ `assets/images/` เพราะภาพเดิมทั้ง 9 ไฟล์ไม่มี GPS และต้องตรงกับภาพ base64 ใน `index.html` ทุกไบต์)

## 5. คำสั่งตรวจสอบก่อน commit

รันคำสั่งตรวจทุกครั้งหลังแก้ไฟล์ (รวมถึงตรวจว่าภาพไม่มี GPS):

```bash
python3 scripts/check_site.py
```

หากมีภาพใหม่หรือแก้ไขภาพ ให้ล้าง EXIF เฉพาะไฟล์นั้นโดยระบุชื่อไฟล์ก่อนนำไปฝังใน `index.html` และ `git add` (ห้ามรันกับทั้งโฟลเดอร์):

```bash
exiftool -all= -overwrite_original assets/images/<ไฟล์ใหม่>.jpg
```

## 6. กติกา Git และ Branch

ใช้ Git Flow โดยตั้ง `main` เป็น branch หลักสำหรับขึ้นเว็บ:

1. แตก branch `feature/<เรื่อง>` จาก `develop` (เช่น แก้ข้อความหน้า 11 ให้แตกเป็น `feature/edit-slide-11`)
2. แก้ไข `index.html` (และไฟล์ใน `assets/` หากเปลี่ยนภาพ) แล้วรัน `python3 scripts/check_site.py` ให้ผ่าน
3. ระบุไฟล์ที่ต้องการ commit ด้วย `git add <ไฟล์>` เสมอ ห้ามใช้ `git add .`
4. merge `feature/<เรื่อง>` เข้า `develop` หลัง `python3 scripts/check_site.py` ผ่าน แล้ว push `develop`
5. เปิด pull request จาก `develop` เข้า `main` เท่านั้น ห้ามเปิดจาก branch อื่น
6. merge pull request เข้า `main` เมื่อเจ้าของ repo สั่งเท่านั้น เว็บจริงจะอัปเดตทันทีที่ `main` เปลี่ยน

branch `main` ถูกป้องกันบน GitHub: push ตรงเข้า `main` จะถูกปฏิเสธ (รวมถึงเจ้าของ repo) ต้องเข้าผ่าน pull request เท่านั้น ห้าม force push ห้ามลบ branch `main` และห้ามพยายามปิดหรือแก้ค่าการป้องกัน · GitHub บังคับไม่ได้ว่า pull request ต้องมาจาก `develop` ข้อ 5 จึงเป็นกติกาที่ agent ต้องทำเอง
