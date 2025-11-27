import os
import base64
import httpx
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

ZOOM_CLIENT_ID = os.getenv("ZOOM_CLIENT_ID")
ZOOM_CLIENT_SECRET = os.getenv("ZOOM_CLIENT_SECRET")
ZOOM_ACCOUNT_ID = os.getenv("ZOOM_ACCOUNT_ID")

# ---------------------- Get Access Token ----------------------
async def get_zoom_access_token() -> str:
    """
    Obtain a Zoom access token using account-level credentials.
    """
    url = f"https://zoom.us/oauth/token?grant_type=account_credentials&account_id={ZOOM_ACCOUNT_ID}"
    credentials = f"{ZOOM_CLIENT_ID}:{ZOOM_CLIENT_SECRET}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded_credentials}",
        "Content-Type": "application/x-www-form-urlencoded"
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(url, headers=headers)

    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        raise Exception(f"Access token failed: {response.text}")

# ---------------------- Create Zoom Meeting ----------------------
async def create_zoom_meeting(topic: str, start_time: datetime, duration: int = 30) -> dict:
    if not start_time:
        raise Exception("Zoom meeting creation failed: start_time is missing. Please check your slot data.")

    token = await get_zoom_access_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    formatted_start = start_time.strftime("%Y-%m-%dT%H:%M:%SZ")

    payload = {
        "topic": topic,
        "type": 2,
        "start_time": formatted_start,
        "duration": duration,
        "timezone": "UTC",
        "settings": {
            "join_before_host": True,
            "waiting_room": False
        }
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            "https://api.zoom.us/v2/users/me/meetings",
            headers=headers,
            json=payload
        )

    if response.status_code == 201:
        return response.json()
    else:
        raise Exception(f"Meeting creation failed: {response.text}")