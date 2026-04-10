<!-- # cspell:disable -->

# Machine Translation API: English to Vietnamese

## Thông tin sinh viên
- **Họ tên:** Trần Nam Việt
- **MSSV:** 24120155
- **Lớp:** 24CTT5

## Thông tin mô hình
- **Tên mô hình**: `opus-mt-en-vi` (Helsinki-NLP)
- **Liên kết Hugging Face**: [https://huggingface.co/Helsinki-NLP/opus-mt-en-vi](https://huggingface.co/Helsinki-NLP/opus-mt-en-vi)

## Mô tả hệ thống
Hệ thống là một Web API được xây dựng bằng FastAPI, cung cấp dịch vụ dịch thuật tự động từ tiếng Anh sang tiếng Việt dựa trên mô hình mã nguồn mở.

### Các chức năng của hệ thống:
- `GET /`: Lấy thông tin mô tả hệ thống.
- `GET /health`: Kiểm tra trạng thái hoạt động của API và mô hình.
- `POST /predict`: Dịch văn bản.

### Các điểm nổi bật của hệ thống: **Luồng kiểm tra và tiền xử lý dữ liệu chặt chẽ** để chống lỗi ảo giác (hallucination) và quá tải mô hình:
- **Validation (Pydantic):** Chặn các yêu cầu rỗng hoặc chỉ chứa khoảng trắng ngay từ đầu.
- **Text Cleaning (Regex):** Loại bỏ bớt ký tự đặc biệt, đảm bảo độ chính xác khi đếm từ.
- **Language Detection (Langdetect):** Kiểm tra ngôn ngữ đầu vào. Có cơ chế bỏ qua nhận diện ngôn ngữ với các câu ngắn (1-2 từ) nhưng chặn đứng các văn bản không phải tiếng Anh để bảo vệ mô hình.
- **Timeout Handling (Asyncio):** Giới hạn thời gian chạy mô hình (15s), ngăn chặn nghẽn luồng server.
- **Giới hạn độ dài dữ liệu đầu vào và đầu ra:** Giới hạn đầu vào đó độ dài 1500 ký tự và giới hạn đầu ra là 512 token.

### Những lỗi chưa khắc phục được
- Với những câu ngắn (1-2 từ) nhưng người dùng cố tình nhập sai, hoặc 1 từ quá dài thì có thể hệ thống trả về kết quả không chính xác.
- Chưa xử lý triệt để dấu câu dữ liệu đầu vào, nếu có quá nhiều dấu câu thì kết quả trả về không hoàn toàn chính xác.
- 

## Hướng dẫn cài đặt thư viện
Hệ thống yêu cầu phiên bản Python 3. Để cài đặt thư viện cần thiết, hãy mở terminal tại thư mục gốc và chạy lệnh sau:

```bash
pip install -r requirements.txt
```
Lần đầu tiên chạy script, hệ thống sẽ tự động tải mô hình từ Hugging Face về máy tính, có thể mất một vài phút tùy tốc độ mạng.

## Hướng dẫn chạy chương trình
Khởi động máy chủ FastAPI cục bộ bằng Uvicorn với lệnh sau:
```bash
uvicorn main::app --reload
```
Sau khi server khởi động thành công, bạn có thể truy cập:
- API URL gốc: http://127.0.0.1:8000
- Swagger UI (Giao diện test API tự động): http://127.0.0.1:8000/docs

## Hướng dẫn gọi API và ví dụ request/response
Hệ thống cung cấp 3 endpoint chính:
### GET /
Trả về thông tin giới thiệu ngắn gọn về hệ thống API.
```
GET http://127.0.0.1:8000/
```
**Response:**
```json
{
    "system_name": "API translation system",
    "model": "Helsinki-NLP/opus-mt-en-vi",
    "description": "Machine translation API system from English to Vietnamese"
}
```
***
### GET /health
Trả về trạng thái hoạt động của API và mô hình
```
GET http://127.0.0.1:8000/health
```
**Response** 
```json
{
    "status_code": "ok", 
    "message": "The system is active."
}
```

***
### POST /predict
```
{
    "url" : "http://127.0.0.1:8000/predict",
    "json": input_text
    "Content-Type": "application/json"
}
```

**Responce**
```json
{
    "status": "success",
    "data": {
        "source_text": "I'm interested in coding and learning AI machine.",
        "translated_text": "Tôi quan tâm đến việc tạo ra và học tập AI máy."
    }
}
```

## Liên kết video demo
https://drive.google.com/file/d/1_cBokzxdhaQb8WKpceLghgfQriYzWjvA/view?usp=drive_link