2. Cấu trúc thư mục chuẩn Harness Architecture

cv_harness/
├── .env # Biến môi trường thật (KHÔNG push lên Git)
├── .env.example # Mẫu biến môi trường (push lên Git cho team)
├── .gitignore # Bỏ qua .env, .venv/, **pycache**/, logs/
├── requirements.txt # Danh sách thư viện
├── main.py # Điểm vào (Entry point) để chạy chương trình
│
├── src/ # Toàn bộ mã nguồn
│ ├── config.py # Đọc .env & quản lý Settings
│ ├── schemas.py # Hợp đồng dữ liệu (Pydantic) - độc lập với LangChain
│ ├── orchestrator.py # Bộ điều phối vòng đời Harness (thay cho app.py cũ)
│ │
│ ├── context/ # TẦNG 1: Input & Context Harness
│ │ ├── **init**.py
│ │ ├── pii.py # Ẩn PII (tách từ ingest.py)
│ │ └── loader.py # (Mở rộng sau) Đọc PDF/DOCX sang text
│ │
│ ├── core/ # TẦNG 2: Model Core (NƠI DUY NHẤT dùng LangChain)
│ │ ├── **init**.py
│ │ ├── prompts.py # Quản lý template & phiên bản prompt
│ │ └── chain.py # Ghép LCEL + ChatOpenAI + with_structured_output
│ │
│ ├── guardrails/ # TẦNG 3: Verification & Policy Gate
│ │ ├── **init**.py
│ │ ├── verify.py # Kiểm chứng trích dẫn (chống bịa)
│ │ └── gate.py # Luật rẽ nhánh (auto_advance / human_review)
│ │
│ └── observability/ # TẦNG 4: Audit & Logging
│ ├── **init**.py
│ └── audit.py # Ghi log JSONL (model, prompt_version, decision)
│
└── tests/ # Unit test chạy độc lập, không tốn token OpenAI
├── test_pii.py
├── test_verify.py
└── test_gate.py
