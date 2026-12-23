# RAG demo

Ask questions about your own documents and get answers with the source and a word-for-word quote. If the documents do not answer the question, it says so. Everything runs on your own computer: no cloud, no account, no cost per question.

```
$ python3 rag.py ask "How do I clean up an oil spill?"
- Put the red cone next to the spill first.
  Source: workshop-rules.md, Spills: "Put the red cone next to the spill first."
- Then cover the oil with granules from the blue bin, wait 15 minutes and sweep them up.
  Source: workshop-rules.md, Spills: "Then cover the oil with granules from the blue bin, wait 15 minutes and sweep them up."
- Used granules go in the metal bin, never in the paper bin.
  Source: workshop-rules.md, Spills: "Used granules go in the metal bin, never in the paper bin."

$ python3 rag.py ask "How often is the oil changed on the WP-20?"
I can't find this in the documents.
```

The documents in `samples/` are made up for this demo.

**New to this? Follow [GUIDE.md](GUIDE.md).** It goes step by step and names the mistakes to avoid.

## Quick start

You need Python 3.9 or newer and [Ollama](https://ollama.com). There are no Python packages to install for text files.

```bash
ollama pull bge-m3
ollama pull qwen3:8b
python3 rag.py index
python3 rag.py ask "How do I clean up an oil spill?"
```

## How it works

1. **Index.** Documents are cut into overlapping passages. Each passage carries the title of its document.
2. **Search.** Passages are found by meaning (bge-m3) and by words (SQLite full text search), and both lists are joined.
3. **Answer.** A local model (qwen3:8b) answers from those passages only and must copy a quote for each point.
4. **Check.** Plain code, not the model, checks every point. It is dropped if the quote is not in the passage, if a figure is not there, or if the question names a model that the document is not about.

## Test it

```bash
python3 -m unittest discover tests   # the code, without Ollama, under a second
python3 evaluate.py                  # real questions, with trick questions the documents do not answer
```

Result on 23 December 2026 with qwen3:8b, bge-m3 and Ollama 0.9.5: 11 of 11 questions answered correctly and 7 of 7 trick questions refused. Read that with care: it is three short made-up documents and one run, and two mistakes were repaired after earlier runs with 12 of these 18 questions. Your own documents will score lower.

## Settings

| Variable | Default | Meaning |
|---|---|---|
| `DOCS` | `samples` | Folder with your `.md`, `.txt` and `.pdf` files |
| `DATA` | `data` | Where the index is kept |
| `OLLAMA` | `http://127.0.0.1:11434` | Address of Ollama |
| `CHAT` | `qwen3:8b` | Model that answers |
| `EMBED` | `bge-m3` | Model that compares meaning |
| `MIN_SCORE` | `0.42` | Below this, the answer is "I can't find this" |

PDF files need one package: `pip install pypdf`. PDF reading has not been tested in this repo yet.

## What it does not do

- It is a demo for one person on one computer. It has no sign-in and no access rights.
- It does not read scans, photos or spreadsheets.
- The checks prove that a quote is real. They do not prove that it was understood correctly. For anything that matters, open the source.

## Rules for this repo

- Code only, plus made-up samples or public documents listed in `SOURCES.md` with URL and date downloaded.
- No client, employer or customer data, no credentials.
- Secrets scanning runs on every commit (gitleaks).
