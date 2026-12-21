"""Bake the last camera stop for browsers without WebGL."""
from io import BytesIO
from pathlib import Path
from shutil import which
from sys import argv

from PIL import Image
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "public" / "scene"
SITE = argv[1].rstrip("/") if len(argv) > 1 else "http://127.0.0.1:5173"

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=which("chromium") or which("google-chrome"))
    page = browser.new_page(viewport={"width": 1728, "height": 1080}, reduced_motion="reduce")
    page.goto(SITE + "/#about", wait_until="networkidle")
    page.wait_for_selector('main[data-mode="ready"][data-chapter="about"] .cinema canvas')
    # Leave the scroll heights alone. The live page supplies its own text and washes.
    page.add_style_tag(content="""
        main > :not(.scenery), .cinema > :not(canvas) { opacity: 0 !important; visibility: hidden !important; }
        .cinema::before, .cinema::after { content: none !important; }
    """)
    page.locator("#about-heading").wait_for(state="hidden")
    page.locator(".masthead").wait_for(state="hidden")
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
    sunset = page.screenshot()
    browser.close()

Image.open(BytesIO(sunset)).save(OUT / "still-about.webp", quality=90, method=5)
