# Quick Start Guide - Plutus REST API Wrapper

## What We Built

A Flask REST API that wraps the Plutus model (via Hugging Face API). This is your **starting point** before migrating to gRPC for SingularityNET.

## Files Created

```
plutus-snet-service/
├── app.py              ← Main Flask REST server
├── requirements.txt    ← Python dependencies
├── .env               ← Your HF token (already configured)
├── test_api.py        ← Testing script
└── README.md          ← Full documentation
```

## Quick Start

### 1. Install Dependencies
```bash
cd plutus-snet-service
pip install -r requirements.txt
```

### 2. Start the Server
```bash
python app.py
```

You should see:
```
Starting Plutus AI Service on http://0.0.0.0:8000
Using model: google/gemma-3-12b-it:featherless-ai
```

### 3. Test It
Open a new terminal and run:
```bash
python test_api.py
```

Or test with curl:
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is AI?"}'
```

## What This Does

```
Your Request → Flask Server → Hugging Face API → Model Response
                    ↓
            (wraps external API)
            (no model hosting needed!)
```

## Key Features

✅ **Text chat** - Send text messages to the model
✅ **Vision support** - Send images with text (optional)
✅ **Error handling** - Handles API errors gracefully
✅ **Token tracking** - Reports token usage
✅ **Health check** - `/health` endpoint for monitoring

## Example Requests

### Text Only
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Explain quantum computing in simple terms"}'
```

### With Image
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is in this image?",
    "image_url": "https://example.com/image.jpg"
  }'
```

## Next Steps: Proto & gRPC Migration

Once you verify this REST API works, we'll:

1. ✅ Create `.proto` file (define the service contract)
2. ✅ Generate gRPC files (`chat_pb2.py` and `chat_pb2_grpc.py`)
3. ✅ Build gRPC server (migrate Flask logic to gRPC)
4. ✅ Build gRPC client (for local testing)
5. ✅ Deploy to VPS
6. ✅ Configure SNET daemon
7. ✅ Publish to SingularityNET

## Important Notes

- **No GPU needed** - You're calling Hugging Face API
- **No model hosting** - Model runs on HF infrastructure
- **Lightweight VPS** - Just needs Python + internet
- **Your token is already configured** in `.env` file

## Testing Checklist

Before moving to gRPC, verify:
- [ ] Flask server starts successfully
- [ ] Health check returns 200 OK
- [ ] Text chat returns valid responses
- [ ] Image chat works (if using vision model)
- [ ] Error handling works (try invalid requests)

## Ready to Proceed?

Once you've tested this REST API and confirmed it works, let me know and we'll start the **Proto + gRPC migration process**!

---

**Current Status:** ✅ REST API Wrapper Complete
**Next:** Create `.proto` file and generate gRPC code
