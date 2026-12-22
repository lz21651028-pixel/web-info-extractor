"""Run with a fresh interpreter after installing the wheel, outside the checkout."""

import sys
from importlib.metadata import distribution
from pathlib import Path

from web_info_extractor import core

package = distribution("web-info-extractor")
module = Path(core.__file__).resolve()
assert module.is_relative_to(Path(sys.prefix).resolve()), module
assert package.version == "0.1.0"
page = core.parse_html(
    '<title> Lab &amp; Notes </title><a href="../a">A</a>'
    '<a href="/a">duplicate</a><a href="#top">top</a><a href="b">B</a>',
    "https://example.test/day/index.html",
)
assert page.title == "Lab & Notes"
assert page.links == ("https://example.test/a", "https://example.test/day/b")
assert page.link_count == 2
print("Installed:", package.version, module)
print(page)
