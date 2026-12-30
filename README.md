# Local Prompt and Model Comparison Harness

Give the same 15 prompts to several small language models on your own laptop, and compare how fast they are, how much memory they need and how good their answers are. There are no API keys and no cost.

Built with plain Python and [Ollama](https://ollama.com), without any LLM framework, to learn how the pieces work.

## How it works

```mermaid
flowchart LR
    A[15 prompts] --> B[Each model answers<br>all 15, 3 times]
    B --> C[Measure latency,<br>tokens/s and VRAM]
    B --> D[Score the answer<br>with Python rules]
    C --> E[(results.json + CSV)]
    D --> E
    E --> F[Side-by-side<br>report]
```

The models are chosen so that you can change one thing at a time:

| Compare | With | What changes |
|---|---|---|
| `qwen3:0.6b` | `qwen3:1.7b` and `qwen3:4b-q4_K_M` | Size: how many parameters (learned numbers) the model has |
| `qwen3:1.7b` (Q4) | `qwen3:1.7b-q8_0` (Q8) | Quantization: how many bits are used to store each number |

## Setup

You need Python 3.10 or newer and [Ollama](https://ollama.com/download).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On Mac or Linux, activate with `source .venv/bin/activate`.

Then download the models, about 6.7 GB in total:

```powershell
ollama pull qwen3:0.6b
ollama pull qwen3:1.7b
ollama pull qwen3:1.7b-q8_0
ollama pull qwen3:4b-q4_K_M
```

The sizes are 0.5, 1.4, 2.2 and 2.6 GB. You can start with only some of them, because the scripts skip models that are not installed.

## Usage

Run the scripts in order. Each one shows one step of the project.

```powershell
python 01_check_models.py
python 02_ask_one_model.py
python 03_try_scoring.py
python 04_run_all.py
python 05_compare_models.py
python 06_compare_wording.py
```

Close games and other heavy programs before script 04, because they use the same graphics card and change the speed.

To try another model in script 02, add its name:

```powershell
python 02_ask_one_model.py qwen3:0.6b
```

To change which models are compared, edit the list in `models.py`. Use the full name that `ollama list` shows.

## Files

| File | What it does |
|---|---|
| `01_check_models.py` | Shows which models are installed, with their size and quantization |
| `02_ask_one_model.py` | Asks one question and explains each speed number |
| `03_try_scoring.py` | Shows how good and bad answers are scored, without a model |
| `04_run_all.py` | Gives every prompt to every model 3 times and saves the results |
| `05_compare_models.py` | Shows the results side by side and writes `output/report.md` with every answer |
| `06_compare_wording.py` | Asks for the same 3 things in 3 different wordings |

These files are shared by the scripts above. They have no number because Python can't import a file whose name starts with a digit in the normal way.

| File | What it does |
|---|---|
| `models.py` | The list of models to compare |
| `prompts.py` | The 15 prompts and the facts needed to check the answers |
| `llm.py` | Sends a prompt to a model and measures speed and memory |
| `scoring.py` | Scores the answers |
| `results.py` | Saves and loads results, and draws tables |

## How answers are scored

Every answer gets 0% to 100% from fixed rules.

| Kind | Prompts | Rule |
|---|---|---|
| Summary | 4 | The share of key facts it mentions. Half the score if it is too long |
| Coding | 4 | The code is run, and the score is the share of tests it passes |
| Extraction | 4 | The share of JSON fields that are correct. 0% if it is not valid JSON |
| Question | 3 | 100% if correct, 50% if the answer is buried in a long reply |

**Script 04 runs code written by a model on your computer.** It runs in a separate process with a 10 second limit, which protects against crashes and endless loops, but it is not a real sandbox. The 4 coding prompts only ask for harmless functions. Keep that in mind if you add your own.

## Results so far

Only `qwen3:1.7b` has been measured yet, on an RTX 3050 laptop (4 GB VRAM). These are averages of 3 runs. Run scripts 04 and 05 after downloading the other models to get the full comparison.

| Model | Quality | Average latency | Tokens per second | VRAM |
|---|---|---|---|---|
| `qwen3:1.7b` | 82% | 0.60 s | 102 | 1.70 GB |

| Summary | Coding | Extraction | Question |
|---|---|---|---|
| 88% | 85% | 71% | 83% |

And the 3 wordings, with one run each:

| Wording | Average quality | Average latency |
|---|---|---|
| Short | 67% | 1.22 s |
| Clear rules | 83% | 0.72 s |
| Rules + example | 83% | 0.77 s |

## What to notice

**Clear rules can also make a model faster.** "Summarize:" gave 83 words. Adding "in at most 40 words, reply with the summary only" gave a short answer. Most of the time goes into writing, so shorter answers finish sooner.

**The same question can get different answers.** Even with temperature 0, the `second_largest` code passed every test in one run and 3 of 5 in the other two. That is why script 04 asks 3 times.

**Almost right can still be useless.** For the `people` prompt the model wrote `"age": 31 - 4`. The idea is correct, but that is not valid JSON, so a program can't read it. Giving Ollama a JSON schema would prevent this.

**VRAM decides the speed.** If the "On graphics card" column is below 100%, the model did not fit, and the rest runs on the slower processor.

## Limitations

- 15 prompts are enough to see big differences, not small ones. A gap of a few percent may be luck.
- The rules can be fooled. A summary can mention every key fact and still say something false, so read the answers in `output/report.md` too.
- Latency does not include loading the model, which happens once at the start.
- Thinking is turned off for all models, so they answer directly. With thinking on, they would be slower and might score higher.

## Possible next steps

- Add a model from another family, such as Gemma, to `models.py`.
- Replace some prompts with tasks you really use.
- Turn thinking on and see what it costs in time and gives in quality.
