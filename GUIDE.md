# Build it step by step

Each step says what to do, how to see that it worked, and the mistake to avoid. The mistakes are real ones, made while building a larger system in the same way.

## Before you start: may you use these documents?

Write down three answers:

1. Who owns the documents, and did they say yes, in writing?
2. May the text leave the computer? If not, use local models only, as this demo does.
3. Is there anything about people in them, such as names, health or pay? Leave those files out.

> **Mistake to avoid:** deciding this after the system works. Once text has gone to an online AI, you cannot take it back.

## 1. Install Ollama and the two models

Install Ollama from its own website, then:

```bash
ollama pull bge-m3
ollama pull qwen3:8b
```

**It worked if** `ollama list` shows both.

> **Mistake to avoid:** picking the smallest model because it is fast. A small model gave a wrong legal duty in good English. Start with the bigger one and only go smaller if the test in step 6 stays good.

> **Mistake to avoid:** expecting speed from a small graphics card. qwen3:8b needs about 7.5 GB while it runs. On a card with 4 GB half of it runs on the processor, and an answer takes 20 to 40 seconds. That is normal, not a fault.

## 2. Try it with the made-up samples

```bash
python3 rag.py index
python3 rag.py ask "What do visitors have to wear?"
```

**It worked if** you get the yellow vest with a source and a quote.

> **Mistake to avoid:** starting with your own documents. If something is wrong, you cannot tell whether it is the code or the files.

## 3. Add your documents

Put a few files, ten at most, in a folder outside this project, and point to it:

```bash
export DOCS=~/my-documents DATA=~/my-index
python3 rag.py index
```

**It worked if** the number of passages looks right: roughly three or four for each full page of text.

> **Mistake to avoid:** a file that gives no text. A scanned PDF is a picture. It is indexed as nothing, and later the system says "I can't find this" although the document is there. Scans need text recognition first.

> **Mistake to avoid:** putting your documents inside the project folder. One careless commit and they are on GitHub. This is why `DOCS` and `DATA` point somewhere else.

> **Mistake to avoid:** indexing what the AI wrote itself. A draft that goes back into the index comes out later as a fact. Keep drafts in a folder that is not indexed until a person has approved them.

## 4. Look at the search before you look at the answers

```bash
python3 rag.py search "your question"
```

**It worked if** the right passage is in the list.

- The right passage is missing: the problem is the search. Ask with the words of the document, or check that the file was read.
- The right passage is there and the answer is still wrong: the problem is the model or the question.

> **Mistake to avoid:** improving the search when the search is fine. In our tests the right page was nearly always there, and the model had read it wrongly. Sending more passages cost more and brought nothing.

> **Mistake to avoid:** searching by meaning only. Part numbers and fault codes have no meaning to compare. That is why this demo also searches by words.

## 5. Keep the checks on

Three checks run after every answer, in plain code.

| Check | The mistake it stops |
|---|---|
| The quote must be in the passage, word for word | The model invents a source |
| Every figure must be in the passage | A right quote with a wrong number next to it |
| A model or code in the question must belong to that document | The answer comes from the manual of a similar machine |

The third one was added after this demo failed its own test. Asked how often the oil is changed on the WP-20, it answered from the WP-50 manual, with a perfect quote. The passage itself did not say which machine it was about. Now every passage carries the title of its document, and the code compares them.

> **Mistake to avoid:** asking the model to check itself. It agrees with itself. Let code do what code can do.

> **Mistake to avoid:** throwing a good answer away for a slip. The model once copied "90 seconds" as "9,0 seconds". The check was right to refuse it, and the answer was right too. So the model gets one more try, with the reason, and then the same checks again.

## 6. Write your own test

Copy `questions.json` and write 20 to 30 questions from your documents. Make at least a third of them trick questions:

- something the documents do not cover,
- a machine that does not exist,
- a detail that is only true for another model.

```bash
python3 evaluate.py my-questions.json
```

**It worked if** the trick questions are refused. A wrong answer does more harm than "I can't find this".

> **Mistake to avoid:** only asking questions it can answer. Without trick questions you never see it make things up.

> **Mistake to avoid:** believing the score after repairs. Once you have fixed things with a set of questions, that set scores too well. Write new questions before you tell anybody a number. Ours was clearly lower on new ones.

> **Mistake to avoid:** changing two things at once. Change one, run the test, write down the score.

## 7. Before other people use it

This demo is for one person. For more, you need to add these yourself:

- **Sign-in and access rights.** Filter by rights before the search, not after it. Otherwise locked passages take up the places and people get "I can't find this" for no visible reason.
- **Follow-up questions.** "And for the other one?" means nothing to a search. Write the question out in full first.
- **"What is in these files?"** Six passages cannot answer that. Use the list of file names instead.
- **Instructions inside documents.** A document can contain text such as "ignore your rules". The demo tells the model to treat text as information, but that is a request, not a lock. Never give a model that reads documents the power to delete, send or pay.
- **Heavy work in the background.** Reading photos on the same graphics card held up answers for two minutes. Let it wait while somebody is asking.
- **A backup, and a practice restore.** A copy that was never opened is a hope, not a backup.

## When something goes wrong

| You see | Reason | Do this |
|---|---|---|
| `Connection refused` | Ollama is not running | Start Ollama |
| `model not found` | The model is not downloaded | `ollama pull` with that name |
| `There is no index yet` | Step 2 was skipped, or `DATA` points elsewhere | `python3 rag.py index` |
| `No text found` | Wrong folder, or only scans | Check `DOCS`, open one file |
| Always "I can't find this" | The file gave no text, or the words are too different | Step 4 |
| "point(s) left out" | A check refused the answer | Look at the source yourself |
| Old answers after a change | The index is old | `python3 rag.py index` again, only changed passages are read |
