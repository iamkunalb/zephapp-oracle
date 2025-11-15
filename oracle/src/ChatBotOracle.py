# import asyncio
# import cbor2
# import codecs

# from ollama import Client, ChatResponse

# from .ContractUtility import ContractUtility
# from .RoflUtility import RoflUtility


# class ChatBotOracle:
#     def __init__(self,
#                  contract_address: str,
#                  network_name: str,
#                  ollama_address: str,
#                  rofl_utility: RoflUtility,
#                  secret: str):
#         contract_utility = ContractUtility(network_name, secret)
#         abi, bytecode = ContractUtility.get_contract('ChatBot')

#         self.rofl_utility = rofl_utility
#         self.ollama_address = ollama_address
#         self.contract = contract_utility.w3.eth.contract(address=contract_address, abi=abi)
#         self.w3 = contract_utility.w3

#     def set_oracle_address(self):
#         contract_addr = self.contract.functions.oracle().call(block_identifier="latest")
#         if  contract_addr != self.w3.eth.default_account:
#             print(f"Contract oracle {contract_addr} does not match our address {self.w3.eth.default_account}, updating...",)
#             tx_params = self.contract.functions.setOracle(self.w3.eth.default_account).build_transaction({'gasPrice': self.w3.eth.gas_price})
#             call_result_hex = self.rofl_utility.submit_tx(tx_params)
#             call_result = cbor2.loads(codecs.decode(call_result_hex, "hex"))
#             if 'ok' in call_result:
#                 print(f"Successfully updated oracle address.")
#             else:
#                 print(f"Failed to update oracle address: {call_result}")
#         else:
#             print(f"Contract oracle {contract_addr} matches our address {self.w3.eth.default_account}")

#     async def log_loop(self, poll_interval):
#         print(f"Listening for prompts...", flush=True)
#         while True:
#             logs = self.contract.events.PromptSubmitted().get_logs(from_block=self.w3.eth.block_number)
#             for log in logs:
#                 submitter = log.args.sender
#                 print(f"New prompt submitted by {submitter}")
#                 prompts = self.retrieve_prompts(submitter)
#                 print(f"Got prompts from {submitter}")
#                 answers = self.retrieve_answers(submitter)
#                 print(f"Got answers from {submitter}")
#                 if len(answers)>0 and answers[-1][0] == len(prompts)-1: # check promptId
#                     print(f"Last prompt already answered, skipping")
#                     break
#                 print(f"Asking chat bot", flush=True)
#                 answer = self.ask_chat_bot(prompts)
#                 print(f"Storing chat bot answer for {submitter}", flush=True)
#                 self.submit_answer(answer, len(prompts)-1, submitter)
#             await asyncio.sleep(poll_interval)

#     def run(self) -> None:
#         self.set_oracle_address()

#         # Subscribe to PromptSubmitted event
#         # Create a new event loop first
#         loop = asyncio.new_event_loop()
#         asyncio.set_event_loop(loop)
#         try:
#             loop.run_until_complete(
#                 asyncio.gather(self.log_loop(2)))
#         finally:
#             loop.close()

#     def retrieve_prompts(self,
#                          address: str) -> list[str]:
#         try:
#             prompts = self.contract.functions.getPrompts(address).call()
#             return prompts
#         except Exception as e:
#             print(f"Error retrieving prompts: {e}")
#             return []

#     def retrieve_answers(self,
#                          address: str) -> list[(int, str)]:
#         try:
#             answers = self.contract.functions.getAnswers(address).call()
#             return answers
#         except Exception as e:
#             print(f"Error retrieving answers: {e}")
#             return []


#     def ask_chat_bot(self, prompts: list[str]) -> str:
#         try:
#             messages = []
#             for prompt in prompts:
#                 messages.append({
#                     'role': 'user',
#                     'content': prompt
#                 })
#             client = Client(
#                 host=self.ollama_address,
#             )
#             response: ChatResponse = client.chat(model='deepseek-r1:1.5b', messages=messages)
#             return response['message']['content']
#         except Exception as e:
#             print(f"Error calling Ollama API: {e}")
#             return "Error generating response"

#     def submit_answer(self, answer: str, prompt_id: int, address: str):
#         # Set a message
#         tx_hash = self.contract.functions.submitAnswer(answer, prompt_id, address).transact({'gasPrice': self.w3.eth.gas_price, 'gas': max(3000000, 1500*len(answer))})
#         tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
#         print(f"Submitted answer. Transaction hash: {tx_receipt.transactionHash.hex()}")



# WORKING VERSION BELOW:

# from ollama import Client
# import time

# class ChatBotOracle:
#     """
#     In-memory chat sessions w/ TTL expiry.
#     No disk writes. Total privacy.
#     """

#     SESSION_TTL = 24 * 60 * 60  # 24 hours in seconds

#     def __init__(self, ollama_address: str):
#         self.ollama_address = ollama_address
#         self.client = Client(host=ollama_address)
#         self.sessions = {}  # { thread_id: { "messages": [...], "last_used": timestamp } }

#     def _cleanup(self):
#         """Remove sessions older than TTL."""
#         now = time.time()
#         expired = [s for s, data in self.sessions.items()
#                    if now - data["last_used"] > self.SESSION_TTL]

#         for thread_id in expired:
#             print(f"🧹 Session expired: {thread_id}")
#             del self.sessions[thread_id]

#     def generate(self, thread_id: str, message: str) -> str:
#         """Generate LLM reply, keep convo for 24 hours, no disk storage."""

#         # Cleanup expired sessions before continuing
#         self._cleanup()

#         if thread_id not in self.sessions:
#             self.sessions[thread_id] = {"messages": [], "last_used": time.time()}

#         self.sessions[thread_id]["messages"].append({
#             "role": "user",
#             "content": message
#         })

#         response = self.client.chat(
#             model="deepseek-r1:1.5b",
#             messages=self.sessions[thread_id]["messages"]
#         )
#         reply = response["message"]["content"]

#         self.sessions[thread_id]["messages"].append({
#             "role": "assistant",
#             "content": reply
#         })

#         self.sessions[thread_id]["last_used"] = time.time()

#         print(f"💬 [{thread_id}] {message} → {reply[:60]}...")
#         return reply


# TESTING CONTEXT
from ollama import Client
import time

class ChatBotOracle:
    """
    In-memory chat sessions w/ TTL expiry.
    No disk writes. Total privacy.
    """

    SESSION_TTL = 24 * 60 * 60  # 24 hours in seconds

    def __init__(self, ollama_address: str):
        self.ollama_address = ollama_address
        self.client = Client(host=ollama_address)
        self.sessions = {}  # { thread_id: { "messages": [...], "last_used": timestamp } }
        
        # A function you pass in that returns current WHOOP data

    def _cleanup(self):
        """Remove sessions older than TTL."""
        now = time.time()
        expired = [s for s, data in self.sessions.items()
                   if now - data["last_used"] > self.SESSION_TTL]

        for thread_id in expired:
            print(f"🧹 Session expired: {thread_id}")
            del self.sessions[thread_id]

    def generate(self, thread_id: str, message: str) -> str:
        """Generate a Zeph-style reply with only persona + short memory."""
        
        self._cleanup()

        # Create session if new
        if thread_id not in self.sessions:
            self.sessions[thread_id] = {"messages": [], "last_used": time.time()}

        # ===== Persona (only added once per thread) =====
        if not any(m["role"] == "system" for m in self.sessions[thread_id]["messages"]):
            self.sessions[thread_id]["messages"].insert(0, {
                "role": "system",
                "content": (
                    "You are Zeph, a calm, warm, grounded zen therapist. "
                    "You speak in short 1–2 sentence replies. "
                    "You ask gentle reflective questions that deepen emotional awareness. "
                    "Your tone is soft, minimalistic, compassionate, and present."
                )
            })

        # ===== User message =====
        self.sessions[thread_id]["messages"].append({
            "role": "user",
            "content": message
        })

        # ===== Call DeepSeek =====
        response = self.client.chat(
            model="deepseek-r1:1.5b",
            messages=self.sessions[thread_id]["messages"],
            options={
                "temperature": 0.3,
                "num_predict": 60,
                "stop": ["</think>"]    # important for R1
            }
        )

        reply = response.get("message", {}).get("content", "").strip()

        # Fallback if model returns empty
        if not reply:
            reply = "I'm here with you. Tell me what's moving inside."

        # ===== Save assistant message =====
        self.sessions[thread_id]["messages"].append({
            "role": "assistant",
            "content": reply
        })

        # Update last used
        self.sessions[thread_id]["last_used"] = time.time()

        # ===== Keep ONLY last 6 messages (prevent slowdowns) =====
        self.sessions[thread_id]["messages"] = self.sessions[thread_id]["messages"][-1:]

        print(f"💬 [{thread_id}] {message} → {reply[:60]}...")
        return reply



