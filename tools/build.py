"""Refresh the copy-paste snippet and keep the prompt in the README synchronized."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
script = (root / "recording-button.js").read_text(encoding="utf-8")
example = (root / "examples/with-playback.html").read_text(encoding="utf-8")
fragment = example.split("<!-- BEGIN EMBED -->")[1].split("<!-- END EMBED -->")[0].strip()
tag = '<script src="../recording-button.js"></script>'
assert fragment.count(tag) == 1 and '</script' not in script.lower()
fragment = fragment.replace(tag, "<script>\n" + script + "\n</script>")
(root / "embed.txt").write_text(fragment + "\n", encoding="utf-8")
readme = root / 'README.md'
if readme.exists():
    before, after = readme.read_text(encoding="utf-8").split('<!-- PROMPT -->')
    after = after.split('<!-- /PROMPT -->')[1]
    prompt = (root / 'agent-prompt.txt').read_text(encoding='utf-8')
    readme.write_text(before + '<!-- PROMPT -->\n```text\n' + prompt +
                      '```\n<!-- /PROMPT -->' + after, encoding="utf-8")
