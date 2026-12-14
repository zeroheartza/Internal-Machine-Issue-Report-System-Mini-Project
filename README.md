# Internal Machine Issue Report System

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django_4.2-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-A30000?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

REST API สำหรับให้พนักงานในโรงงานแจ้งปัญหาเครื่องจักร ติดตามสถานะการซ่อม และดูสถิติว่าเครื่องไหนเสียบ่อย
ทุกครั้งที่เปลี่ยนสถานะ ระบบจะเก็บประวัติพร้อมความเห็นของช่างไว้ ย้อนดูได้ว่าแต่ละปัญหาผ่านขั้นตอนอะไรมาบ้าง

![รายละเอียดปัญหาพร้อมประวัติ](docs/screenshots/issue-detail.png)

## ฟีเจอร์

- ลงทะเบียนเครื่องจักร (ชื่อห้ามซ้ำ)
- แจ้งปัญหาของเครื่อง สถานะเริ่มต้นเป็น `Open`
- เปลี่ยนสถานะ (`Open` → `In Progress` → `Resolved`) พร้อมความเห็น และเก็บประวัติทุกครั้ง
- ดูรายการปัญหาแบบแบ่งหน้า (หน้าละ 5 รายการ)
- กรองปัญหาตามเครื่อง, หัวข้อ, รายละเอียด, ช่วงวันที่ และสถานะ
- นับจำนวนปัญหาต่อเครื่อง เรียงจากเครื่องที่เสียบ่อยที่สุด (รวมเครื่องที่ไม่เคยเสียด้วย)
- หาคำที่พบบ่อยที่สุดในหัวข้อปัญหา (top-k) เพื่อดูว่าอาการไหนเกิดซ้ำบ่อย

## โครงสร้างข้อมูล

```
Machine (id, name)
   │ 1
   │
   │ n
Issue (id, machine_id, issue, description, timestamp, status)
   │ 1
   │
   │ n
History (id, issue_id, status, timestamp, comment)
```

## API

| Method | Endpoint | ทำอะไร |
|---|---|---|
| POST | `/api/register_machine/` | ลงทะเบียนเครื่อง `{"name": "CNC Lathe 01"}` → `{"machine_id": 1}` |
| POST | `/api/report_issue/` | แจ้งปัญหา `{"machine_id": 1, "issue": "...", "description": "..."}` → `{"issue_id": 1}` |
| GET | `/api/retrive_all_issue_reports/?page=1` | รายการปัญหาทั้งหมด (หน้าละ 5) |
| GET | `/api/filter_issue_reports/?machine_id=&title=&description=&start_timestamp=YYYY-MM-DD&end_timestamp=YYYY-MM-DD&status=` | กรองปัญหา (ทุกพารามิเตอร์ไม่บังคับ) |
| GET | `/api/counting_issue_reports/?page=1` | จำนวนปัญหาต่อเครื่อง |
| GET | `/api/count_common_words/?top_k=5` | คำที่พบบ่อยในหัวข้อปัญหา |
| POST | `/api/resolvingandhistory/<issue_id>/` | เปลี่ยนสถานะ `{"status": "Resolved", "comment": "..."}` → ปัญหาพร้อมประวัติ |
| GET | `/api/retrieveissuedetail/<issue_id>/` | รายละเอียดปัญหาพร้อมประวัติ |

![จำนวนปัญหาต่อเครื่อง](docs/screenshots/counting.png)

## วิธีรัน

```bash
cd InternalMachineIssueReport
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata demo   # ข้อมูลตัวอย่าง: เครื่องจักร 6 เครื่อง ปัญหา 10 รายการ
python manage.py runserver
```

เปิด http://127.0.0.1:8000/api/retrive_all_issue_reports/ จะเห็นหน้า Browsable API ของ DRF ที่ลองยิง request ได้จากเบราว์เซอร์

ตอน deploy ให้ตั้ง environment variable `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False` และ `DJANGO_ALLOWED_HOSTS`

## Test

```bash
python manage.py test cores
```

ครอบคลุมการลงทะเบียนเครื่องซ้ำ, validation, การแบ่งหน้า, การกรอง, การนับปัญหาต่อเครื่อง, คำที่พบบ่อย และการเก็บประวัติตอนเปลี่ยนสถานะ
