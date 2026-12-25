"""Publish only a known coding state and a recognized VS Code language."""
from pathlib import Path
import re
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from xml.sax.saxutils import escape

URL = "https://readmewidgets.dev/hiraken0427/nowcoding?v=1"
LANGUAGES = {name.casefold(): name for name in (
    "C", "C++", "C#", "Python", "Rust", "JavaScript", "TypeScript", "Java",
    "Go", "Ruby", "PHP", "Swift", "Kotlin", "HTML", "CSS", "SCSS", "JSON",
    "YAML", "TOML", "XML", "Markdown", "SQL", "Shell", "PowerShell", "Lua",
    "Dart", "Vue", "Dockerfile", "R", "MATLAB", "Plain Text", "CMake",
    "CUDA", "LaTeX", "Verilog", "SystemVerilog", "VHDL", "Bash", "F#",
)}
LANGUAGES.update({"cpp": "C++", "csharp": "C#", "plaintext": "Plain Text",
                  "shellscript": "Shell", "javascriptreact": "JavaScript (JSX)",
                  "typescriptreact": "TypeScript (TSX)", "jsonc": "JSON",
                  "cuda-cpp": "CUDA C++", "fsharp": "F#"})


def status(data):
    root = ElementTree.fromstring(data)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Unexpected widget format")
    lines = [text.strip().casefold() for text in root.itertext() if text.strip()]
    if "coding actively" in lines:
        for line in lines:
            fields = re.split(r"\s*[•·|]\s*", line)
            if len(fields) >= 2 and fields[0] == "vs code":
                return "Coding Actively", LANGUAGES.get(fields[1], "")
        return "Coding Actively", ""
    if any(line in ("idle", "offline", "not coding", "currently idle",
                    "not coding right now", "away", "coding idle") for line in lines):
        return "Not Coding", ""
    tags = ("text", "foreignObject", "path", "image", "div", "span", "title", "desc")
    counts = {tag: len(root.findall(".//{*}" + tag)) for tag in tags}
    print(f"::warning::Unrecognized widget layout {counts}, {len(lines)} strings")
    return "Status Unavailable", ""


def render(state, language):
    y = 27 if language else 37
    detail = (f'<text x="80" y="48" fill="#9aa5ce" font-size="12">{escape(language)}</text>'
              if language else "")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="320" height="64" viewBox="0 0 320 64">
  <rect width="320" height="64" rx="8" fill="#1a1b26"/>
  <rect x="16" y="8" width="48" height="48" rx="5" fill="#2b3035"/>
  <path d="M34 26l-6 6 6 6m12-12 6 6-6 6m-4-15-4 18" fill="none" stroke="#7aa2f7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <g font-family="Segoe UI, Arial, sans-serif">
    <text x="80" y="{y}" fill="#c0caf5" font-size="14" font-weight="bold">{escape(state)}</text>
    {detail}
  </g>
</svg>
'''


if __name__ == "__main__":
    try:
        request = Request(URL, headers={"User-Agent": "hiraken0427-profile-card/1.0"})
        with urlopen(request, timeout=20) as response:
            state, language = status(response.read(1_000_000))
    except (OSError, ElementTree.ParseError, ValueError):
        print("::warning::Could not read the coding widget")
        state, language = "Status Unavailable", ""
    if state == "Status Unavailable":
        print("::warning::No recognized coding state")
    Path("vscode.svg").write_text(render(state, language), encoding="utf-8")
