#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Google Calendar API integration for fetching upcoming meetings
"""
import os
import json
import pickle
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import pytz

# If modifying these scopes, delete the token file.
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

class CalendarAPI:
    def __init__(self, credentials_file='credentials.json', token_file='calendar_token.json'):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        
    def authenticate(self):
        """Authenticate with Google Calendar API"""
        creds = None
        
        # The file token.json stores the user's access and refresh tokens.
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
            
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Error refreshing token: {e}")
                    # Delete the token file and re-authenticate
                    if os.path.exists(self.token_file):
                        os.remove(self.token_file)
                    return self.authenticate()
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                # Use console flow for headless systems (like Raspberry Pi)
                try:
                    creds = flow.run_local_server(port=0, open_browser=False)
                except Exception as e:
                    print("Local server failed, trying console flow...")
                    creds = flow.run_console()
                
            # Save the credentials for the next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
                
        self.service = build('calendar', 'v3', credentials=creds)
        return True
        
    def get_next_meetings(self, max_results=5):
        """Get the next upcoming meetings from the primary calendar"""
        if not self.service:
            if not self.authenticate():
                return None
                
        # Get current time in UTC
        now = datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time
        
        # Get events for the next 7 days
        end_time = (datetime.utcnow() + timedelta(days=7)).isoformat() + 'Z'
        
        try:
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end_time,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            meetings = []
            for event in events:
                meeting = self._parse_event(event)
                if meeting:
                    meetings.append(meeting)
                    
            return meetings
            
        except Exception as e:
            print(f"Error fetching calendar events: {e}")
            return None
            
    def _parse_event(self, event):
        """Parse a calendar event into a simplified meeting object"""
        try:
            # Get event title
            title = event.get('summary', 'No Title')
            
            # Get start time
            start = event['start'].get('dateTime', event['start'].get('date'))
            if 'T' in start:  # datetime
                start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
            else:  # date only (all-day event)
                start_dt = datetime.fromisoformat(start + 'T00:00:00+00:00')
                
            # Get end time
            end = event['end'].get('dateTime', event['end'].get('date'))
            if 'T' in end:  # datetime
                end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
            else:  # date only (all-day event)
                end_dt = datetime.fromisoformat(end + 'T23:59:59+00:00')
                
            # Get location if available
            location = event.get('location', '')
            
            # Get description if available
            description = event.get('description', '')
            
            # Check if it's an all-day event
            is_all_day = 'date' in event['start']
            
            return {
                'title': title,
                'start': start_dt,
                'end': end_dt,
                'location': location,
                'description': description,
                'is_all_day': is_all_day,
                'status': event.get('status', 'confirmed')
            }
            
        except Exception as e:
            print(f"Error parsing event: {e}")
            return None
            
    def format_meeting_for_display(self, meeting, timezone='America/New_York'):
        """Format a meeting for display on the e-paper screen"""
        try:
            # Convert to local timezone
            local_tz = pytz.timezone(timezone)
            
            if meeting['is_all_day']:
                time_str = "All Day"
                date_str = meeting['start'].astimezone(local_tz).strftime("%a, %b %d")
            else:
                local_start = meeting['start'].astimezone(local_tz)
                local_end = meeting['end'].astimezone(local_tz)
                
                # Format time
                start_time = local_start.strftime("%I:%M %p").lstrip('0')
                end_time = local_end.strftime("%I:%M %p").lstrip('0')
                time_str = f"{start_time} - {end_time}"
                
                # Format date
                date_str = local_start.strftime("%a, %b %d")
                
            # Truncate title if too long
            title = meeting['title'][:40] + "..." if len(meeting['title']) > 40 else meeting['title']
            
            # Truncate location if too long
            location = meeting['location'][:30] + "..." if len(meeting['location']) > 30 else meeting['location']
            
            return {
                'title': title,
                'date': date_str,
                'time': time_str,
                'location': location,
                'status': meeting['status']
            }
            
        except Exception as e:
            print(f"Error formatting meeting: {e}")
            return None