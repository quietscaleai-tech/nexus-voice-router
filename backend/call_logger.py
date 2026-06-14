"""
Call Logger Module
Handles persistent storage and retrieval of call records and interactions.

This module manages the call database, storing call metadata, transcriptions,
AI responses, and booking confirmations for audit and analytics purposes.
"""

import logging
import json
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import sqlite3
import os

logger = logging.getLogger(__name__)


@dataclass
class CallRecord:
    """Data class representing a call record."""
    call_sid: str
    caller_phone: str
    call_status: str
    duration: int
    transcript: str
    ai_response: str
    booking_confirmed: bool
    created_at: str
    updated_at: str


class CallLogger:
    """Manages call logging and retrieval."""
    
    def __init__(self, db_path: str = "calls.db"):
        self.db_path = db_path
        self._initialize_database()
        logger.info(f"CallLogger initialized with database: {db_path}")
    
    def _initialize_database(self):
        """Initialize SQLite database with required tables."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create calls table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS calls (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_sid TEXT UNIQUE NOT NULL,
                    caller_phone TEXT NOT NULL,
                    call_status TEXT NOT NULL,
                    duration INTEGER DEFAULT 0,
                    transcript TEXT,
                    ai_response TEXT,
                    booking_confirmed BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL
                )
            """)
            
            # Create interactions table for multi-turn conversations
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS interactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_sid TEXT NOT NULL,
                    user_speech TEXT,
                    ai_response TEXT,
                    confidence REAL,
                    turn_number INTEGER,
                    created_at TIMESTAMP NOT NULL,
                    FOREIGN KEY (call_sid) REFERENCES calls(call_sid)
                )
            """)
            
            # Create booking details table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_sid TEXT NOT NULL,
                    patient_name TEXT,
                    appointment_date TEXT,
                    appointment_time TEXT,
                    appointment_reason TEXT,
                    confirmation_sent BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP NOT NULL,
                    FOREIGN KEY (call_sid) REFERENCES calls(call_sid)
                )
            """)
            
            # Create indexes for faster queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_call_sid ON calls(call_sid)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_at ON calls(created_at)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_caller_phone ON calls(caller_phone)
            """)
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
        
        except sqlite3.Error as e:
            logger.error(f"Database initialization error: {str(e)}", exc_info=True)
            raise
    
    def log_incoming_call(self, call_sid: str, caller_phone: str, call_status: str, 
                         timestamp: datetime) -> bool:
        """
        Log an incoming call.
        
        Args:
            call_sid: Twilio Call SID
            caller_phone: Caller's phone number
            call_status: Call status from Twilio
            timestamp: Call timestamp
        
        Returns:
            bool: True if logged successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO calls (call_sid, caller_phone, call_status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (call_sid, caller_phone, call_status, timestamp.isoformat(), timestamp.isoformat()))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Logged incoming call: CallSid={call_sid}, Phone={caller_phone}")
            return True
        
        except sqlite3.IntegrityError:
            logger.warning(f"Call already logged: CallSid={call_sid}")
            return False
        except sqlite3.Error as e:
            logger.error(f"Error logging incoming call: {str(e)}", exc_info=True)
            return False
    
    def log_speech_interaction(self, call_sid: str, user_speech: str, ai_response: str,
                              confidence: float, timestamp: datetime) -> bool:
        """
        Log a speech interaction (turn in conversation).
        
        Args:
            call_sid: Twilio Call SID
            user_speech: Transcribed user speech
            ai_response: AI-generated response
            confidence: Transcription confidence score
            timestamp: Interaction timestamp
        
        Returns:
            bool: True if logged successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get turn number
            cursor.execute("""
                SELECT COUNT(*) FROM interactions WHERE call_sid = ?
            """, (call_sid,))
            turn_number = cursor.fetchone()[0] + 1
            
            # Log interaction
            cursor.execute("""
                INSERT INTO interactions (call_sid, user_speech, ai_response, confidence, turn_number, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (call_sid, user_speech, ai_response, confidence, turn_number, timestamp.isoformat()))
            
            # Update call record
            cursor.execute("""
                UPDATE calls SET transcript = COALESCE(transcript, '') || ? || '\n\nAI: ' || ?, updated_at = ?
                WHERE call_sid = ?
            """, (f"User (Turn {turn_number}): {user_speech}", ai_response, timestamp.isoformat(), call_sid))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Logged interaction for CallSid: {call_sid}, Turn: {turn_number}")
            return True
        
        except sqlite3.Error as e:
            logger.error(f"Error logging speech interaction: {str(e)}", exc_info=True)
            return False
    
    def log_booking_confirmed(self, call_sid: str, timestamp: datetime) -> bool:
        """
        Log booking confirmation.
        
        Args:
            call_sid: Twilio Call SID
            timestamp: Confirmation timestamp
        
        Returns:
            bool: True if logged successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE calls SET booking_confirmed = 1, updated_at = ?
                WHERE call_sid = ?
            """, (timestamp.isoformat(), call_sid))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Logged booking confirmation for CallSid: {call_sid}")
            return True
        
        except sqlite3.Error as e:
            logger.error(f"Error logging booking confirmation: {str(e)}", exc_info=True)
            return False
    
    def log_call_completed(self, call_sid: str, call_status: str, duration: int,
                          timestamp: datetime) -> bool:
        """
        Log call completion.
        
        Args:
            call_sid: Twilio Call SID
            call_status: Final call status
            duration: Call duration in seconds
            timestamp: Completion timestamp
        
        Returns:
            bool: True if logged successfully
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE calls SET call_status = ?, duration = ?, updated_at = ?
                WHERE call_sid = ?
            """, (call_status, duration, timestamp.isoformat(), call_sid))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Logged call completion for CallSid: {call_sid}, Duration: {duration}s")
            return True
        
        except sqlite3.Error as e:
            logger.error(f"Error logging call completion: {str(e)}", exc_info=True)
            return False
    
    def get_calls(self, limit: int = 50, offset: int = 0) -> List[Dict]:
        """
        Retrieve call history.
        
        Args:
            limit: Maximum number of calls to return
            offset: Pagination offset
        
        Returns:
            list: List of call records
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT call_sid, caller_phone, call_status, duration, booking_confirmed, created_at
                FROM calls
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            """, (limit, offset))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        
        except sqlite3.Error as e:
            logger.error(f"Error retrieving calls: {str(e)}", exc_info=True)
            return []
    
    def get_call_details(self, call_sid: str) -> Optional[Dict]:
        """
        Retrieve detailed information about a specific call.
        
        Args:
            call_sid: Twilio Call SID
        
        Returns:
            dict: Call details or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get call record
            cursor.execute("""
                SELECT * FROM calls WHERE call_sid = ?
            """, (call_sid,))
            
            call_row = cursor.fetchone()
            if not call_row:
                conn.close()
                return None
            
            call_data = dict(call_row)
            
            # Get interactions
            cursor.execute("""
                SELECT user_speech, ai_response, confidence, created_at
                FROM interactions
                WHERE call_sid = ?
                ORDER BY turn_number ASC
            """, (call_sid,))
            
            interactions = [dict(row) for row in cursor.fetchall()]
            call_data["interactions"] = interactions
            
            # Get booking details if exists
            cursor.execute("""
                SELECT patient_name, appointment_date, appointment_time, appointment_reason
                FROM bookings
                WHERE call_sid = ?
                LIMIT 1
            """, (call_sid,))
            
            booking_row = cursor.fetchone()
            if booking_row:
                call_data["booking"] = dict(booking_row)
            
            conn.close()
            
            return call_data
        
        except sqlite3.Error as e:
            logger.error(f"Error retrieving call details: {str(e)}", exc_info=True)
            return None
    
    def get_total_call_count(self) -> int:
        """
        Get total number of calls in database.
        
        Returns:
            int: Total call count
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM calls")
            count = cursor.fetchone()[0]
            
            conn.close()
            
            return count
        
        except sqlite3.Error as e:
            logger.error(f"Error getting call count: {str(e)}", exc_info=True)
            return 0
    
    def get_booking_statistics(self) -> Dict[str, int]:
        """
        Get booking statistics.
        
        Returns:
            dict: Statistics including total calls, successful bookings, etc.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total calls
            cursor.execute("SELECT COUNT(*) FROM calls")
            total_calls = cursor.fetchone()[0]
            
            # Successful bookings
            cursor.execute("SELECT COUNT(*) FROM calls WHERE booking_confirmed = 1")
            successful_bookings = cursor.fetchone()[0]
            
            # Calls today
            cursor.execute("""
                SELECT COUNT(*) FROM calls
                WHERE DATE(created_at) = DATE('now')
            """)
            calls_today = cursor.fetchone()[0]
            
            # Bookings today
            cursor.execute("""
                SELECT COUNT(*) FROM calls
                WHERE booking_confirmed = 1 AND DATE(created_at) = DATE('now')
            """)
            bookings_today = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                "total_calls": total_calls,
                "successful_bookings": successful_bookings,
                "booking_rate": round((successful_bookings / total_calls * 100) if total_calls > 0 else 0, 2),
                "calls_today": calls_today,
                "bookings_today": bookings_today
            }
        
        except sqlite3.Error as e:
            logger.error(f"Error getting booking statistics: {str(e)}", exc_info=True)
            return {}
