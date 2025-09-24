from fastapi import FastAPI
from controllers.zoho_controller import app as zoho_app
import uvicorn

app = FastAPI()

app.mount("/digitek/", zoho_app, name="zoho_app")


def main():
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
