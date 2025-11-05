#!/usr/bin/python
# -*- coding:utf-8 -*-
"""
Standalone script to generate Google Calendar API token on a host machine with browser access.
Run this on your desktop/laptop, then copy the generated calendar_token.json to your Raspberry Pi.
"""

import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Calendar API scope
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

def generate_calendar_token():
    """Generate calendar token using browser-based OAuth flow"""
    
    credentials_file = 'credentials.json'
    token_file = 'calendar_token.json'
    
    # Check if credentials file exists
    if not os.path.exists(credentials_file):
        print(f"❌ Error: {credentials_file} not found!")
        print("\nPlease:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing one")
        print("3. Enable the Google Calendar API")
        print("4. Create credentials (OAuth 2.0 Client IDs for Desktop Application)")
        print("5. Download the credentials file as 'credentials.json'")
        print("6. Place 'credentials.json' in the same directory as this script")
        return False
    
    print("🔑 Starting Google Calendar authentication...")
    print("=" * 60)
    
    creds = None
    
    # Check if token file already exists
    if os.path.exists(token_file):
        print(f"📁 Found existing {token_file}")
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)
        
        # Check if credentials are valid
        if creds and creds.valid:
            print("✅ Existing credentials are valid!")
            
            # Test the credentials
            try:
                service = build('calendar', 'v3', credentials=creds)
                
                # Get the user's primary calendar to test access
                calendar = service.calendars().get(calendarId='primary').execute()
                print(f"✅ Successfully connected to calendar: {calendar.get('summary', 'Primary Calendar')}")
                
                # Get a few upcoming events to verify read access
                events_result = service.events().list(
                    calendarId='primary',
                    maxResults=3,
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()
                
                events = events_result.get('items', [])
                print(f"✅ Found {len(events)} upcoming events (showing read access works)")
                
                print(f"\n🎉 Token file '{token_file}' is ready!")
                print(f"📋 Copy '{token_file}' to your Raspberry Pi calpanel directory")
                return True
                
            except Exception as e:
                print(f"⚠️  Token exists but failed validation: {e}")
                print("🔄 Will regenerate token...")
                creds = None
    
    # If no valid credentials, start OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 Refreshing expired token...")
            try:
                creds.refresh(Request())
                print("✅ Token refreshed successfully!")
            except Exception as e:
                print(f"❌ Failed to refresh token: {e}")
                print("🔄 Starting new authentication flow...")
                creds = None
        
        if not creds:
            print("🌐 Starting browser-based authentication...")
            print("📝 A browser window will open for Google authentication")
            print("🔐 Please sign in and authorize calendar access")
            
            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_file, SCOPES)
            
            # Run local server with browser
            creds = flow.run_local_server(port=0)
            print("✅ Authentication completed!")
        
        # Save the credentials for next run
        with open(token_file, 'w') as token:
            token.write(creds.to_json())
        print(f"💾 Saved credentials to '{token_file}'")
    
    # Test the final credentials
    try:
        print("\n🧪 Testing calendar access...")
        service = build('calendar', 'v3', credentials=creds)
        
        # Get calendar info
        calendar = service.calendars().get(calendarId='primary').execute()
        print(f"📅 Connected to calendar: {calendar.get('summary', 'Primary Calendar')}")
        
        # Get upcoming events
        from datetime import datetime
        now = datetime.utcnow().isoformat() + 'Z'
        
        events_result = service.events().list(
            calendarId='primary',
            timeMin=now,
            maxResults=5,
            singleEvents=True,
            orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        print(f"📋 Found {len(events)} upcoming events:")
        
        for event in events[:3]:  # Show first 3
            start = event['start'].get('dateTime', event['start'].get('date'))
            title = event.get('summary', 'No Title')
            print(f"   • {title} ({start})")
        
        if len(events) > 3:
            print(f"   ... and {len(events) - 3} more")
        
        print(f"\n🎉 SUCCESS! Calendar token generated successfully!")
        print(f"📄 Token file: {os.path.abspath(token_file)}")
        print(f"📁 File size: {os.path.getsize(token_file)} bytes")
        
        print(f"\n📋 Next steps:")
        print(f"1. Copy '{token_file}' to your Raspberry Pi calpanel directory")
        print(f"2. Run 'python calendar_display.py' on your Raspberry Pi")
        print(f"3. The app should now work without browser authentication!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing calendar access: {e}")
        return False

def main():
    """Main function"""
    print("🗓️  Google Calendar Token Generator")
    print("=" * 60)
    print("This script generates a calendar_token.json file for your Raspberry Pi")
    print("calendar display application.")
    print("")
    
    # Check if we're in the right directory
    if not os.path.exists('credentials.json'):
        print("📂 Current directory:", os.getcwd())
        print("📁 Files in current directory:")
        for file in sorted(os.listdir('.')):
            print(f"   {file}")
        print("")
    
    success = generate_calendar_token()
    
    if success:
        print("\n✅ Token generation completed successfully!")
    else:
        print("\n❌ Token generation failed!")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())