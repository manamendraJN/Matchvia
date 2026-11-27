"""Landing page, For venues page and the Floodlight design rules."""

import re
from pathlib import Path

import pytest
from django.conf import settings
from django.urls import reverse

pytestmark = pytest.mark.django_db

TEMPLATE_DIRS = ["templates", "accounts", "bookings", "venues", "teams", "adminpanel", "core"]


def test_landing_tells_the_story_and_keeps_search_first(client):
    html = client.get(reverse("home")).content.decode()
    # Scene 1: the hook, with the search form inside the hero.
    assert "Book your court." in html
    assert 'id="find"' in html
    assert f'action="{reverse("search")}"' in html
    assert html.index('id="find"') < html.index("No more calling around.")
    # Scenes 2 to 5.
    for text in (
        "No more calling around.",
        "Two sides of every game.",
        "Built for match night.",
        "I want to play.",
        "I run a venue.",
    ):
        assert text in html
    assert reverse("for_venues") in html


def test_for_venues_page(client):
    response = client.get(reverse("for_venues"))
    assert response.status_code == 200
    html = response.content.decode()
    assert "Run every court" in html
    assert reverse("manage:create") in html
    assert "Live in six steps." in html


def test_display_font_is_self_hosted_and_preloaded(client):
    html = client.get(reverse("home")).content.decode()
    assert "vendor/fonts/unbounded-var-latin.woff2" in html
    assert "fonts.googleapis.com" not in html
    fonts = Path(settings.BASE_DIR) / "static" / "vendor" / "fonts"
    for name in ("unbounded-var-latin.woff2", "onest-var-latin.woff2"):
        assert (fonts / name).stat().st_size > 10_000
    assert (fonts / "OFL-Unbounded.txt").exists()
    assert (fonts / "OFL-Onest.txt").exists()


def test_no_inline_style_attributes_in_templates():
    """The CSP has no 'unsafe-inline' for styles, so style="..." would be silently ignored."""
    offenders = []
    for root in TEMPLATE_DIRS:
        for path in (Path(settings.BASE_DIR) / root).rglob("*.html"):
            if re.search(r"\sstyle=\"", path.read_text(encoding="utf-8")):
                offenders.append(str(path))
    assert offenders == []


def test_scroll_scenes_read_without_motion():
    """Scene defaults are the final state; motion is only added for browsers that support it."""
    css = (Path(settings.BASE_DIR) / "assets" / "tailwind.css").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion: no-preference)" in css
    assert "@supports (animation-timeline: scroll())" in css
    assert re.search(r"\.turn-slot \{\s*opacity: 1;", css)
