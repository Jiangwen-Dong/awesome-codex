"""Exercise the CLI guide examples in temporary directories, without a model turn."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from app_server import app_server, require

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "src/content/docs/guides"
SERVER = ROOT / "public/labs/mcp/score-rules.py"
ROOT_RULE = "Treat scores outside the inclusive range [0, 1] as invalid."
NESTED_RULE = "Include a summary table in score reports."
OVERRIDE = "Use a plain-text list for score reports."


def snippet(page, language):
    doc = (GUIDES / f"{page}.md").read_text(encoding="utf-8")
    match = re.search(r"```" + language + r"\n(.*?)```", doc, re.DOTALL)
    require(match, f"no {language} block in {page}")
    return match.group(1)


def main(codex, workspace):
    home, repo = workspace / "home", workspace / "scratch"
    codex_home = home / ".codex"
    nested = repo / "reports"
    skill = repo / ".agents/skills/score-report/SKILL.md"
    for folder in [codex_home, nested, repo / ".codex", skill.parent]:
        folder.mkdir(parents=True)
    env = {"HOME": str(home), "CODEX_HOME": str(codex_home), "PATH": os.defpath}

    def cli(*args, cwd=repo):
        return subprocess.check_output([codex, *args], text=True, cwd=cwd, env=env, timeout=30)

    print(cli("--version").strip(), flush=True)
    subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True)
    (repo / "AGENTS.md").write_text(snippet("project-instructions", "markdown"), encoding="utf-8")
    (nested / "AGENTS.md").write_text(NESTED_RULE, encoding="utf-8")
    (repo / ".codex/config.toml").write_text(snippet("configuration-and-skills", "toml"), encoding="utf-8")
    skill.write_text(snippet("configuration-and-skills", "markdown"), encoding="utf-8")

    def configure(trust):
        (codex_home / "config.toml").write_text(
            'model_reasoning_effort = "low"\n[analytics]\nenabled = false\n'
            f'[projects.{json.dumps(str(repo))}]\ntrust_level = "{trust}"\n', encoding="utf-8",
        )

    def rules(cwd, expected):
        prompt = cli("debug", "prompt-input", "Give me the score report.", cwd=cwd)
        json.loads(prompt)
        found = [rule for rule in [ROOT_RULE, NESTED_RULE, OVERRIDE] if rule in prompt]
        require(found == expected, f"expected {expected}, got {found}")

    configure("trusted")
    rules(repo, [ROOT_RULE])
    rules(nested, [ROOT_RULE, NESTED_RULE])
    (nested / "AGENTS.override.md").write_text(OVERRIDE, encoding="utf-8")
    rules(nested, [ROOT_RULE, OVERRIDE])
    configure("untrusted")
    rules(nested, [])
    print("PASS: root, nested, same-directory override and untrusted prompt inputs")

    for trust, flags, expected in [
        ("untrusted", [], "low"),
        ("trusted", ["-c", 'model_reasoning_effort="low"'], "low"),
        ("trusted", [], "medium"),
    ]:
        configure(trust)
        with app_server(codex, repo, env, flags) as client:
            config = client.request(2, "config/read", {"cwd": str(repo), "includeLayers": True})
            actual = config["config"]["model_reasoning_effort"]
            require(actual == expected, f"expected effort {expected}, got {actual}")
            print(f"PASS: {trust}, override={bool(flags)}, effort={actual}")
            if not flags:
                catalog = client.request(3, "skills/list", {"cwds": [str(repo)], "forceReload": True})
                paths = [s["path"] for row in catalog["data"] for s in row["skills"]
                         if s["name"] == "score-report" and s["enabled"]]
                require(paths == [str(skill)], f"unexpected skill paths {paths}")
                print(f"PASS: {trust}, score-report enabled at the repository path")

    cli("mcp", "add", "score_rules", "--", sys.executable, str(SERVER))
    saved = json.loads(cli("mcp", "list", "--json"))
    require(any(s["name"] == "score_rules" for s in saved), "missing MCP registration")
    with app_server(codex, repo, env) as client:
        found = client.request(2, "mcpServerStatus/list", {"serverName": "score_rules", "detail": "toolsAndAuthOnly"})
        require(any(s["name"] == "score_rules" and "score_rule" in s["tools"]
                    for s in found["data"]), "score_rule was not discovered")
        thread = client.request(3, "thread/start", {"ephemeral": True})
        result = client.request(4, "mcpServer/tool/call", {
            "threadId": thread["thread"]["id"], "server": "score_rules",
            "tool": "score_rule", "arguments": {},
        })
        require(not result.get("isError") and result["content"][0]["text"] ==
                "Valid scores are in [0, 1], inclusive.", "wrong score rule")
    cli("mcp", "remove", "score_rules")
    remaining = json.loads(cli("mcp", "list", "--json"))
    require(all(s["name"] != "score_rules" for s in remaining), "MCP registration was not removed")
    print("PASS: registered score_rules, discovered and called score_rule, then removed the registration")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codex", help="Path to the native CLI executable, not a launcher script")
    args = parser.parse_args()
    binary = shutil.which(args.codex)
    if not binary:
        parser.error("Codex executable not found")
    with TemporaryDirectory(prefix="codex-guides-") as temp:
        main(str(Path(binary).absolute()), Path(temp).resolve())
