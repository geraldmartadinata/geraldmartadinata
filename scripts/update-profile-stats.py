"""Update the image-only GitHub profile README with public search stats."""
import json
import os
import re
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

USER = "geraldmartadinata"
ROOT = Path(__file__).resolve().parents[1]
ALT = re.compile(r'(src="assets/in-numbers\.svg" alt=")[^"]*(")')
API = "https://api.github.com"

def request_json(path):
    request = Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "geraldmartadinata-profile-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=30) as response:
        return json.load(response)

def validated_count(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"Invalid {label} count")
    return value

def render(count, repos, checked):
    date = f"{checked.day} {checked:%b %Y}"
    commits = f"{count:,}"
    repositories = f"{repos:,}"
    alt = (f"GitHub snapshot, {date} (WIB): {commits} public commits indexed on default branches "
           f"and {repositories} public repositories. Not a contribution-calendar total.")
    number_size = 85 if len(commits) <= 5 else 66 if len(commits) <= 7 else 51
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="390" viewBox="0 0 720 390" role="img" aria-labelledby="title">
<title id="title">{escape(alt)}</title>
<rect width="720" height="390" rx="20" fill="#181a18"/>
<g font-family="Arial, Helvetica, sans-serif">
<text x="38" y="55" font-size="19" font-weight="700" fill="#e8bf76" letter-spacing="1.7">PUBLIC WORK</text>
<text x="37" y="124" font-size="59" font-weight="700" fill="#faf3e4" letter-spacing="-3">By the numbers.</text>
<path d="M38 154H682 M374 181V296 M38 312H682" fill="none" stroke="#535447"/>
<text x="38" y="245" font-size="{number_size}" font-weight="700" fill="#e8bf76" letter-spacing="-3">{commits}</text>
<text x="404" y="245" font-size="85" font-weight="700" fill="#e8bf76" letter-spacing="-3">{repositories}</text>
<text x="40" y="285" font-size="28" font-weight="700" fill="#faf3e4">Public commits</text>
<text x="407" y="285" font-size="28" font-weight="700" fill="#faf3e4">Public repos</text>
<text x="39" y="344" font-size="21" fill="#cec2a5">Updated {date} · WIB</text>
<text x="39" y="372" font-size="18" fill="#bcb49f">Commit count covers indexed public default branches.</text>
<path d="M651 365l19 -19m-14 0h14v14" fill="none" stroke="#e8bf76" stroke-width="2.5"/>
</g>
</svg>
'''
    return svg, alt

def main():
    # is:public keeps this public card strictly public, even with Actions auth.
    query = urlencode({"q": f"author:{USER} is:public", "per_page": 1})
    search = request_json("/search/commits?" + query)
    if search.get("incomplete_results") is not False:
        raise ValueError("GitHub returned incomplete commit search; preserving the previous card")
    count = validated_count(search.get("total_count"), "commit")
    repos = validated_count(request_json(f"/users/{USER}").get("public_repos"), "repository")
    svg, alt = render(count, repos, datetime.now(ZoneInfo("Asia/Jakarta")).date())
    readme = ROOT / "README.md"
    actual = readme.read_text(encoding="utf-8")
    updated, matches = ALT.subn(lambda m: m[1] + escape(alt, quote=True) + m[2], actual)
    if matches != 1:
        raise ValueError("Expected exactly one stats image in README")
    (ROOT / "assets/in-numbers.svg").write_text(svg, encoding="utf-8")
    readme.write_text(updated, encoding="utf-8")

if __name__ == "__main__":
    main()
