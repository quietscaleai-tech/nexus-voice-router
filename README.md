# Nexus Voice Router

## Enterprise Inbound Voice Routing Architecture Leveraging LLMs for Seamless Appointment Booking

Nexus Voice Router is an enterprise-grade, production-ready AI Voice Receptionist system designed to handle high-volume inbound calls for medical and dental clinics. The system seamlessly integrates Twilio's voice infrastructure with OpenAI's advanced language models to deliver natural, contextually aware appointment booking interactions.

---

## Overview

The Nexus Voice Router represents a paradigm shift in clinical appointment management, eliminating the need for human receptionists while maintaining the warmth and professionalism that patients expect. The system processes inbound calls in real-time, transcribes patient speech, generates contextually appropriate responses using GPT-4, and manages appointment confirmations with enterprise-grade reliability.

**Key Capabilities:**

The system handles multi-turn conversations with patients, extracting appointment preferences, confirming availability, and recording booking details. All interactions are logged to a persistent database for audit trails, analytics, and compliance requirements. The mobile dashboard provides real-time visibility into system health, call statistics, and AI configuration, enabling clinic administrators to monitor operations and adjust receptionist behavior on demand.

---

## Architecture

### System Components

The Nexus Voice Router comprises three primary layers: the voice ingestion layer (Twilio), the intelligence layer (OpenAI), and the application layer (FastAPI).

**Voice Ingestion Layer (Twilio)**

Twilio handles all inbound call routing, speech-to-text transcription, and TwiML response delivery. When a patient calls the clinic's Twilio-provisioned phone number, the call is immediately routed to the FastAPI webhook endpoint. Twilio's built-in speech recognition captures the patient's voice and returns a transcription with confidence scoring.

**Intelligence Layer (OpenAI)**

The OpenAI API processes transcribed patient speech using GPT-4 with a specialized system prompt that positions the AI as "Sarah," a professional front desk assistant. The system maintains conversation context across multiple turns, allowing the AI to understand appointment preferences, handle clarifications, and confirm booking details. The system prompt is optimized for medical/dental clinic operations, including knowledge of appointment slots, business hours, and common patient concerns.

**Application Layer (FastAPI)**

FastAPI serves as the core orchestration engine, managing webhook endpoints, conversation state, and database persistence. The application is containerized with Docker for deployment to any cloud infrastructure, including AWS, Google Cloud, or Azure. The system is stateless and horizontally scalable, allowing multiple instances to handle peak call volumes.

### Data Flow

1. Patient calls clinic's Twilio number
2. Twilio routes call to FastAPI webhook (`/api/v1/voice/incoming`)
3. FastAPI returns TwiML response with Gather instruction
4. Twilio captures patient speech and sends transcription to `/api/v1/voice/process-speech`
5. FastAPI sends transcription to OpenAI API
6. OpenAI returns AI-generated response
7. FastAPI returns TwiML with AI response audio
8. All interactions logged to SQLite database
9. Mobile dashboard queries API for real-time monitoring

---

## Tech Stack

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Runtime** | Python | 3.11+ | Core application runtime |
| **Framework** | FastAPI | 0.104+ | REST API and webhook handling |
| **Voice** | Twilio SDK | 8.10+ | Inbound call routing and TwiML |
| **AI** | OpenAI API | 1.3+ | GPT-4 language model integration |
| **Database** | SQLite | 3.x | Call logging and persistence |
| **Container** | Docker | Latest | Production deployment |
| **Mobile** | React Native | 0.81+ | Dashboard UI |
| **Mobile Framework** | Expo | 54+ | iOS/Android development |
| **Mobile State** | React Context | Latest | State management |
| **Mobile Styling** | NativeWind | 4.2+ | Tailwind CSS for React Native |

---

## Local Setup

### Prerequisites

Ensure your development environment has the following installed:

- Python 3.11 or later
- Docker and Docker Compose
- Node.js 18+ and pnpm
- Git
- Twilio account with a provisioned phone number
- OpenAI API key with GPT-4 access

### Backend Setup

**Step 1: Clone the Repository**

```bash
git clone https://github.com/quietscaleai-tech/nexus-voice-router.git
cd nexus-voice-router/backend
```

**Step 2: Create Environment File**

Copy the example environment file and populate with your credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your Twilio and OpenAI credentials:

```
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
PORT=8000
ENV=development
```

**Step 3: Install Python Dependencies**

```bash
pip install -r requirements.txt
```

**Step 4: Run the Application**

```bash
python main.py
```

The API will be available at `http://localhost:8000`. Access the interactive API documentation at `http://localhost:8000/docs`.

### Docker Deployment

For production deployment, build and run the containerized application:

```bash
docker-compose up --build
```

The application will start on port 8000 with automatic health checks and restart policies.

### Mobile Dashboard Setup

**Step 1: Install Dependencies**

```bash
cd ..
pnpm install
```

**Step 2: Start Development Server**

```bash
pnpm dev
```

The Metro bundler will start on port 8081. Scan the QR code with Expo Go (iOS/Android) to preview the dashboard.

**Step 3: Configure API Endpoint**

Update the API endpoint in the mobile app to point to your backend:

```typescript
// In app/(tabs)/index.tsx and other screens
const response = await fetch("http://your-backend-url/api/v1/system/status");
```

---

## API Endpoints

### Voice Endpoints

**POST /api/v1/voice/incoming**

Receives inbound calls from Twilio. Returns TwiML response with greeting and Gather instruction.

**Request Headers:**
```
Content-Type: application/x-www-form-urlencoded
```

**Request Body (from Twilio):**
```
CallSid=CA1234567890abcdef1234567890abcdef
From=%2B14155552671
To=%2B14155552671
CallStatus=ringing
```

**Response:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Say voice="alice">Hello! Thank you for calling...</Say>
  <Gather numDigits="1" action="/api/v1/voice/process-speech" timeout="10">
    <Say voice="alice">Please tell us your name...</Say>
  </Gather>
</Response>
```

**POST /api/v1/voice/process-speech**

Processes transcribed speech from caller and returns AI-generated response.

**Request Body:**
```
CallSid=CA1234567890abcdef1234567890abcdef
SpeechResult=I'd like to book an appointment for a cleaning
Confidence=0.95
```

**Response:**
```json
{
  "ai_response": "Great! I can help you schedule a cleaning appointment...",
  "next_action": "confirm_booking"
}
```

### Monitoring Endpoints

**GET /api/v1/system/status**

Returns system health and integration status.

**Response:**
```json
{
  "status": "healthy",
  "integrations": {
    "twilio": "connected",
    "openai": "connected"
  },
  "timestamp": "2026-06-14T03:50:00Z"
}
```

**GET /api/v1/calls**

Retrieves call history with pagination.

**Query Parameters:**
- `limit` (default: 50) - Maximum number of calls to return
- `offset` (default: 0) - Pagination offset

**Response:**
```json
{
  "calls": [
    {
      "call_sid": "CA1234567890abcdef1234567890abcdef",
      "caller_phone": "+14155552671",
      "call_status": "completed",
      "duration": 180,
      "booking_confirmed": true,
      "created_at": "2026-06-14T03:45:00Z"
    }
  ],
  "total": 1250,
  "limit": 50,
  "offset": 0
}
```

**GET /api/v1/calls/{call_sid}**

Retrieves detailed information about a specific call.

**Response:**
```json
{
  "call_sid": "CA1234567890abcdef1234567890abcdef",
  "caller_phone": "+14155552671",
  "call_status": "completed",
  "duration": 180,
  "transcript": "User: Hi, I'd like to book an appointment...",
  "booking_confirmed": true,
  "interactions": [
    {
      "user_speech": "I'd like to book an appointment",
      "ai_response": "Great! I can help you...",
      "confidence": 0.95,
      "created_at": "2026-06-14T03:45:30Z"
    }
  ],
  "booking": {
    "patient_name": "John Doe",
    "appointment_date": "2026-06-20",
    "appointment_time": "14:00",
    "appointment_reason": "Cleaning"
  }
}
```

---

## Configuration

### AI Personality Customization

The system prompt that defines Sarah's behavior is located in `backend/ai_service.py`. Modify the `SYSTEM_PROMPT` constant to customize the receptionist's tone, knowledge, and behavior:

```python
SYSTEM_PROMPT = """You are Sarah, a professional and empathetic front desk assistant...
Your Core Responsibilities:
1. Greet callers warmly and professionally
2. Understand their appointment needs...
"""
```

### Business Hours Configuration

Update appointment availability in the system prompt:

```python
SYSTEM_PROMPT = """...
Available Appointment Slots:
- Morning slots: 9:00 AM, 9:30 AM, 10:00 AM...
- Afternoon slots: 1:00 PM, 1:30 PM, 2:00 PM...
"""
```

### Twilio Webhook Configuration

Configure Twilio to route inbound calls to your FastAPI endpoint:

1. Log in to Twilio Console
2. Navigate to Phone Numbers → Manage Numbers
3. Select your clinic's phone number
4. Under "Incoming Calls," set the webhook URL to: `https://your-domain.com/api/v1/voice/incoming`
5. Set method to `HTTP POST`
6. Save changes

---

## Monitoring and Observability

### Health Checks

The system includes built-in health checks for Docker deployments:

```bash
curl http://localhost:8000/health
```

Response indicates system readiness and integration status.

### Logging

All events are logged to the console and SQLite database:

- Inbound call received
- Speech transcription with confidence scores
- AI response generation
- Booking confirmations
- API errors and exceptions

Adjust logging level via environment variable:

```bash
LOG_LEVEL=DEBUG
```

### Database Queries

Access call statistics and history directly from SQLite:

```bash
sqlite3 calls.db
SELECT COUNT(*) FROM calls WHERE booking_confirmed = 1;
SELECT * FROM calls ORDER BY created_at DESC LIMIT 10;
```

---

## Deployment

### AWS Deployment

Deploy the containerized application to AWS ECS:

```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t nexus-voice-router .
docker tag nexus-voice-router:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/nexus-voice-router:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/nexus-voice-router:latest
```

### Google Cloud Deployment

Deploy to Cloud Run:

```bash
gcloud builds submit --tag gcr.io/<project-id>/nexus-voice-router
gcloud run deploy nexus-voice-router --image gcr.io/<project-id>/nexus-voice-router --platform managed --region us-central1
```

### Azure Deployment

Deploy to Azure Container Instances:

```bash
az acr build --registry <registry-name> --image nexus-voice-router:latest .
az container create --resource-group <group> --name nexus-voice-router --image <registry>.azurecr.io/nexus-voice-router:latest --ports 8000
```

---

## Troubleshooting

### Twilio Connection Issues

If the system reports "Twilio disconnected," verify:

1. `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` are correct
2. Twilio account has sufficient credits
3. Phone number is active and verified
4. Webhook URL is publicly accessible and configured in Twilio Console

### OpenAI API Errors

If the system reports "OpenAI disconnected," check:

1. `OPENAI_API_KEY` is valid and has GPT-4 access
2. API key has not exceeded rate limits
3. Account has sufficient credits
4. Network connectivity to `api.openai.com`

### Call Transcription Issues

If speech recognition is failing:

1. Verify caller audio quality
2. Check `Confidence` score in logs (should be > 0.7)
3. Adjust `speech_timeout` in TwiML Gather instruction
4. Test with different callers or phone lines

---

## Security Considerations

**API Key Management**

Store all API keys in environment variables, never in code or version control. Use `.env` files locally and secure secret management in production (AWS Secrets Manager, Google Secret Manager, etc.).

**Database Security**

The SQLite database contains sensitive call transcripts and patient information. Ensure proper file permissions and encryption at rest in production.

**Webhook Validation**

Validate all incoming requests from Twilio by verifying the `X-Twilio-Signature` header. This is handled automatically by the Twilio SDK.

**Rate Limiting**

Implement rate limiting on API endpoints to prevent abuse:

```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/voice/incoming")
@limiter.limit("100/minute")
async def handle_incoming_call(request: Request):
    ...
```

---

## Performance Optimization

### Concurrency

The FastAPI application uses async/await for non-blocking I/O. Increase worker processes for production:

```bash
uvicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Database Indexing

Call queries are optimized with indexes on `call_sid`, `created_at`, and `caller_phone`. For high-volume deployments, consider migrating to PostgreSQL:

```bash
pip install psycopg2-binary
```

### Caching

Cache system status and statistics to reduce database queries:

```python
from functools import lru_cache

@lru_cache(maxsize=1)
async def get_system_status():
    ...
```

---

## Contributing

Contributions are welcome. Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License. See the LICENSE file for details.

---

## Support

For issues, questions, or feature requests, please open an issue on GitHub or contact the development team at support@quietscaleai.tech.

---

## Roadmap

**Upcoming Features:**

- Multi-language support (Spanish, French, Mandarin)
- Advanced appointment conflict detection
- Integration with EHR systems (Epic, Cerner)
- SMS confirmation delivery
- Call recording and quality assurance
- Advanced analytics and reporting dashboard
- Sentiment analysis for patient satisfaction
- Custom AI model fine-tuning

---

**Built with precision for enterprise healthcare operations.**
