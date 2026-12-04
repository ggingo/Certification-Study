#!/usr/bin/env python3
"""Convert the attributed upstream GH-100 Markdown questions to quiz JSON."""
import argparse
import json
import re
from pathlib import Path


ROOT = Path(__file__).parent
SOURCE_DIR = ROOT / "courses" / "admin-source" / "questions"
OUTPUT = ROOT / "courses" / "admin.json"


def yaml_string(value):
    value = value.strip()
    if value.startswith('"'):
        return json.loads(value)
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    return value


def parse_question(path):
    text = path.read_text(encoding="utf-8")
    match = re.fullmatch(r"---\s*\n(.*?)\n---\s*\n(.*)", text, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: missing YAML front matter")

    metadata = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"{path}: invalid front matter line {line!r}")
        metadata[key.strip()] = yaml_string(value)

    question = metadata.get("question")
    documentation = metadata.get("documentation")
    if not question or not documentation:
        raise ValueError(f"{path}: missing question or documentation URL")

    options = []
    notes = []
    references = []
    for line in match.group(2).splitlines():
        option = re.match(r"^\s*-\s+\[([ xX])\]\s+(.*?)\s*$", line)
        if option:
            options.append({
                "text": option.group(2),
                "correct": option.group(1).lower() == "x",
            })
        elif line.lstrip().startswith(">"):
            note = line.lstrip()[1:].strip()
            if note:
                if options:
                    notes.append(f"Note on “{options[-1]['text']}”: {note}")
                else:
                    references.append(note)
        elif line.strip():
            raise ValueError(f"{path}: unsupported question content {line!r}")

    correct_count = sum(option["correct"] for option in options)
    if len(options) < 2 or not correct_count:
        raise ValueError(f"{path}: expected answer options with a correct answer")

    explanation_parts = []
    if references:
        explanation_parts.append("Additional references:\n" + "\n".join(references))
    if notes:
        explanation_parts.extend(notes)

    return {
        "question": question,
        "type": "multiple" if correct_count > 1 else "single",
        "options": options,
        "explanation": "\n".join(explanation_parts) or None,
        "source": documentation,
        "course": "admin",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=SOURCE_DIR)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    files = sorted(args.source_dir.glob("question-*.md"))
    if not files:
        parser.error(f"no question-*.md files found in {args.source_dir}")

    questions = [parse_question(path) for path in files]
    if len({question["question"] for question in questions}) != len(questions):
        raise ValueError("duplicate question text in the source files")
    args.output.write_text(json.dumps(questions, indent=2, ensure_ascii=False) + "\n")
    print(f"Imported {len(questions)} questions from {args.source_dir} into {args.output}")


if __name__ == "__main__":
    main()
