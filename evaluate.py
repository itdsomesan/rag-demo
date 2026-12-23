"""Ask every question in questions.json and mark the answers. Includes trick questions that the documents do not answer.

A question counts as right when every word in "must" is in the answer and the right file is the source.
A trick question ("none") counts as right when nothing is answered."""
import json, re, sys
import rag


def mark(question, answer):
    if question.get("none"):
        return not answer["found"]
    said = " ".join(p["text"] + " " + p["quote"] for p in answer["points"]).lower()
    words = set(re.findall(r"\w+", said))
    return answer["found"] and all(w.lower() in words for w in question["must"]) and question["file"] in [p["file"] for p in answer["points"]]


def main(path="questions.json"):
    with open(path, encoding="utf-8") as f:
        questions = json.load(f)
    right = {False: 0, True: 0}
    total = {False: 0, True: 0}
    for question in questions:
        trick = bool(question.get("none"))
        good = mark(question, rag.ask(question["q"]))
        total[trick] += 1
        right[trick] += good
        print("right" if good else "WRONG", "|", question["q"], flush=True)
    print("\nAnswered correctly: %d of %d. Trick questions refused: %d of %d." % (right[False], total[False], right[True], total[True]))


if __name__ == "__main__":
    main(*sys.argv[1:2])
