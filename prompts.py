"""The 15 test prompts. Every model gets exactly the same ones.

Each prompt has the facts that scoring.py needs to check the answer:
  summary:     max_words, and must_mention (each entry lists accepted spellings)
  coding:      function (its name), and tests as (arguments, correct result)
  extraction:  answer (the correct JSON)
  question:    accept (any one of these is correct)
"""

BAKERY = """Mira opened a small bakery in Pune in 2019 with two ovens and one helper. Sales were slow until
she began delivering bread to offices before 8 am. Within a year, deliveries brought in 60 percent of her income.
In 2023 she moved to a larger kitchen and hired nine people. Rising flour prices are now her biggest worry, so she is
testing recipes that use millet, which is cheaper and grown nearby."""

OUTAGE = """On Tuesday at 14:05 the shop website stopped taking payments. The cause was an expired security
certificate on the payment server. Priya noticed the errors at 14:20 and renewed the certificate, and payments worked
again at 14:50. About 130 customers could not pay during that time. No card details were exposed. The team will now get
an automatic reminder 30 days before any certificate expires."""

BEES = """Honeybees tell each other where food is by dancing. When a bee finds flowers, it returns to the hive
and runs in a figure of eight, shaking its body in the middle part. The angle of this waggle shows the direction of the
flowers compared with the sun, and the length of the waggle shows the distance. Karl von Frisch explained the dance and
shared a Nobel Prize in 1973."""

MEETING = """Ravi: The app is ready except for the login page. Sara: I can finish the login page by Thursday.
Ravi: Good, then we launch on Monday. Tom: The printer is broken again, by the way. Sara: We still need someone to write
the launch email. Tom: I'll write it by Friday. Ravi: Great, see you all on Monday."""


def summary(name, text, max_words, must_mention):
    prompt = f"Summarize this text in at most {max_words} words. Reply with the summary only.\n\n{text}"
    return {"name": name, "kind": "summary", "prompt": prompt, "max_words": max_words, "must_mention": must_mention}


def coding(name, function, task, tests):
    prompt = f"Write a Python function {task}\nReply with the code only, without examples."
    return {"name": name, "kind": "coding", "prompt": prompt, "function": function, "tests": tests}


def extraction(name, text, fields, answer):
    prompt = f"Read the text and return JSON with exactly these keys: {fields}.\nReply with the JSON only.\n\nText: {text}"
    return {"name": name, "kind": "extraction", "prompt": prompt, "answer": answer}


def question(name, text, accept):
    prompt = f"{text}\nReply with the answer only."
    return {"name": name, "kind": "question", "prompt": prompt, "accept": accept}


PROMPTS = [
    # Summarization
    summary("bakery", BAKERY, 40, [["bakery"], ["deliver"], ["flour"], ["millet"]]),
    summary("outage", OUTAGE, 40, [["payment"], ["certificate"], ["130"], ["reminder", "alert"]]),
    summary("bees", BEES, 40, [["danc"], ["direction", "angle"], ["distance", "length"]]),
    summary("meeting", MEETING, 40, [["login"], ["thursday"], ["email"], ["friday"], ["monday"]]),

    # Coding
    coding("vowels", "count_vowels",
           "count_vowels(text) that returns how many vowels (a, e, i, o, u) are in the text. Count capital letters too.",
           [(["hello"], 2), (["AEIOU xyz"], 5), ([""], 0)]),
    coding("second_largest", "second_largest",
           "second_largest(numbers) that returns the second largest different number in a list, or None if there is none.",
           [([[1, 5, 3]], 3), ([[5, 5, 4]], 4), ([[7, 7]], None), ([[]], None), ([[-1, -2]], -2)]),
    coding("roman", "to_roman",
           "to_roman(number) that converts a whole number from 1 to 3999 to a Roman numeral.",
           [([4], "IV"), ([1994], "MCMXCIV"), ([58], "LVIII"), ([3999], "MMMCMXCIX")]),
    coding("merge_ranges", "merge_ranges",
           "merge_ranges(ranges) that takes a list of [start, end] lists in any order, merges the ones that overlap "
           "or touch at an end point, and returns them as a sorted list of [start, end] lists.",
           [([[[1, 3], [2, 6], [8, 10]]], [[1, 6], [8, 10]]), ([[[5, 6], [1, 2]]], [[1, 2], [5, 6]]),
            ([[[1, 4], [4, 5]]], [[1, 5]]), ([[[1, 10], [2, 3]]], [[1, 10]]), ([[]], [])]),

    # Extraction
    extraction("contact", "Hi, this is Neha Kulkarni from Orbit Design. Mail me at neha@orbit.example or call 555-0142.",
               "name, company, email, phone",
               {"name": "Neha Kulkarni", "company": "Orbit Design", "email": "neha@orbit.example", "phone": "555-0142"}),
    extraction("order", "Please send 3 desk lamps at $24.50 each to Leeds. Delivery is $6, so I will pay $79.50 in total.",
               "product (text), quantity (number), unit_price (number), delivery_fee (number), total (number), city (text)",
               {"product": "desk lamp", "quantity": 3, "unit_price": 24.5, "delivery_fee": 6, "total": 79.5, "city": "Leeds"}),
    extraction("flight", "The Delhi to Mumbai flight AI-204 was meant to leave at 09:15, but it now leaves at 11:40 from gate 22. "
               "No reason was given.",
               "flight_number (text), from_city (text), to_city (text), new_departure_time (text), gate (number), "
               "delay_reason (text, or null if not stated)",
               {"flight_number": "AI-204", "from_city": "Delhi", "to_city": "Mumbai", "new_departure_time": "11:40",
                "gate": 22, "delay_reason": None}),
    extraction("people", "Asha is 31 and lives in Goa. Her brother Dev, who is 4 years younger, lives in Kochi.",
               "people (a list of objects, each with name (text), age (number) and city (text))",
               {"people": [{"name": "Asha", "age": 31, "city": "Goa"}, {"name": "Dev", "age": 27, "city": "Kochi"}]}),

    # Questions and answers
    question("capital", "What is the capital city of Australia?", ["canberra"]),
    question("shop_math", "A pen costs 12 rupees and a notebook costs 45 rupees. I buy 3 pens and 2 notebooks and pay with "
             "a 200 rupee note. How many rupees do I get back?", ["74"]),
    question("not_in_text", "Text: The library opens at 9 am and closes at 6 pm. It is closed on Sundays.\n"
             "Question: What is the library's phone number? If the text does not say, answer: not stated.", ["not stated"]),
]
