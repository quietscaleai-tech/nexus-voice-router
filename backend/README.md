# Nexus Voice Router - Backend API

## Production-Ready FastAPI Application for AI Voice Reception

This directory contains the enterprise-grade backend infrastructure for the Nexus Voice Router system. The FastAPI application handles Twilio webhook integration, OpenAI API orchestration, and persistent call logging.

---

## Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file with credentials
cp .env.example .env
# Edit .env with your Twilio and OpenAI keys

# Run development server
python main.py
```

The API will be available at `http://localhost:8000`.

### Docker Deployment

```bash
# Build image
docker build -t nexus-voice-router .

# Run container
docker run -p 8000:8000 \
  -e TWILIO_ACCOUNT_SID=your_sid \
  -e TWILIO_AUTH_TOKEN=your_token \
  -e TWILIO_PHONE_NUMBER=your_number \
  -e OPENAI_API_KEY=your_key \
  nexus-voice-router
```

### Docker Compose

```bash
# Start all services
docker-compose up --build

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `TWILIO_ACCOUNT_SID` | Yes | Twilio account identifier |
| `TWILIO_AUTH_TOKEN` | Yes | Twilio authentication token |
| `TWILIO_PHONE_NUMBER` | Yes | Clinic phone number (e.g., +1234567890) |
| `OPENAI_API_KEY` | Yes | OpenAI API key with GPT-4 access |
| `PORT` | No | Server port (default: 8000) |
| `ENV` | No | Environment (development/production) |
| `LOG_LEVEL` | No | Logging level (DEBUG/INFO/WARNING/ERROR) |
| `WEBHOOK_BASE_URL` | No | Base URL for webhooks (for ngrok testing) |

---

## API Endpoints

### Health & Status

**GET /health**
- Returns system health status
- No authentication required
- Response: `{"status": "healthy", "service": "nexus-voice-router", "timestamp": "..."}`

**GET /api/v1/system/status**
- Returns integration status (Twilio, OpenAI)
- Response: `{"status": "healthy", "integrations": {...}}`

### Voice Endpoints

**POST /api/v1/voice/incoming**
- Webhook for inbound Twilio calls
- Receives call metadata and returns TwiML
- Called by Twilio when patient calls clinic number

**POST /api/v1/voice/process-speech**
- Processes transcribed speech from caller
- Generates AI response via OpenAI
- Returns TwiML with audio response

**POST /api/v1/voice/confirm-booking**
- Handles booking confirmation (DTMF input)
- Logs booking to database

**POST /api/v1/voice/call-status**
- Receives call completion status from Twilio
- Logs final call duration and status

### Call History

**GET /api/v1/calls?limit=50&offset=0**
- Retrieves paginated call history
- Query parameters: `limit` (max 100), `offset`
- Returns array of call records

**GET /api/v1/calls/{call_sid}**
- Retrieves detailed information for a specific call
- Includes transcript, interactions, and booking details

---

## Database Schema

The system uses SQLite with three main tables:

**calls**
```sql
CREATE TABLE calls (
  id INTEGER PRIMARY KEY,
  call_sid TEXT UNIQUE NOT NULL,
  caller_phone TEXT NOT NULL,
  call_status TEXT NOT NULL,
  duration INTEGER DEFAULT 0,
  transcript TEXT,
  ai_response TEXT,
  booking_confirmed BOOLEAN DEFAULT 0,
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL
);
```

**interactions**
```sql
CREATE TABLE interactions (
  id INTEGER PRIMARY KEY,
  call_sid TEXT NOT NULL,
  user_speech TEXT,
  ai_response TEXT,
  confidence REAL,
  turn_number INTEGER,
  created_at TIMESTAMP NOT NULL,
  FOREIGN KEY (call_sid) REFERENCES calls(call_sid)
);
```

**bookings**
```sql
CREATE TABLE bookings (
  id INTEGER PRIMARY KEY,
  call_sid TEXT NOT NULL,
  patient_name TEXT,
  appointment_date TEXT,
  appointment_time TEXT,
  appointment_reason TEXT,
  confirmation_sent BOOLEAN DEFAULT 0,
  created_at TIMESTAMP NOT NULL,
  FOREIGN KEY (call_sid) REFERENCES calls(call_sid)
);
```

---

## Module Reference

### main.py

Core FastAPI application with webhook endpoints and request handling.

**Key Functions:**
- `handle_incoming_call()` - Receives inbound calls from Twilio
- `process_speech()` - Processes transcribed speech and generates AI response
- `confirm_booking()` - Handles booking confirmation
- `get_calls()` - Retrieves call history for dashboard
- `get_system_status()` - Returns integration health status

### ai_service.py

OpenAI integration and conversation management.

**Key Classes:**
- `ConversationContext` - Maintains multi-turn conversation state
- `AIService` - Orchestrates OpenAI API calls and response generation

**Key Methods:**
- `generate_response()` - Generates AI response based on user input
- `extract_appointment_info()` - Extracts structured booking info from speech
- `test_connection()` - Validates OpenAI API connectivity

### call_logger.py

Persistent storage and retrieval of call records.

**Key Classes:**
- `CallLogger` - Manages SQLite database operations

**Key Methods:**
- `log_incoming_call()` - Records inbound call
- `log_speech_interaction()` - Records conversation turn
- `log_booking_confirmed()` - Records booking confirmation
- `get_calls()` - Retrieves call history
- `get_call_details()` - Retrieves full call transcript

---

## Configuration

### Twilio Setup

1. Create Twilio account at https://www.twilio.com
2. Purchase a phone number for your clinic
3. In Twilio Console, navigate to Phone Numbers → Manage Numbers
4. Select your clinic number
5. Under "Incoming Calls," set webhook URL:
   - URL: `https://your-domain.com/api/v1/voice/incoming`
   - Method: `HTTP POST`
6. Save changes

### OpenAI Setup

1. Create OpenAI account at https://platform.openai.com
2. Generate API key in account settings
3. Ensure account has GPT-4 access
4. Add key to `.env` file

### Local Testing with ngrok

For testing locally without deploying:

```bash
# Install ngrok
brew install ngrok  # macOS
# or download from https://ngrok.com

# Start ngrok tunnel
ngrok http 8000

# Copy forwarding URL (e.g., https://abc123.ngrok.io)

# Update Twilio webhook URL to:
# https://abc123.ngrok.io/api/v1/voice/incoming

# Start backend server
python main.py
```

---

## Logging

The application logs to console with configurable levels:

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

**Log Levels:**
- `DEBUG` - Detailed diagnostic information
- `INFO` - General informational messages
- `WARNING` - Warning messages for potential issues
- `ERROR` - Error messages for failures

**Example Log Output:**
```
2026-06-14 03:50:00,123 - __main__ - INFO - Incoming call received - CallSid: CA1234567890abcdef1234567890abcdef, From: +14155552671, Status: ringing
2026-06-14 03:50:05,456 - ai_service - INFO - Processing user input for CallSid: CA1234567890abcdef1234567890abcdef
2026-06-14 03:50:08,789 - ai_service - INFO - AI response generated for CallSid: CA1234567890abcdef1234567890abcdef
```

---

## Performance Tuning

### Concurrency

For production, increase worker processes:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Database Optimization

For high-volume deployments (>1000 calls/day), consider:

1. Migrate to PostgreSQL for better concurrency
2. Add connection pooling with `psycopg2-pool`
3. Implement read replicas for analytics queries
4. Archive old call records to separate storage

### Caching

Implement caching for frequently accessed data:

```python
from functools import lru_cache
import time

@lru_cache(maxsize=1)
def get_system_status():
    # Cache for 30 seconds
    return {...}
```

---

## Error Handling

The application implements comprehensive error handling:

**Twilio Errors**
- Invalid credentials → HTTP 401
- Rate limiting → HTTP 429
- Service unavailable → HTTP 503

**OpenAI Errors**
- Invalid API key → HTTP 401
- Rate limit exceeded → HTTP 429
- Model not available → HTTP 503

**Application Errors**
- Missing required fields → HTTP 400
- Call not found → HTTP 404
- Database error → HTTP 500

All errors return JSON responses with descriptive messages.

---

## Testing

### Unit Tests

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=. tests/
```

### Integration Tests

```bash
# Test Twilio webhook
curl -X POST http://localhost:8000/api/v1/voice/incoming \
  -d "CallSid=CA123&From=%2B14155552671&To=%2B14155552671&CallStatus=ringing"

# Test system status
curl http://localhost:8000/api/v1/system/status

# Test call history
curl http://localhost:8000/api/v1/calls?limit=10
```

---

## Monitoring

### Health Checks

Configure health checks in Docker:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 5s
```

### Metrics

Export metrics for monitoring systems:

```bash
# Prometheus metrics (optional)
pip install prometheus-client
```

### Alerting

Set up alerts for:
- API response time > 5 seconds
- Error rate > 1%
- Twilio connection failures
- OpenAI API rate limiting

---

## Troubleshooting

### "Connection refused" error

**Cause:** Backend server not running or wrong port

**Solution:**
```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill existing process if needed
kill -9 <PID>

# Restart server
python main.py
```

### "Invalid Twilio credentials" error

**Cause:** Incorrect `TWILIO_ACCOUNT_SID` or `TWILIO_AUTH_TOKEN`

**Solution:**
1. Verify credentials in Twilio Console
2. Check `.env` file for typos
3. Ensure no extra whitespace in credentials
4. Restart server after updating

### "OpenAI API rate limit exceeded"

**Cause:** Too many API calls in short time period

**Solution:**
1. Implement exponential backoff retry logic
2. Upgrade OpenAI account tier
3. Cache responses when possible
4. Reduce concurrent calls

### "Twilio webhook not being called"

**Cause:** Webhook URL not configured or unreachable

**Solution:**
1. Verify webhook URL in Twilio Console
2. Ensure URL is publicly accessible
3. Check firewall/security group rules
4. Test with curl: `curl https://your-domain.com/api/v1/voice/incoming`

---

## Security Best Practices

1. **Never commit secrets** - Use `.env` files and environment variables
2. **Validate webhook signatures** - Verify `X-Twilio-Signature` header
3. **Use HTTPS** - All webhook URLs must use HTTPS in production
4. **Rate limiting** - Implement rate limiting on all endpoints
5. **Database encryption** - Encrypt sensitive data at rest
6. **Access control** - Restrict API access to authorized clients
7. **Audit logging** - Log all API calls and data access

---

## Support

For issues or questions, contact: support@quietscaleai.tech

---

**Enterprise-grade voice reception infrastructure for healthcare.**
