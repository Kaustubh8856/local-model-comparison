"""Give all 15 prompts to every installed model 3 times, and save the answers, speed, memory and scores."""
import sys

from llm import ask, installed_models, memory, unload_all
from models import MODELS
from prompts import PROMPTS
from results import RESULTS, save
from scoring import score

RUNS = 3  # the same prompt can get a slightly different answer, so one run is not enough

installed = installed_models()
models = [name for name in MODELS if name in installed]
for name in MODELS:
    if name not in installed:
        print(f"Skipping {name}: not installed. To add it, run: ollama pull {name}")
if not models:
    sys.exit("None of the models in models.py are installed.")

results = {"models": [], "answers": []}
for name in models:
    print(f"\n=== {name} ===")
    unload_all()
    ask(name, "Say hi.")  # loads the model first, so loading time does not count against prompt 1
    total, on_card = memory(name)
    details = installed[name].details
    results["models"].append({
        "model": name, "parameters": details.parameter_size, "quantization": details.quantization_level,
        "memory_gb": total, "vram_gb": on_card,
    })
    # All 15 prompts, then all 15 again. Asking the same one twice in a row would look
    # too fast, because Ollama remembers the prompt it has just read.
    for run, prompt in [(run, prompt) for run in range(1, RUNS + 1) for prompt in PROMPTS]:
        reply = ask(name, prompt["prompt"])
        points, note = score(prompt, reply.text)
        if reply.cut_off:
            note = f"{note}; answer was cut off".strip("; ")
        results["answers"].append({
            "model": name, "run": run, "kind": prompt["kind"], "prompt": prompt["name"], "score": points, "note": note,
            "seconds": reply.seconds, "tokens": reply.tokens, "tokens_per_second": reply.tokens_per_second,
            "answer": reply.text,
        })
        print(f"run {run}  {prompt['kind']:10} {prompt['name']:15} {points:4.0%}  {reply.seconds:6.2f} s  "
              f"{reply.tokens_per_second:6.1f} tokens/s  {note}", flush=True)
    save(results)  # after every model, so stopping early keeps the finished ones
unload_all()
print(f"\nSaved to {RESULTS} and results.csv next to it.")
