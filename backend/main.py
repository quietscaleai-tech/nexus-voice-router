"""
Nexus Voice Router - Enterprise AI Voice Receptionist
FastAPI application for handling inbound Twilio calls and OpenAI-powered responses.

This module implements the core webhook endpoint that receives inbound calls from Twilio,
orchestrates speech-to-text transcription, generates AI responses via OpenAI, and returns
TwiML audio responses for seamless appointment booking interactions.
"""

import os
import logging
from typing import Optional
from datetime import datetime

from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import Response
from pydantic import BaseModel, Field
import uvicorn
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather

from ai_service import AIService
from call_logger import CallLogger

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Nexus Voice Router",
    description="Enterprise-grade AI Voice Receptionist for medical/dental clinic appointment booking",
    version="1.0.0"
)

# Initialize services
ai_service = AIService()
call_logger = CallLogger()

# Twilio client
twilio_account_sid = os.getenv("TWILIO_ACCOUNT_SID")
twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_phone_number = os.getenv("TWILIO_PHONE_NUMBER")

if not all([twilio_account_sid, twilio_auth_token, twilio_phone_number]):
    raise ValueError("Missing required Twilio environment variables")

twilio_client = Client(twilio_account_sid, twilio_auth_token)


class IncomingCallRequest(BaseModel):
    """Model for incoming Twilio webhook data."""
    CallSid: str = Field(..., description="Unique identifier for the call")
    From: str = Field(..., description="Caller's phone number")
    To: str = Field(..., description="Recipient phone number")
    CallStatus: str = Field(..., description="Current call status")
    Direction: str = Field(..., description="Call direction (inbound/outbound)")
    ApiVersion: str = Field(..., description="Twilio API version")


class SpeechRecognitionRequest(BaseModel):
    """Model for speech recognition callback from Twilio."""
    CallSid: str = Field(..., description="Unique identifier for the call")
    SpeechResult: str = Field(..., description="Transcribed speech from caller")
    Confidence: float = Field(..., description="Confidence score of transcription")


@app.on_event("startup")
async def startup_event():
    """Initialize services on application startup."""
    logger.info("Nexus Voice Router starting up...")
    logger.info(f"Twilio account configured: {twilio_account_sid[:8]}...")
    logger.info("AI Service initialized with OpenAI integration")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    logger.info("Nexus Voice Router shutting down...")


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "nexus-voice-router",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/api/v1/voice/incoming")
async def handle_incoming_call(request: Request, background_tasks: BackgroundTasks):
    """
    Main webhook endpoint for inbound Twilio calls.
    
    This endpoint:
    1. Receives inbound call from Twilio
    2. Logs call metadata
    3. Returns TwiML response with Gather to capture caller speech
    4. Initiates speech-to-text transcription
    
    Args:
        request: FastAPI Request object containing Twilio webhook data
        background_tasks: FastAPI background tasks for async logging
    
    Returns:
        Response: TwiML XML response for Twilio
    """
    try:
        # Parse incoming request data
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        caller_phone = form_data.get("From")
        call_status = form_data.get("CallStatus")
        
        logger.info(f"Incoming call received - CallSid: {call_sid}, From: {caller_phone}, Status: {call_status}")
        
        # Log call to database
        background_tasks.add_task(
            call_logger.log_incoming_call,
            call_sid=call_sid,
            caller_phone=caller_phone,
            call_status=call_status,
            timestamp=datetime.utcnow()
        )
        
        # Create TwiML response
        twiml_response = VoiceResponse()
        
        # Add greeting message
        greeting = "Hello! Thank you for calling. Our AI receptionist Sarah is ready to help you schedule an appointment. Please hold while we connect you."
        twiml_response.say(greeting, voice="alice")
        
        # Gather caller speech for up to 10 seconds
        # Timeout after 10 seconds of silence
        gather = Gather(
            num_digits=1,
            action="/api/v1/voice/process-speech",
            method="POST",
            timeout=10,
            speech_timeout="auto",
            max_speech_time=30,
            language="en-US"
        )
        gather.say("Please tell us your name and preferred appointment date and time.", voice="alice")
        twiml_response.append(gather)
        
        # Fallback if no speech detected
        twiml_response.say("We did not receive a response. Please try again.", voice="alice")
        twiml_response.redirect("/api/v1/voice/incoming", method="POST")
        
        logger.info(f"TwiML response prepared for CallSid: {call_sid}")
        
        return Response(content=str(twiml_response), media_type="application/xml")
    
    except Exception as e:
        logger.error(f"Error handling incoming call: {str(e)}", exc_info=True)
        
        # Return error TwiML response
        error_response = VoiceResponse()
        error_response.say("We encountered a technical issue. Please try again later.", voice="alice")
        error_response.hangup()
        
        return Response(content=str(error_response), media_type="application/xml")


@app.post("/api/v1/voice/process-speech")
async def process_speech(request: Request, background_tasks: BackgroundTasks):
    """
    Process transcribed speech from caller and generate AI response.
    
    This endpoint:
    1. Receives transcribed speech from Twilio Gather
    2. Sends transcription to OpenAI for processing
    3. Generates appointment booking response
    4. Returns TwiML with audio response
    5. Logs interaction to database
    
    Args:
        request: FastAPI Request object containing speech data
        background_tasks: FastAPI background tasks for async logging
    
    Returns:
        Response: TwiML XML response with AI-generated audio
    """
    try:
        # Parse request data
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        speech_result = form_data.get("SpeechResult", "")
        confidence = float(form_data.get("Confidence", 0.0))
        
        logger.info(f"Processing speech for CallSid: {call_sid}")
        logger.info(f"Transcription: '{speech_result}' (confidence: {confidence:.2f})")
        
        # Generate AI response
        ai_response = await ai_service.generate_response(
            user_input=speech_result,
            call_sid=call_sid
        )
        
        logger.info(f"AI response generated: {ai_response[:100]}...")
        
        # Log interaction
        background_tasks.add_task(
            call_logger.log_speech_interaction,
            call_sid=call_sid,
            user_speech=speech_result,
            ai_response=ai_response,
            confidence=confidence,
            timestamp=datetime.utcnow()
        )
        
        # Create TwiML response with AI-generated speech
        twiml_response = VoiceResponse()
        twiml_response.say(ai_response, voice="alice")
        
        # Ask for confirmation or additional input
        gather = Gather(
            num_digits=1,
            action="/api/v1/voice/confirm-booking",
            method="POST",
            timeout=5,
            speech_timeout="auto"
        )
        gather.say("Please press 1 to confirm this appointment, or 2 to try again.", voice="alice")
        twiml_response.append(gather)
        
        # Fallback
        twiml_response.say("We did not receive your response. The call will now end.", voice="alice")
        twiml_response.hangup()
        
        return Response(content=str(twiml_response), media_type="application/xml")
    
    except Exception as e:
        logger.error(f"Error processing speech: {str(e)}", exc_info=True)
        
        error_response = VoiceResponse()
        error_response.say("We encountered an error processing your request. Please try again.", voice="alice")
        error_response.hangup()
        
        return Response(content=str(error_response), media_type="application/xml")


@app.post("/api/v1/voice/confirm-booking")
async def confirm_booking(request: Request, background_tasks: BackgroundTasks):
    """
    Handle booking confirmation from caller.
    
    Args:
        request: FastAPI Request object
        background_tasks: FastAPI background tasks
    
    Returns:
        Response: TwiML XML response
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        digits = form_data.get("Digits", "")
        
        logger.info(f"Booking confirmation for CallSid: {call_sid}, Digits: {digits}")
        
        twiml_response = VoiceResponse()
        
        if digits == "1":
            # Booking confirmed
            twiml_response.say("Thank you! Your appointment has been confirmed. You will receive a confirmation email shortly. Goodbye!", voice="alice")
            background_tasks.add_task(
                call_logger.log_booking_confirmed,
                call_sid=call_sid,
                timestamp=datetime.utcnow()
            )
        elif digits == "2":
            # Try again
            twiml_response.say("No problem. Let's try again.", voice="alice")
            twiml_response.redirect("/api/v1/voice/incoming", method="POST")
        else:
            # Invalid input
            twiml_response.say("Invalid selection. The call will now end.", voice="alice")
        
        twiml_response.hangup()
        
        return Response(content=str(twiml_response), media_type="application/xml")
    
    except Exception as e:
        logger.error(f"Error confirming booking: {str(e)}", exc_info=True)
        
        error_response = VoiceResponse()
        error_response.say("We encountered an error. The call will now end.", voice="alice")
        error_response.hangup()
        
        return Response(content=str(error_response), media_type="application/xml")


@app.post("/api/v1/voice/call-status")
async def call_status_callback(request: Request, background_tasks: BackgroundTasks):
    """
    Receive call status updates from Twilio (call ended, etc.).
    
    Args:
        request: FastAPI Request object
        background_tasks: FastAPI background tasks
    
    Returns:
        dict: Acknowledgment response
    """
    try:
        form_data = await request.form()
        call_sid = form_data.get("CallSid")
        call_status = form_data.get("CallStatus")
        call_duration = form_data.get("CallDuration", "0")
        
        logger.info(f"Call status update - CallSid: {call_sid}, Status: {call_status}, Duration: {call_duration}s")
        
        # Log call completion
        background_tasks.add_task(
            call_logger.log_call_completed,
            call_sid=call_sid,
            call_status=call_status,
            duration=int(call_duration),
            timestamp=datetime.utcnow()
        )
        
        return {"status": "received", "call_sid": call_sid}
    
    except Exception as e:
        logger.error(f"Error processing call status: {str(e)}", exc_info=True)
        return {"status": "error", "message": str(e)}


@app.get("/api/v1/calls")
async def get_calls(limit: int = 50, offset: int = 0):
    """
    Retrieve call history for dashboard.
    
    Args:
        limit: Maximum number of calls to return
        offset: Pagination offset
    
    Returns:
        dict: List of calls and metadata
    """
    try:
        calls = call_logger.get_calls(limit=limit, offset=offset)
        total_count = call_logger.get_total_call_count()
        
        return {
            "calls": calls,
            "total": total_count,
            "limit": limit,
            "offset": offset
        }
    except Exception as e:
        logger.error(f"Error retrieving calls: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error retrieving call history")


@app.get("/api/v1/calls/{call_sid}")
async def get_call_details(call_sid: str):
    """
    Retrieve detailed information about a specific call.
    
    Args:
        call_sid: Twilio Call SID
    
    Returns:
        dict: Call details including transcript and booking info
    """
    try:
        call_details = call_logger.get_call_details(call_sid)
        
        if not call_details:
            raise HTTPException(status_code=404, detail="Call not found")
        
        return call_details
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving call details: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Error retrieving call details")


@app.get("/api/v1/system/status")
async def get_system_status():
    """
    Get system health and integration status.
    
    Returns:
        dict: System status including API connectivity
    """
    try:
        twilio_status = "connected"
        openai_status = "connected"
        
        # Test Twilio connection
        try:
            twilio_client.api.accounts.get(twilio_account_sid)
        except Exception as e:
            logger.warning(f"Twilio connection check failed: {str(e)}")
            twilio_status = "disconnected"
        
        # Test OpenAI connection
        try:
            await ai_service.test_connection()
        except Exception as e:
            logger.warning(f"OpenAI connection check failed: {str(e)}")
            openai_status = "disconnected"
        
        return {
            "status": "healthy" if twilio_status == "connected" and openai_status == "connected" else "degraded",
            "integrations": {
                "twilio": twilio_status,
                "openai": openai_status
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error checking system status: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "integrations": {
                "twilio": "unknown",
                "openai": "unknown"
            },
            "timestamp": datetime.utcnow().isoformat()
        }


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
