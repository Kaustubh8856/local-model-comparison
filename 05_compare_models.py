"""Put the saved results side by side, and write a report with every answer."""
from prompts import PROMPTS
from results import OUTPUT, average, load, table

results = load()
models = results["models"]
names = [model["model"] for model in models]
answers = {}  # (model, prompt) -> one answer for each run
for a in results["answers"]:
    answers.setdefault((a["model"], a["prompt"]), []).append(a)

overview = []
for model in models:
    mine = [a for a in results["answers"] if a["model"] == model["model"]]
    tokens, writing = sum(a["tokens"] for a in mine), sum(a["tokens"] / a["tokens_per_second"] for a in mine if a["tokens_per_second"])
    on_card = f"{model['vram_gb'] / model['memory_gb']:.0%}" if model["memory_gb"] else "-"
    overview.append([
        model["model"], model["quantization"], f"{average(a['score'] for a in mine):.0%}",
        f"{average(a['seconds'] for a in mine):.2f} s", f"{tokens / writing if writing else 0:.0f}",
        f"{model['memory_gb']:.2f} GB", f"{model['vram_gb']:.2f} GB", on_card,
    ])
overview = table(["Model", "Quantization", "Quality", "Avg. latency", "Tokens/s", "Memory", "VRAM", "On graphics card"], overview)

kinds = list(dict.fromkeys(prompt["kind"] for prompt in PROMPTS))
by_kind = table(["Kind", *names], [
    [kind, *(f"{average(a['score'] for a in results['answers'] if a['model'] == name and a['kind'] == kind):.0%}" for name in names)]
    for kind in kinds
])
by_prompt = table(["Prompt", *names], [
    [prompt["name"], *(f"{average(a['score'] for a in runs):.0%} in {average(a['seconds'] for a in runs):.2f} s"
                       if (runs := answers.get((name, prompt["name"]))) else "-" for name in names)]
    for prompt in PROMPTS
])

summary = f"## Overview\n\n{overview}\n\n## Quality per kind of task\n\n{by_kind}\n\n## Every prompt\n\n{by_prompt}\n"
print(summary)

report = ["# Model comparison\n", summary, "## All answers\n"]
for prompt in PROMPTS:
    report.append(f"### {prompt['kind']}: {prompt['name']}\n\n~~~text\n{prompt['prompt']}\n~~~\n")
    for name in names:
        # Show an answer once if several runs gave the same one
        for answer in {a["answer"]: a for a in answers.get((name, prompt["name"]), [])}.values():
            note = f" ({answer['note']})" if answer["note"] else ""
            report.append(f"**{name}**: {answer['score']:.0%}{note}\n\n~~~text\n{answer['answer']}\n~~~\n")
path = OUTPUT / "report.md"
path.write_text("\n".join(report), encoding="utf-8")
print(f"Every answer side by side: {path}")
