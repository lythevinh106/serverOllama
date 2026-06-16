# Server Ollama OCR API

A standalone, simple and clean FastAPI server bridging your PDF/Image Purchase Orders (POs) to the local Ollama Vision model (`qwen2.5vl:3b`).

## Prerequisites

- Python 3.10+
- Ollama running locally with the `qwen2.5vl:3b` model downloaded.

## Installation

1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Server

### Development Mode (HTTP)
Run the server locally on port 8000:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode (HTTPS)
To run over HTTPS securely, you need an SSL certificate and key. For local testing, you can generate self-signed certificates:
```bash
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -sha256 -days 365 -nodes
```

Then run `uvicorn` pointing to these certificates:
```bash
uvicorn main:app --host 0.0.0.0 --port 443 --ssl-keyfile=./key.pem --ssl-certfile=./cert.pem
```

## API Documentation
Once running, interactive Swagger UI documentation is available at:
- `http://localhost:8000/docs` (or `https://.../docs` if using HTTPS)

### Endpoint
`POST /api/v1/extract-po`
- **Request**: `multipart/form-data` với trường `file` (PDF hoặc ảnh).
- **Response**: JSON trả về cấu trúc bao gồm Markdown đã extract và bảng HTML chuẩn hóa.
