"""Ask for the same things in 3 different wordings, to see how much the wording matters."""
from llm import ask, installed_models, unload_all
from models import MODELS
from prompts import BAKERY, PROMPTS
from results import average, table
from scoring import score

BY_NAME = {prompt["name"]: prompt for prompt in PROMPTS}
ORDER = "Please send 3 desk lamps at $24.50 each to Leeds. Delivery is $6, so I will pay $79.50 in total."
SHOP = BY_NAME["shop_math"]["prompt"].removesuffix("\nReply with the answer only.")
ORDER_KEYS = "product, quantity, unit_price, delivery_fee, total, city"

# The scoring rules are the same for all 3 wordings. Only the text sent to the model changes.
WORDINGS = {
    "Short": {
        "bakery": f"Summarize:\n{BAKERY}",
        "order": f"Get {ORDER_KEYS} as JSON:\n{ORDER}",
        "shop_math": SHOP,
    },
    "Clear rules": {name: BY_NAME[name]["prompt"] for name in ("bakery", "order", "shop_math")},
    "Rules + example": {
        "bakery": f"{BY_NAME['bakery']['prompt']}\n\nExample of a good summary of another text: "
                  "Tom's cafe grew after he added breakfast. Rent is now his main problem, so he may move.",
        "order": "Read the text and return JSON. Reply with the JSON only.\n\n"
                 "Text: Send 2 mugs at $5 each to York. Delivery is $3, so I pay $13.\n"
                 'JSON: {"product": "mug", "quantity": 2, "unit_price": 5, "delivery_fee": 3, "total": 13, "city": "York"}\n\n'
                 f"Text: {ORDER}\nJSON:",
        "shop_math": "Question: An apple costs 5 rupees. I buy 4 and pay with a 50 rupee note. How many rupees do I get back?\n"
                     f"Answer: 30\n\nQuestion: {SHOP}\nAnswer:",
    },
}

installed = installed_models()
rows = []
for model in [name for name in MODELS if name in installed]:
    unload_all()
    ask(model, "Say hi.")
    for wording, prompts in WORDINGS.items():
        scores, seconds = [], []
        for name, text in prompts.items():
            reply = ask(model, text)
            points, note = score(BY_NAME[name], reply.text)
            scores.append(points)
            seconds.append(reply.seconds)
            print(f"{model}, {wording}, {name}: {points:.0%} {note}", flush=True)
        rows.append([model, wording, *(f"{points:.0%}" for points in scores), f"{average(scores):.0%}", f"{average(seconds):.2f} s"])
unload_all()
print("\n" + table(["Model", "Wording", "bakery", "order", "shop_math", "Average", "Avg. latency"], rows))
