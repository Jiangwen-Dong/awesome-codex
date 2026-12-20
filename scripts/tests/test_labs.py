"""Check the exercises using their published files and standard-library Python."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "src/content/docs"
LABS = ROOT / "public/labs"
SCORES = LABS / "scores"
EVENTS = LABS / "events"
TOOLS = LABS / "tool-call"


def read(path):
    return path.read_text(encoding="utf-8")


def blocks(guide, language):
    return re.findall(r"^```" + language + r"\n(.*?)^```$", read(DOCS / guide), re.M | re.S)


class PublishedExamples(unittest.TestCase):
    def test_snippet_syntax(self):
        # Parse examples without executing user-facing commands or contacting a provider.
        docs = [*DOCS.rglob("*.md"), *DOCS.rglob("*.mdx"),
                ROOT / "README.md", ROOT / "CONTRIBUTING.md", LABS / "README.md"]
        for page in docs:
            for lang, snippet in re.findall(r"^```(\w+)\n(.*?)^```$", read(page), re.M | re.S):
                with self.subTest(page=page.name, snippet=snippet.splitlines()[0]):
                    if lang == "sh" and shutil.which("bash"):
                        syntax = subprocess.run(["bash", "-n"], input=snippet, text=True, capture_output=True)
                        self.assertEqual(syntax.returncode, 0, syntax.stderr)
                    elif lang == "python":
                        compile(snippet, str(page), "exec")
                    elif lang == "json" and page.name == "mcp-integration.md":
                        for line in snippet.splitlines():
                            json.loads(line)
                    elif lang == "json":
                        json.loads(snippet)
                    elif lang == "toml" and sys.version_info >= (3, 11):
                        import tomllib
                        tomllib.loads(snippet)

    def test_first_chapter_matches_the_teaching_files(self):
        call, output = map(json.loads, blocks("book/one-turn-one-tool-call.md", "json"))
        self.assertEqual(call, json.loads(read(TOOLS / "01-provider-event.json"))["item"])
        request = json.loads(read(TOOLS / "02-next-model-request.json"))
        self.assertIn(output, request["input"])


class Lab(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def save(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return path

    def python(self, *args, stdin=None, failure=None):
        run = subprocess.run(
            [sys.executable, "-B", *args], cwd=self.folder, input=stdin,
            encoding="utf-8", capture_output=True, timeout=15,
        )
        self.assertEqual(run.returncode, 0 if failure is None else 1, run.stderr)
        if failure is not None:
            self.assertIn(failure, run.stderr)
            if args[0] != "-m":  # unittest reports a traceback for each expected assertion failure.
                self.assertNotIn("Traceback", run.stderr)
        return run


class ReportTests(Lab):
    def report(self, path, *args, **kwargs):
        return self.python(SCORES / "check_report.py", path, *args, **kwargs)

    def test_guide_data_schema_and_candidates(self):
        csv = SCORES / "scores.csv"
        self.assertIn("<<'CSV'\n" + read(csv) + "CSV\n", read(DOCS / "start/first-session.md"))
        [schema] = blocks("guides/structured-output.md", "json")
        self.assertEqual(json.loads(schema), json.loads(read(SCORES / "report.schema.json")))
        expected = json.loads(read(SCORES / "report.json"))
        self.assertEqual(json.loads(self.report(csv).stdout), expected)
        self.assertIn("PASS:", self.report(csv, SCORES / "report.json").stdout)
        self.report(csv, SCORES / "wrong-mean.json", failure="mean: expected '0.60', got '0.40'")

    def test_boundaries_rounding_and_null(self):
        cases = [
            (SCORES / "boundaries.csv", ["under", "over"], 2, "0.50"),
            (SCORES / "no-valid.csv", ["below", "above"], 0, None),
            (self.save("tie.csv", "id,score\ntie,0.125\n"), [], 1, "0.13"),
            (self.save("zero.csv", "id,score\nz,0\n"), [], 1, "0.00"),
            (self.save("empty.csv", "id,score\n"), [], 0, None),
        ]
        for csv, invalid, count, mean in cases:
            with self.subTest(csv=csv):
                self.assertEqual(json.loads(self.report(csv).stdout), {
                    "file": csv.name, "invalid_ids": invalid, "valid_count": count, "mean": mean,
                })

    def test_same_mean_different_data(self):
        old = json.loads(self.report(SCORES / "scores-v1.csv").stdout)
        new = json.loads(self.report(SCORES / "scores-v2.csv").stdout)
        self.assertEqual(old["mean"], new["mean"])
        self.assertEqual(old["invalid_ids"], ["r3"])
        self.assertEqual(new["invalid_ids"], ["r2"])
        stale = SCORES / "stale-report.json"
        self.assertEqual(json.loads(read(stale)), {**old, "file": new["file"]})
        self.report(SCORES / "scores-v2.csv", stale, failure="invalid_ids: expected ['r2'], got ['r3']")
        [handoff] = map(json.loads, blocks("book/subagent-handoffs.md", "json"))
        self.assertEqual((handoff["input"], handoff["excluded_ids"], handoff["valid_count"]),
                         (new["file"], new["invalid_ids"], new["valid_count"]))

    def test_invalid_input_never_silently_disappears(self):
        for text in ["id,value\n", "id,score\nx,1\nx,0", "id,score\n ,1", "id,score\nx,1,2",
                     "id,score\nx,NaN", "id,score\nx,Inf", "id,score\nx,"]:
            with self.subTest(text=text):
                self.report(self.save("bad.csv", text), failure="FAIL:")

    def test_order_types_and_exact_keys(self):
        csv = self.save("case.csv", "id,score\na,2\nb,-1\nc,1\n")
        valid = {"file": "case.csv", "invalid_ids": ["a", "b"], "valid_count": 1, "mean": "1.00"}
        bad = [json.dumps({**valid, **change}) for change in [
            {"invalid_ids": ["b", "a"]}, {"valid_count": True}, {"mean": 1.0},
            {"mean": "1.0"}, {"file": "other.csv"}, {"extra": True},
        ]]
        bad.extend(['{"mean":"1.00",' + json.dumps(valid)[1:], '{}', 'null'])
        for candidate in bad:
            with self.subTest(candidate=candidate):
                self.report(csv, self.save("candidate.json", candidate), failure="FAIL:")

    def test_documented_patch_repairs_only_the_starter(self):
        source = read(SCORES / "score_mean.py")
        self.save("score_mean.py", source)
        self.save("score_cases.py", read(SCORES / "score_cases.py"))
        args = ("-m", "unittest", "-v", "score_cases")
        run = self.python(*args, failure="FAILED (failures=2)")
        self.assertEqual(re.findall(r"^FAIL: (\w+)", run.stderr, re.M), ["test_mixed", "test_no_valid"])
        [patch] = blocks("guides/prompt-to-patch.md", "diff")
        before = "".join(line[1:] for line in patch.splitlines(True) if not line.startswith("+"))
        after = "".join(line[1:] for line in patch.splitlines(True) if not line.startswith("-"))
        self.assertEqual(source.count(before), 1)
        self.save("score_mean.py", source.replace(before, after))
        result = self.python(*args)
        self.assertIn("Ran 5 tests", result.stderr)
        self.assertIn("OK", result.stderr)
        challenge = self.python("-c", (
            "from decimal import Decimal as D\n"
            "from score_mean import score_mean\n"
            "print(score_mean([D('0.10'), D('0.90'), D('-4')]))"
        ))
        self.assertEqual(challenge.stdout.strip(), "0.50")


class ReviewExercise(Lab):
    def test_candidate_breaks_uniqueness_and_reversing_it_restores_the_baseline(self):
        for path in ["src/lib/trace.mjs", "scripts/tests/trace.test.mjs",
                     "public/labs/tool-call/check.py", "public/labs/tool-call/01-provider-event.json",
                     "public/labs/tool-call/02-next-model-request.json"]:
            target = self.folder / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)

        patch = LABS / "review/first-match.diff"

        def check(*args, code=0):
            run = subprocess.run(args, cwd=self.folder, encoding="utf-8", capture_output=True, timeout=30)
            self.assertEqual(run.returncode, code, run.stdout + run.stderr)
            return run.stdout

        check("git", "init", "-q")
        check("git", "add", "--", "src", "scripts", "public")
        test = ("node", "--test", "scripts/tests/trace.test.mjs")
        check(*test)
        check("git", "apply", patch)
        self.assertEqual(check("git", "diff", "--name-only"), "src/lib/trace.mjs\n")
        failure = check(*test, code=1)
        self.assertIn('"copies":2,"exit":0,"text":"tool harness"', failure)
        check("git", "apply", "--reverse", patch)
        check("git", "diff", "--exit-code")
        check(*test)


class ProtocolTests(Lab):
    def test_trace_outcomes(self):
        reader = EVENTS / "read_trace.py"
        run = self.python(reader, EVENTS / "recovered.jsonl")
        [example] = blocks("start/first-session.md", "text")
        self.assertEqual(run.stdout, example)
        self.assertIn("Diagnostic:", run.stderr)
        self.python(reader, EVENTS / "incomplete.jsonl", failure="missing turn.completed")

    def test_bad_event_sequences(self):
        start = {"type": "turn.started"}
        done = {"type": "turn.completed"}
        for events, error in [
            ([start, {"type": "turn.failed"}], "turn.failed"),
            ([start, start, done], "more than one turn.started"),
            ([start, done, done], "unexpected event"),
            ([done], "before turn.started"),
            ([start, {"type": "item.completed"}, done], "missing item"),
            ([[]], "expected a typed event"),
        ]:
            with self.subTest(events=events):
                trace = self.save("events.jsonl", "\n".join(map(json.dumps, events)))
                self.python(EVENTS / "read_trace.py", trace, failure=error)
        self.python(EVENTS / "read_trace.py", self.save("bad.jsonl", "{"), failure="invalid JSON")

    def test_server_and_guide_transcript(self):
        guide = "guides/mcp-integration.md"
        server = LABS / "mcp/score-rules.py"
        self.assertEqual(blocks(guide, "python"), [read(server)])
        messages, setup, call = blocks(guide, "json")
        for line in (setup + call).splitlines():
            self.assertIn("method", json.loads(line))
        messages += '{"jsonrpc":"2.0","id":5,"method":"unknown"}\n'
        replies = [json.loads(line) for line in self.python(server, stdin=messages).stdout.splitlines()]
        self.assertEqual([reply["id"] for reply in replies], [1, 2, 3, 4, 5])
        self.assertTrue(all(reply["jsonrpc"] == "2.0" for reply in replies))
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual(replies[1]["result"]["tools"][0]["name"], "score_rule")
        self.assertEqual(replies[2]["result"]["content"][0]["text"], "Valid scores are in [0, 1], inclusive.")
        self.assertEqual(replies[3]["error"]["code"], -32602)
        self.assertEqual(replies[4]["error"]["code"], -32601)

    def test_trace_checker_rejects_changed_command_and_misleading_output(self):
        event = TOOLS / "01-provider-event.json"
        request = TOOLS / "02-next-model-request.json"
        changed = json.loads(read(event))
        changed["item"]["arguments"] = json.dumps({"cmd": "echo other"})
        self.python(TOOLS / "check.py", self.save("event.json", json.dumps(changed)), request,
                    failure="expected the teaching command")
        changed = json.loads(read(request))
        result = next(item for item in changed["input"] if item["type"] == "function_call_output")
        for text in ["Output:\nProcess exited with code 0\ntool harness\n",
                     "Process exited with code 0\nOutput:\ntool harness\nextra\n"]:
            result["output"] = text
            self.python(TOOLS / "check.py", event, self.save("request.json", json.dumps(changed)),
                        failure="FAIL:")
