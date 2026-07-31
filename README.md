# AI Customer Support System

Hệ thống hỗ trợ khách hàng sử dụng AI với nhiều kênh tiếp nhận yêu cầu:
- Website (React)
- Email (Gmail)

Các chức năng:
- AI phân loại ticket
- AI xác định mức ưu tiên
- AI trả lời tự động
- RAG từ PDF
- Trích dẫn nguồn tham khảo
- Chuyển nhân viên khi AI không xử lý được
- Quản lý ticket
- Theo dõi trạng thái ticket

# Kiến trúc hệ thống

```
                 React (Vite)
                      │
                      ▼
               FastAPI Backend
                      │
      ┌───────────────┼────────────────┐
      │               │                │
      ▼               ▼                ▼
 MongoDB          ChromaDB         Gmail (IMAP/SMTP)
                      │                │
                      ▼                │
             PDF Knowledge Base        │
                      │                │
                      └──────┬─────────┘
                             ▼
                  OpenAI Responses API
```

# Công nghệ sử dụng
## Yêu cầu hệ thống

- Python 3.10.x (Khuyến nghị)
- Node.js 20+
- npm 10+
- Git

## Frontend

- React
- Vite
- React Select

## Backend

- FastAPI
- Uvicorn
- OpenAI Responses API
- OpenAI Embeddings (text-embedding-3-small)
- ChromaDB
- MongoDB Atlas

# Cài đặt Backend

## 1. Clone project
```bash
git clone https://github.com/your-account/support-ai.git
```

## 2.
```bash
cd backend
```

## 3.
Tạo Virtual Environment
```bash
python -m venv venv
```

Windows
```bash
venv\Scripts\activate
```

Linux
```bash
source venv/bin/activate
```

## 4.
Cài package
```bash
pip install -r requirements.txt
```

# Backend Environment

Tạo file

```
backend/.env
```

Thêm

```env
OPENAI_API_KEY=YOUR_OPENAI_KEY

MONGO_URI=YOUR_MONGODB_URI

BASE_URL=http://localhost:8000

FRONTEND_URL=http://localhost:5173

EMAIL_ADDRESS=your_support@gmail.com

EMAIL_PASSWORD=your_app_password (không phải mật khẩu Gmail)
```

# Chạy Backend

```bash
uvicorn app:app --reload
```

# Cài đặt Frontend
```bash
npm install
```

Tạo

```
.env
```

```env
VITE_API_URL=http://localhost:8000
```

Chạy

```bash
npm run dev
```

Frontend

```
http://localhost:5173
```

# MongoDB

Tạo MongoDB Atlas

Database

```
CustomerSupport
```

Collection

```
tickets
```

# Kho tri thức

Thêm các file PDF vào

```
backend/documents
```

Sau đó chạy

```bash
python ingest.py
```

Vector sẽ được lưu vào (Nếu chưa chạy ingest.py thì AI sẽ không tìm được dữ liệu trong PDF.)

```
backend/chroma_db
```

# API

## POST

```
/support
```

Tạo ticket mới

## GET

```
/tickets
```

Lấy danh sách ticket

## GET

```
/ticket/{ticketId}
```

Lấy chi tiết ticket

---

## PUT

```
/ticket/{ticketId}
```

Nhân viên trả lời ticket

# Deploy Frontend

Deploy bằng

```
Vercel
```

Root Directory

```
.
```

Environment

```env
VITE_API_URL=https://your-backend.onrender.com
```

# Deploy Backend

Deploy bằng

```
Render
```

Root Directory

```
backend
```

Start Command

```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

```
pip install -r requirements.txt
```

Environment

```env
OPENAI_API_KEY=

MONGO_URI=

BASE_URL=https://your-backend.onrender.com

FRONTEND_URL=https://your-frontend.vercel.app
```

# License

MIT License