#!/usr/bin/env python3
"""Check executable inline JavaScript in the Control Center HTML with Node."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys


class InlineScripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts = []
        self._capture = False
        self._executable = False
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "script":
            return
        attrs = dict(attrs)
        self._capture = "src" not in attrs
        self._executable = attrs.get("type", "").lower() not in (
            "application/json", "application/ld+json", "importmap",
        )
        self._parts = []

    def handle_data(self, data):
        if self._capture:
            self._parts.append(data)

    def handle_entityref(self, name):
        if self._capture:
            self._parts.append(f"&{name};")

    def handle_charref(self, name):
        if self._capture:
            self._parts.append(f"&#{name};")

    def handle_endtag(self, tag):
        if tag.lower() == "script" and self._capture:
            if self._executable:
                self.scripts.append("".join(self._parts))
            self._capture = False


def executable_inline_scripts(html):
    parser = InlineScripts()
    parser.feed(html)
    parser.close()
    return parser.scripts


def check_html(path, node="node"):
    scripts = executable_inline_scripts(Path(path).read_text(encoding="utf-8"))
    if not scripts:
        raise ValueError("No executable inline JavaScript found")
    for index, script in enumerate(scripts, 1):
        result = subprocess.run([node, "--check", "-"], input=script, text=True,
                                capture_output=True, encoding="utf-8")
        if result.returncode:
            raise ValueError(f"Inline script {index} has invalid JavaScript:\n{result.stderr.strip()}")
    return len(scripts)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("tools/control-center.html")
    try:
        count = check_html(path)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Control Center JavaScript check failed: {exc}", file=sys.stderr)
        return 1
    print(f"Control Center JavaScript syntax PASS ({count} executable inline script(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
