"""Runs without Ollama: a small stand-in gives the vectors and the answers.   python3 -m unittest discover tests"""
import json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import evaluate, rag


class Checks(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.was = rag.post, rag.DATA, rag.DOCS
        rag.DATA = os.path.join(self.folder, "data")
        rag.DOCS = os.path.join(self.folder, "docs")
        os.mkdir(rag.DOCS)
        self.write("press.md", "# Press\n\n## Pressure\n\nSet the pressure to 40 bar for card and close the guard.\n\n## Oil\n\nWait 90 seconds for the oil to warm up.")
        self.embedded, self.chats, self.reply = 0, 0, {"found": True, "points": []}
        rag.post = self.stand_in

    def tearDown(self):
        rag.post, rag.DATA, rag.DOCS = self.was
        shutil.rmtree(self.folder)

    def write(self, name, text):
        with open(os.path.join(rag.DOCS, name), "w", encoding="utf-8") as f:
            f.write(text)

    def stand_in(self, path, body):
        if path == "/api/embed":
            self.embedded += len(body["input"])
            words = ["pressure", "card", "oil", "warm", "guard"]
            return {"embeddings": [[t.lower().count(w) + 0.001 for w in words] + [0.3] for t in body["input"]]}
        self.chats += 1
        self.asked = body["messages"][1]["content"]
        return {"message": {"content": json.dumps(self.reply)}}

    def point(self, text, quote, extract=1):
        self.reply = {"found": True, "points": [{"text": text, "quote": quote, "extract": extract}]}

    def test_finds_the_right_section(self):
        rag.index()
        best, found = rag.search("What pressure for card?")
        self.assertEqual(found[0]["place"], "Pressure")

    def test_good_quote_is_kept_with_its_source(self):
        rag.index()
        self.point("Use 40 bar.", "Set the pressure to 40 bar for card")
        answer = rag.ask("What pressure for card?")
        self.assertTrue(answer["found"])
        self.assertEqual((answer["points"][0]["file"], answer["points"][0]["place"]), ("press.md", "Pressure"))

    def test_invented_quote_is_dropped(self):
        rag.index()
        self.point("Use 40 bar.", "The pressure for card is always 40 bar")
        answer = rag.ask("What pressure for card?")
        self.assertEqual((answer["found"], answer["dropped"]), (False, 1))

    def test_wrong_figure_with_a_real_quote_is_dropped(self):
        rag.index()
        self.point("Use 45 bar.", "Set the pressure to 40 bar for card")
        self.assertFalse(rag.ask("What pressure for card?")["found"])

    def test_answer_from_another_model_is_dropped(self):
        self.write("big.md", "# Press WP-50\n\n## Service\n\nChange the oil every 600 hours and write it down.")
        rag.index()
        n = next(i for i, p in enumerate(rag.search("oil change")[1], 1) if p["file"] == "big.md")
        self.point("Every 600 hours.", "Change the oil every 600 hours", n)
        was = rag.search
        rag.search = lambda q: was("oil change")
        try:
            self.assertFalse(rag.ask("How often is the oil changed on the WP-20?")["found"])
            self.assertTrue(rag.ask("How often is the oil changed on the WP50?")["found"])
        finally:
            rag.search = was

    def test_miscopied_quote_gets_one_more_try(self):
        rag.index()
        wrong = {"found": True, "points": [{"text": "Use 40 bar.", "quote": "Set the pressure to 4,0 bar for card", "extract": 1}]}
        right = {"found": True, "points": [{"text": "Use 40 bar.", "quote": "Set the pressure to 40 bar for card", "extract": 1}]}
        replies, was = [wrong, right], rag.post
        rag.post = lambda path, body: {"message": {"content": json.dumps(replies.pop(0))}} if path == "/api/chat" else was(path, body)
        self.assertTrue(rag.ask("What pressure for card?")["found"])
        self.assertEqual(replies, [])

    def test_never_more_than_two_tries(self):
        rag.index()
        self.point("Use 45 bar.", "Set the pressure to 40 bar for card")
        rag.ask("What pressure for card?")
        self.assertEqual(self.chats, 2)

    def test_source_that_does_not_exist_is_dropped(self):
        rag.index()
        self.point("Use 40 bar.", "Set the pressure to 40 bar for card", 99)
        self.assertFalse(rag.ask("What pressure for card?")["found"])

    def test_nothing_close_never_reaches_the_model(self):
        rag.index()
        was, rag.MIN_SCORE = rag.MIN_SCORE, 1.1
        try:
            self.assertFalse(rag.ask("What pressure for card?")["found"])
        finally:
            rag.MIN_SCORE = was
        self.assertEqual(self.chats, 0)

    def test_second_index_reuses_vectors(self):
        rag.index()
        first = self.embedded
        rag.index()
        self.assertEqual(self.embedded, first)
        self.write("new.md", "# New\n\nThe guard must be checked every single morning before work.")
        rag.index()
        self.assertEqual(self.embedded, first + 1)

    def test_question_with_quotes_and_signs(self):
        rag.index()
        rag.search('what "pressure" (card) AND * OR -oil?')

    def test_long_text_is_cut_with_overlap_and_nothing_lost(self):
        text = " ".join("word%d." % i for i in range(900))
        parts = rag.chunks(text)
        self.assertTrue(all(len(p) <= rag.SIZE for p in parts))
        self.assertEqual(set(" ".join(parts).split()), set(text.split()))

    def test_marking(self):
        answer = {"found": True, "points": [{"text": "Use 40 bar", "quote": "", "file": "a.md"}]}
        self.assertTrue(evaluate.mark({"must": ["40"], "file": "a.md"}, answer))
        self.assertFalse(evaluate.mark({"must": ["4"], "file": "a.md"}, answer))
        self.assertFalse(evaluate.mark({"must": ["40"], "file": "b.md"}, answer))
        self.assertFalse(evaluate.mark({"none": True}, answer))


if __name__ == "__main__":
    unittest.main()
