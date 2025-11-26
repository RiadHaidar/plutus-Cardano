# Plutus AI Service - REST API Wrapper

A Flask-based REST API wrapper for the Plutus model (via Hugging Face), designed to be migrated to gRPC for SingularityNET integration.

## Project Structure

```
plutus-snet-service/
├── app.py              # Flask REST server
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (API keys)
├── test_api.py        # API testing script
└── README.md          # This file
```

## Prerequisites

- Python 3.10 or higher
- Hugging Face API token
- Internet connection

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment variables:**
   - Edit `.env` file with your Hugging Face token
   - Or set environment variable: `export HF_TOKEN=your_token_here`

## Running the Service

**Start the Flask server:**
```bash
python app.py
```

The service will start on `http://localhost:8000`

## API Endpoints

### 1. Health Check
```bash
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "plutus-ai-service",
  "model": "google/gemma-3-12b-it:featherless-ai"
}
```

### 2. Chat (Text Only)
```bash
POST /chat
Content-Type: application/json

{
  "message": "What is the capital of France?"
}
```

**Response:**
```json
{
  "response": "The capital of France is Paris.",
  "finish_reason": "stop",
  "model": "google/gemma-3-12b-it",
  "usage": {
    "prompt_tokens": 12,
    "completion_tokens": 8,
    "total_tokens": 20
  }
}
```

### 3. Chat (With Image)
```bash
POST /chat
Content-Type: application/json

{
  "message": "Describe this image",
  "image_url": "https://example.com/image.jpg"
}
```

## Testing

Run the test script:
```bash
python test_api.py
```

Or test manually with curl:
```bash
# Test health
curl http://localhost:8000/health

# Test text chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?"}'

# Test image chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Describe this image",
    "image_url": "https://cdn.britannica.com/61/93061-050-99147DCE/Statue-of-Liberty-Island-New-York-Bay.jpg"
  }'
```

## Next Steps: gRPC Migration

This REST API is designed to be migrated to gRPC for SingularityNET integration:

1. **Create `.proto` file** defining the service interface
2. **Generate gRPC files** using `protoc`
3. **Implement gRPC server** with the same business logic
4. **Deploy to VPS** with SNET daemon
5. **Publish on SingularityNET** marketplace

## Error Handling

The API handles various error scenarios:

- **400**: Missing or invalid message
- **401**: Invalid Hugging Face token
- **429**: Rate limit exceeded
- **503**: Hugging Face API unavailable
- **504**: Request timeout

## Notes

- The service is a **wrapper** around Hugging Face API - no model hosting required
- Your VPS only needs to run this lightweight Python service
- Model inference is handled by Hugging Face infrastructure
- Supports both text-only and vision (text + image) requests

## Model Information

**Current Model:** `google/gemma-3-12b-it:featherless-ai`

This model is accessed through:
- Hugging Face's router
- Powered by Featherless.ai infrastructure
- Supports both text and vision inputs

## License

This is a wrapper service for educational purposes.
