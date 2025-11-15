# #!/usr/bin/env python3

# from src.ChatBotOracle import ChatBotOracle
# from src.RoflUtility import RoflUtility
# import argparse

# def main():
#     """
#     Main method for the Python CLI tool.

#     :return: None
#     """
#     parser = argparse.ArgumentParser(description="A Python CLI tool for compiling, deploying, and interacting with smart contracts.")

#     parser.add_argument(
#         "contract_address",
#         type=str,
#         help="Address of the smart contract to interact with"
#     )

#     parser.add_argument(
#         "--network",
#         help="Chain name to connect to "
#              "(sapphire, sapphire-testnet, sapphire-localnet)",
#         default="sapphire-localnet",
#     )

#     parser.add_argument(
#         "--ollama-address",
#         help="Host running the ollama service",
#         default="http://localhost:11434",
#     )

#     parser.add_argument(
#         "--kms",
#         help="Override ROFL's appd service URL",
#         default="",
#     )

#     parser.add_argument(
#         "--key-id",
#         help="Override the oracle's secret key ID on KMS",
#         default="chatbot-oracle",
#     )

#     parser.add_argument(
#         "--secret",
#         help="Secret key of the oracle account (only for testing)",
#         required=False,
#     )

#     arguments = parser.parse_args()

#     print(f"Starting ChatBot Oracle service. Using contract {arguments.contract_address} on {arguments.network}.")
#     rofl_utility = RoflUtility(arguments.kms)

#     secret = arguments.secret
#     if secret == None:
#         secret = rofl_utility.fetch_key(arguments.key_id)

#     chatBotOracle = ChatBotOracle(arguments.contract_address, arguments.network, arguments.ollama_address, rofl_utility, secret)
#     chatBotOracle.run()

# if __name__ == '__main__':
#     main()



#!/usr/bin/env python3

#!/usr/bin/env python3

#!/usr/bin/env python3

import os
import time
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

from src.ChatBotOracle import ChatBotOracle

# ---------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")

app = FastAPI(title="ChatBot Oracle (Off-Chain)")
bot = ChatBotOracle(OLLAMA_URL)
# ---------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------

@app.post("/generate")
async def generate(request: Request):
    """Receive message from FE, persist convo in memory for 24h, return reply."""
    try:
        data = await request.json()
        thread_id = str(data.get("thread_id", "default"))
        message = data.get("message")
        whoop = data.get("whoop", {})

        if not message:
            return JSONResponse({"error": "Message required"}, status_code=400)

        reply = bot.generate(thread_id, message)
        return JSONResponse({"reply": reply})

    except Exception as e:
        print(f"❌ Error in /generate: {e}")
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/threads")
def list_threads():
    """Returns only thread IDs (no messages)."""
    return {"threads": list(bot.sessions.keys())}


@app.get("/history/{thread_id}")
def history(thread_id: str):
    """Return entire message history for a thread."""
    session = bot.sessions.get(thread_id)
    if not session:
        return {"messages": []}
    return {"messages": session["messages"]}


@app.get("/")
def root():
    return {"status": "ok", "message": "ChatBot Oracle running off-chain"}


# Temporary debugging endpoint (optional)
@app.get("/__routes")
def show_routes():
    return {"routes": [r.path for r in app.routes]}


# ---------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------
if __name__ == "__main__":
    print("🚀 Starting ChatBot Oracle (off-chain)...")
    uvicorn.run(app, host="0.0.0.0", port=8080)

