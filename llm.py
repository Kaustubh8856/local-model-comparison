from dataclasses import dataclass

import ollama

GB = 1e9


@dataclass
class Reply:
    text: str
    seconds: float            # time to read the prompt and write the answer, without loading the model
    tokens: int               # length of the answer
    tokens_per_second: float  # writing speed
    cut_off: bool             # True if the answer hit the length limit


def installed_models():
    return {model.model: model for model in ollama.list().models}


def ask(model, prompt):
    """Send one prompt and return the answer with its speed numbers."""
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        think=False,
        # The same settings for every model. Temperature 0 makes answers repeat (almost) exactly.
        options={"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 600},
        keep_alive="10m",
    )
    # Ollama measures time in nanoseconds
    reading = (response.prompt_eval_duration or 0) / 1e9
    writing = (response.eval_duration or 0) / 1e9
    tokens = response.eval_count or 0
    return Reply(
        text=response.message.content.strip(),
        seconds=round(reading + writing, 2),
        tokens=tokens,
        tokens_per_second=round(tokens / writing, 1) if writing else 0,
        cut_off=response.done_reason == "length",
    )


def unload_all():
    """Free the memory, so that every model starts with an empty graphics card."""
    for model in ollama.ps().models:
        ollama.generate(model=model.model, keep_alive=0)


def memory(model):
    """Return (total GB, GB on the graphics card) for a loaded model."""
    for loaded in ollama.ps().models:
        if loaded.model == model:
            return round(loaded.size / GB, 2), round(loaded.size_vram / GB, 2)
    return 0, 0
