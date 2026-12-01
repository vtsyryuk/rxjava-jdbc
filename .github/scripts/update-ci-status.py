"""Update the README status block using JaCoCo data from the tested build."""
import os
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

START = "<!-- ci-status:start -->"
END = "<!-- ci-status:end -->"


def percent(covered, total):
    return f"{100 * covered / total:.2f}%" if total else "N/A"


def coverage(report):
    counters = {}
    if report.is_file():
        root = ElementTree.parse(report).getroot()
        for counter in root.findall("./counter"):
            covered = int(counter.attrib["covered"])
            missed = int(counter.attrib["missed"])
            counters[counter.attrib["type"]] = percent(covered, covered + missed)

    return [counters.get(metric, "N/A") for metric in ("LINE", "BRANCH", "INSTRUCTION")]


def main():
    readme = Path("README.md")
    original = readme.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        raise SystemExit("README must contain one CI status block.")
    before, remainder = original.split(START)
    _, after = remainder.split(END)
    line, branch, instruction = coverage(Path("reports/jacoco.xml"))
    status = "✅ Passing" if os.environ["BUILD_RESULT"] == "success" else "❌ Failing"
    run = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    block = "\n".join([
        START,
        "## CI Status",
        "",
        "| Build | Line Coverage | Branch Coverage | Instruction Coverage | Workflow Run |",
        "| --- | ---: | ---: | ---: | --- |",
        f"| {status} | {line} | {branch} | {instruction} | [#{os.environ['GITHUB_RUN_NUMBER']}]({run}) |",
        "",
        f"Last updated from `{os.environ['GITHUB_REF_NAME']}` at {stamp} for commit `{os.environ['GITHUB_SHA'][:7]}`.",
        END,
    ])
    readme.write_text(before + block + after, encoding="utf-8")


if __name__ == "__main__":
    main()
