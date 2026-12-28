"""The models to compare. Add or remove lines here to change the test."""

MODELS = [
    "qwen3:0.6b",        # smaller
    "qwen3:1.7b",        # the middle one, quantized to about 4 bits per number (Q4)
    "qwen3:1.7b-q8_0",   # the same model, but about 8 bits per number (Q8)
    "qwen3:4b-q4_K_M",   # bigger, also Q4
]
# Not plain "qwen3:4b": that name is a newer version that always thinks before it
# answers. All four models here can answer directly, so the test stays fair.
