# Nexus Voice Router - Mobile Dashboard Design

## Overview
The mobile dashboard provides real-time monitoring and management of the AI Voice Receptionist system. It displays call logs, system status, and configuration controls for medical/dental clinic appointment booking operations.

## Screen List

### 1. **Home / Dashboard Screen**
   - **Purpose**: Real-time system overview and call activity
   - **Key Content**:
     - System status indicator (Online/Offline/Error)
     - Call statistics card (Today's calls, successful bookings, missed calls)
     - Active call display (if call in progress)
     - Recent calls list (last 5-10 calls with timestamp, caller, outcome)
     - Quick action buttons: View all calls, Settings

### 2. **Call Logs Screen**
   - **Purpose**: Detailed history of all inbound calls
   - **Key Content**:
     - Filterable list of calls (date range, status filters)
     - Call card: timestamp, caller phone, duration, booking status, AI response summary
     - Search by phone number
     - Tap to view full call details (transcript, AI response, booking details)

### 3. **Call Details Screen**
   - **Purpose**: Deep dive into a single call
   - **Key Content**:
     - Call metadata (date, time, duration, phone number)
     - Transcribed conversation (caller speech → AI response)
     - Booking information (appointment date/time if booked)
     - Call quality metrics (duration, completion status)
     - Action buttons: Resend confirmation, Mark as reviewed

### 4. **System Status Screen**
   - **Purpose**: Monitor backend health and integrations
   - **Key Content**:
     - Twilio API status (connected/disconnected)
     - OpenAI API status (connected/disconnected)
     - System uptime
     - Active call queue
     - Error logs (last 10 errors)
     - Manual system restart button

### 5. **Settings Screen**
   - **Purpose**: Configure AI receptionist behavior
   - **Key Content**:
     - AI personality settings (name, greeting message)
     - Business hours configuration (open/close times)
     - Appointment slot availability
     - Clinic information (name, address, phone)
     - Notification preferences
     - API key management (view/refresh)

## Primary Content and Functionality

### Dashboard Screen
- **Content**: System health, call count, booking success rate
- **Functionality**: 
  - Tap call card → navigate to Call Details
  - Pull-to-refresh → fetch latest data
  - Tap "View all calls" → navigate to Call Logs

### Call Logs Screen
- **Content**: Scrollable list of calls with status badges
- **Functionality**:
  - Tap call → navigate to Call Details
  - Swipe filters (date range, status)
  - Search bar for phone number lookup
  - Load more on scroll

### Call Details Screen
- **Content**: Full transcript, booking info, metadata
- **Functionality**:
  - Copy transcript to clipboard
  - Share call summary
  - Mark as reviewed (toggle)
  - Back button → Call Logs

### System Status Screen
- **Content**: Integration health, error logs
- **Functionality**:
  - Tap integration card → view detailed status
  - Scroll through error logs
  - Tap "Restart" → confirm and restart backend

### Settings Screen
- **Content**: Forms for clinic info, AI personality, hours
- **Functionality**:
  - Text input for clinic name, greeting, etc.
  - Time picker for business hours
  - Save button → persist to backend
  - Notification toggle switches

## Key User Flows

### Flow 1: Monitor Call Activity
1. User opens app → Dashboard loads
2. Dashboard displays system status (green = online)
3. User sees call count: "12 calls today, 8 bookings"
4. User taps "View all calls" → Call Logs screen
5. User scrolls through recent calls
6. User taps a call card → Call Details screen
7. User reviews transcript and booking info
8. User taps back → returns to Call Logs

### Flow 2: Configure AI Receptionist
1. User opens app → Dashboard
2. User taps Settings (tab or button)
3. Settings screen loads
4. User edits "AI Name" field: "Sarah" → "Jessica"
5. User edits "Greeting Message"
6. User sets business hours: 9 AM - 5 PM
7. User taps "Save" → confirmation toast
8. Settings persist to backend

### Flow 3: Troubleshoot System Issue
1. User opens app → Dashboard
2. User sees red status indicator: "Offline"
3. User taps status card → System Status screen
4. User sees "Twilio API: Connected" but "OpenAI API: Error"
5. User scrolls to error logs, sees "OpenAI rate limit exceeded"
6. User taps "Restart System" → confirmation dialog
7. User confirms → backend restarts
8. User sees success toast, status returns to green

## Color Choices

| Element | Color | Usage |
|---------|-------|-------|
| Primary | `#0a7ea4` (Teal) | Buttons, active states, key metrics |
| Success | `#22C55E` (Green) | Online status, successful bookings |
| Warning | `#F59E0B` (Amber) | Degraded service, warnings |
| Error | `#EF4444` (Red) | Offline status, API errors |
| Background | `#ffffff` (Light) / `#151718` (Dark) | Screen background |
| Surface | `#f5f5f5` (Light) / `#1e2022` (Dark) | Cards, input fields |
| Text | `#11181C` (Light) / `#ECEDEE` (Dark) | Primary text |
| Muted | `#687076` (Light) / `#9BA1A6` (Dark) | Secondary text, timestamps |

## Typography

- **Headings**: Bold, 24-28px (screen titles)
- **Subheadings**: Semibold, 16-18px (card titles)
- **Body**: Regular, 14-16px (call logs, descriptions)
- **Captions**: Regular, 12-13px (timestamps, secondary info)

## Navigation Structure

```
Tab Bar (Bottom):
├── Home (Dashboard)
├── Calls (Call Logs)
├── Status (System Status)
└── Settings

Modal Flows:
├── Call Details (from Call Logs)
└── Error Details (from System Status)
```

## Responsive Design

- **Portrait orientation**: Primary layout (9:16 aspect ratio)
- **One-handed usage**: All interactive elements within thumb reach
- **Safe area**: Content respects notch and home indicator
- **List scrolling**: FlatList for performance with 100+ calls
