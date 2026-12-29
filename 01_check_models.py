"""Show which models are installed, and how big and how quantized they are."""
from llm import GB, installed_models
from models import MODELS
from results import table

installed = installed_models()
rows, missing = [], []
for name in MODELS:
    if name in installed:
        model = installed[name]
        rows.append([name, model.details.parameter_size, model.details.quantization_level, f"{model.size / GB:.2f} GB"])
    else:
        rows.append([name, "-", "-", "not installed"])
        missing.append(name)

print(table(["Model", "Parameters", "Quantization", "File size"], rows))
if missing:
    print("\nThe other scripts skip models that are not installed. To download them, run:")
    for name in missing:
        print(f"  ollama pull {name}")
