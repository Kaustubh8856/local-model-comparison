"""See how answers get their score. This script does not use a model."""
from prompts import PROMPTS
from scoring import score

BY_NAME = {prompt["name"]: prompt for prompt in PROMPTS}


def show(title, name, answer):
    points, note = score(BY_NAME[name], answer)
    print(f"  {points:4.0%}  {title}{f'  ({note})' if note else ''}")


print("Summary: does it mention the key facts, and is it short enough?")
show("Good summary", "bees", "Bees dance to show the direction and distance of flowers.")
show("Leaves out a fact", "bees", "Bees dance to show the direction of flowers.")
show("Too long", "bees", "Bees dance to show the direction and distance of flowers. " * 5)

print("\nCoding: does the code pass our tests when we run it?")
show("Correct code", "vowels", "```python\ndef count_vowels(text):\n    return sum(c in 'aeiou' for c in text.lower())\n```")
show("Forgets capital letters", "vowels", "def count_vowels(text):\n    return sum(c in 'aeiou' for c in text)")
show("Broken code", "vowels", "def count_vowels(text)\n    return 0")
show("Never stops", "vowels", "def count_vowels(text):\n    while True: pass")

print("\nExtraction: is it valid JSON, and is every field correct?")
show("All correct", "contact", '{"name": "Neha Kulkarni", "company": "Orbit Design", "email": "neha@orbit.example", "phone": "555-0142"}')
show("One field wrong", "contact", '{"name": "Neha Kulkarni", "company": "Orbit", "email": "neha@orbit.example", "phone": "555-0142"}')
show("Not JSON", "contact", "The name is Neha Kulkarni.")

print("\nQuestion: is the right answer there, and nothing else?")
show("Correct", "shop_math", "74 rupees")
show("Correct, but long", "shop_math", "Three pens cost 36 and two notebooks cost 90, which makes 126, so you get back 200 - 126 = 74 rupees.")
show("Wrong", "shop_math", "174 rupees")
