"""Ask one model one question, and see where each speed number comes from."""
import sys

import ollama

from llm import ask, memory

model = sys.argv[1] if len(sys.argv) > 1 else "qwen3:1.7b"
prompt = "Explain in two sentences why the sky is blue."

try:
    reply = ask(model, prompt)
except ollama.ResponseError as error:
    sys.exit(f"Ollama says: {error.error}")
total, on_card = memory(model)

print(f"{model} says:\n{reply.text}\n")
print(f"Latency:       {reply.seconds} s (reading the prompt + writing the answer)")
print(f"Answer length: {reply.tokens} tokens (a token is a short piece of text, often one word)")
print(f"Speed:         {reply.tokens_per_second} tokens per second")
print(f"Memory:        {total} GB, of which {on_card} GB is on the graphics card (VRAM)")
if on_card < total:
    print("               The rest is in normal RAM and runs on the processor, which is slower.")
