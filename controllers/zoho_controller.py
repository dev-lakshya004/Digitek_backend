from fastapi import FastAPI
import httpx
from utils.getAccessToken import fetchAccessToken
from fastapi.responses import JSONResponse
import time

import os

from dotenv import load_dotenv

load_dotenv()

app = FastAPI()


access_token_cache = {
    "token": None,
    "expires_at": 0,
}


@app.get("/fetch-tickets/")
async def fetch_tickets(email: str):
    try:
        if not email:
            return JSONResponse(
                content={
                    "error": "No email provided",
                    "message:": "Failed to fetch tickets",
                },
                status_code=400,
            )

        url = f"https://desk.zoho.in/api/v1/contacts/search?email={email}"

        access_token = access_token_cache["token"]
        if access_token_cache is None or access_token_cache["expires_at"] < int(
            time.time()
        ):
            access_token = await fetchAccessToken()
            access_token_cache["token"] = access_token
            access_token_cache["expires_at"] = int(time.time()) + 3600

        org_id = os.environ.get("ZOHO_ORG_ID")

        # print("Access Token", access_token)
        # print("Org ID", org_id)

        headers = {
            "authorization": f"Zoho-oauthtoken {access_token}",
            "orgId": org_id,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)

        if response.status_code >= 400:
            return JSONResponse(
                content={
                    "error": response.text,
                    "message:": "Failed to fetch Contact",
                },
                status_code=response.status_code,
            )

        data = response.json()

        if data["data"] is None:
            return JSONResponse(
                content={
                    "error": "No Contact found",
                    "message:": "Failed to fetch contact",
                },
                status_code=404,
            )

        contact = data["data"][0]

        contact_id = contact["id"]

        if contact_id is None:
            return JSONResponse(
                content={
                    "error": "Contact Id Not found",
                    "message:": "Failed to fetch Contact Id",
                },
                status_code=400,
            )

        url = f"https://desk.zoho.in/api/v1/contacts/{contact_id}/tickets"

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)

        if response.status_code >= 400:
            return JSONResponse(
                content={
                    "error": response.text,
                    "message:": "Failed to fetch tickets",
                },
                status_code=response.status_code,
            )

        data = response.json()

        return JSONResponse(
            content={
                "data": data["data"],
                "message": "Tickets fetched successfully",
            },
            status_code=200,
        )

    except Exception as e:
        print(e)
        return JSONResponse(
            content={
                "error": str(e),
                "message:": "Failed to fetch tickets",
            },
            status_code=500,
        )


@app.get("/ticket-details/")
async def ticket_details(ticket_id: str):
    try:
        url = f"https://desk.zoho.in/api/v1/tickets/{ticket_id}"

        access_token = access_token_cache["token"]
        if access_token_cache is None or access_token_cache["expires_at"] < int(
            time.time()
        ):
            access_token = await fetchAccessToken()
            access_token_cache["token"] = access_token
            access_token_cache["expires_at"] = int(time.time()) + 3600

        org_id = os.environ.get("ZOHO_ORG_ID")

        headers = {
            "authorization": f"Zoho-oauthtoken {access_token}",
            "orgId": org_id,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)

        if response.status_code >= 400:
            return JSONResponse(
                content={
                    "error": response.text,
                    "message:": "Failed to fetch tickets",
                },
                status_code=response.status_code,
            )

        data = response.json()

        # print("Data", data)

        return JSONResponse(
            content={
                "data": data,
                "message": "Tickets fetched successfully",
            },
            status_code=200,
        )

    except Exception as e:
        print(e)
        return JSONResponse(
            content={
                "error": str(e),
                "message:": "Failed to fetch tickets",
            },
            status_code=500,
        )
