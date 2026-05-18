import os
from ollama import Client

client = Client(
    host="https://ollama.com",
    headers={
        "Authorization": "Bearer " + os.environ.get("OLLAMA_DEEPSEEK_KEY")
    }
)

messages = [
    {
        "role": "user",
        "content": "Como usar python para gerar um Hello World"
    }
]

for part in client.chat("minimax-m2.5:cloud", messages=messages, stream=True):
    print(part["message"]["content"], end="", flush=True)
