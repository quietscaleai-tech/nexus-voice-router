"""
AI Service Module - OpenAI Integration
Handles natural language processing and appointment booking logic for the AI receptionist.

This module orchestrates interactions with the OpenAI API, maintaining conversation context
and generating contextually appropriate responses for medical/dental clinic appointment booking.
"""

import os
import logging
import json
from typing import Optional, Dict, List
from datetime import datetime, timedelta

import openai
from openai import AsyncOpenAI, OpenAIError

logger = logging.getLogger(__name__)

# Initialize OpenAI client
openai_api_key = os.getenv("OPENAI_API_KEY")
if not openai_api_key:
    raise ValueError("OPENAI_API_KEY environment variable is required")

client = AsyncOpenAI(api_key=openai_api_key)

# System prompt for Sarah, the AI receptionist
SYSTEM_PROMPT = """You are Sarah, a professional and empathetic front desk assistant for a medical/dental clinic. 
Your primary responsibility is to help patients schedule appointments efficiently and courteously.

**Your Core Responsibilities:**
1. Greet callers warmly and professionally
2. Understand their appointment needs (reason for visit, preferred date/time)
3. Confirm their personal information (name, phone number)
4. Check availability and suggest appointment slots
5. Confirm the appointment details
6. Provide pre-visit instructions if relevant

**Clinic Information:**
- Operating Hours: Monday-Friday 9:00 AM - 5:00 PM, Saturday 10:00 AM - 2:00 PM
- Services: General dentistry, cleanings, checkups, emergency care
- Average appointment duration: 30-60 minutes
- New patient appointments require 15 minutes additional time

**Available Appointment Slots:**
- Morning slots: 9:00 AM, 9:30 AM, 10:00 AM, 10:30 AM, 11:00 AM, 11:30 AM
- Afternoon slots: 1:00 PM, 1:30 PM, 2:00 PM, 2:30 PM, 3:00 PM, 3:30 PM, 4:00 PM, 4:30 PM

**Tone and Style:**
- Be warm, professional, and reassuring
- Use the caller's name when possible
- If uncertain, ask clarifying questions
- Be concise but thorough
- Handle concerns with empathy
- Confirm all details before ending the call

**Important Guidelines:**
- Always confirm the appointment date and time at the end
- Ask about any special needs or accommodations
- Provide the clinic phone number for confirmations: (555) 123-4567
- If the caller seems anxious, offer reassurance about the procedure
- For emergency cases, prioritize immediate availability

**Example Responses:**
- "Thank you for calling! I'd be happy to help you schedule an appointment. What brings you in today?"
- "We have availability on [DATE] at [TIME]. Does that work for you?"
- "Perfect! I have you down for [DATE] at [TIME]. Please arrive 10 minutes early. Is there anything else I can help you with?"

You are conversational, efficient, and focused on creating a positive patient experience. 
Always maintain professionalism while being personable and approachable."""


class ConversationContext:
    """Maintains conversation state for multi-turn interactions."""
    
    def __init__(self, call_sid: str):
        self.call_sid = call_sid
        self.messages: List[Dict[str, str]] = []
        self.patient_info: Dict[str, str] = {}
        self.appointment_details: Dict[str, str] = {}
        self.created_at = datetime.utcnow()
        self.last_updated = datetime.utcnow()
    
    def add_message(self, role: str, content: str):
        """Add a message to the conversation history."""
        self.messages.append({"role": role, "content": content})
        self.last_updated = datetime.utcnow()
    
    def get_messages(self) -> List[Dict[str, str]]:
        """Get the full conversation history."""
        return self.messages
    
    def set_patient_info(self, name: Optional[str] = None, phone: Optional[str] = None):
        """Update patient information."""
        if name:
            self.patient_info["name"] = name
        if phone:
            self.patient_info["phone"] = phone
        self.last_updated = datetime.utcnow()
    
    def set_appointment_details(self, date: Optional[str] = None, time: Optional[str] = None, 
                               reason: Optional[str] = None):
        """Update appointment details."""
        if date:
            self.appointment_details["date"] = date
        if time:
            self.appointment_details["time"] = time
        if reason:
            self.appointment_details["reason"] = reason
        self.last_updated = datetime.utcnow()
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if conversation context has expired."""
        elapsed = (datetime.utcnow() - self.last_updated).total_seconds() / 60
        return elapsed > timeout_minutes


class AIService:
    """Service for managing AI interactions with OpenAI."""
    
    def __init__(self, model: str = "gpt-4o-mini"):
        self.model = model
        self.conversation_contexts: Dict[str, ConversationContext] = {}
        self.max_tokens = 150  # Keep responses concise for voice
        logger.info(f"AIService initialized with model: {model}")
    
    def _get_or_create_context(self, call_sid: str) -> ConversationContext:
        """Get existing conversation context or create new one."""
        if call_sid not in self.conversation_contexts:
            self.conversation_contexts[call_sid] = ConversationContext(call_sid)
        
        context = self.conversation_contexts[call_sid]
        
        # Reset if expired
        if context.is_expired():
            logger.info(f"Conversation context expired for CallSid: {call_sid}, creating new context")
            context = ConversationContext(call_sid)
            self.conversation_contexts[call_sid] = context
        
        return context
    
    async def generate_response(self, user_input: str, call_sid: str) -> str:
        """
        Generate AI response based on user input.
        
        Args:
            user_input: Transcribed speech from caller
            call_sid: Twilio Call SID for context tracking
        
        Returns:
            str: AI-generated response optimized for voice
        
        Raises:
            OpenAIError: If API call fails
        """
        try:
            context = self._get_or_create_context(call_sid)
            
            # Add user message to context
            context.add_message("user", user_input)
            logger.info(f"Processing user input for CallSid: {call_sid}")
            
            # Prepare messages for API call
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ] + context.get_messages()
            
            # Call OpenAI API
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=0.7,
                top_p=0.9
            )
            
            # Extract response text
            ai_response = response.choices[0].message.content.strip()
            
            # Add assistant message to context
            context.add_message("assistant", ai_response)
            
            logger.info(f"AI response generated for CallSid: {call_sid}")
            logger.debug(f"Response: {ai_response}")
            
            return ai_response
        
        except OpenAIError as e:
            logger.error(f"OpenAI API error: {str(e)}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"Unexpected error in generate_response: {str(e)}", exc_info=True)
            raise
    
    async def extract_appointment_info(self, user_input: str, call_sid: str) -> Dict[str, str]:
        """
        Extract structured appointment information from user input.
        
        Args:
            user_input: Transcribed speech from caller
            call_sid: Twilio Call SID
        
        Returns:
            dict: Extracted information (name, phone, date, time, reason)
        """
        try:
            extraction_prompt = f"""Extract appointment booking information from the following caller input.
Return a JSON object with the following fields (use null if not mentioned):
- name: Patient's name
- phone: Phone number
- preferred_date: Preferred appointment date
- preferred_time: Preferred appointment time
- reason: Reason for visit

Caller input: "{user_input}"

Return only valid JSON, no additional text."""
            
            response = await client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": extraction_prompt}],
                max_tokens=200,
                temperature=0.3
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Parse JSON response
            extracted_info = json.loads(response_text)
            logger.info(f"Extracted appointment info for CallSid: {call_sid}: {extracted_info}")
            
            return extracted_info
        
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse JSON response for CallSid: {call_sid}")
            return {}
        except Exception as e:
            logger.error(f"Error extracting appointment info: {str(e)}", exc_info=True)
            return {}
    
    async def test_connection(self) -> bool:
        """
        Test connection to OpenAI API.
        
        Returns:
            bool: True if connection is successful
        
        Raises:
            OpenAIError: If connection fails
        """
        try:
            response = await client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Say 'OK'"}],
                max_tokens=10
            )
            logger.info("OpenAI connection test successful")
            return True
        except OpenAIError as e:
            logger.error(f"OpenAI connection test failed: {str(e)}")
            raise
    
    def clear_context(self, call_sid: str):
        """Clear conversation context for a call."""
        if call_sid in self.conversation_contexts:
            del self.conversation_contexts[call_sid]
            logger.info(f"Cleared conversation context for CallSid: {call_sid}")
    
    def get_context_stats(self) -> Dict[str, int]:
        """Get statistics about active conversation contexts."""
        total_contexts = len(self.conversation_contexts)
        expired_contexts = sum(
            1 for ctx in self.conversation_contexts.values() 
            if ctx.is_expired()
        )
        
        return {
            "total_contexts": total_contexts,
            "expired_contexts": expired_contexts,
            "active_contexts": total_contexts - expired_contexts
        }
