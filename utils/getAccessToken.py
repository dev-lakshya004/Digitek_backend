import httpx
import os

from dotenv import load_dotenv

load_dotenv()


async def fetchAccessToken():
    try:
        url = "https://accounts.zoho.in/oauth/v2/token"

        data = {
            "client_id": os.environ.get("ZOHO_CLIENT_ID"),
            "client_secret": os.environ.get("ZOHO_CLIENT_SECRET"),
            "grant_type": "refresh_token",
            "refresh_token": os.environ.get("ZOHO_REFRESH_TOKEN"),
        }

        headers = {"content-type": "application/x-www-form-urlencoded"}

        async with httpx.AsyncClient() as client:
            response = await client.post(url, data=data, headers=headers)
            # print(response.json())
            return response.json()["access_token"]
    except Exception as e:
        print(e)
        return None
