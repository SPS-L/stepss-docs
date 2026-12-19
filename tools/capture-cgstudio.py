#!/usr/bin/env python3
"""Captures the CODEGEN Studio figures the documentation uses.

Driven with Playwright rather than xdotool: CG Studio loads a model through a
hidden file input, and a native file chooser cannot be filled reliably off an
Xvfb display. Playwright sets the input directly, and its viewport screenshot
is exactly the 1600x913 the existing figures use, with no window chrome to
crop off.

Every figure is taken twice, as a light/dark pair named `<figure>-light.png`
and `<figure>-dark.png`. The application follows the system theme unless its
Settings pin one, so each pass emulates the system scheme and refuses to go on
if the page shows the other theme: a server whose saved config pins a theme
would otherwise give two identical halves.
"""

import os
import pathlib
import sys
import time

from playwright.sync_api import sync_playwright

URL = os.environ.get("CGSTUDIO_URL", "http://127.0.0.1:8765/")
WORK = pathlib.Path(os.environ.get(
    "SHOT_WORK", pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / "stepss-shots"))
OUT = WORK / "shots" / "cgstudio"
EXAMPLES = pathlib.Path(__file__).resolve().parents[2] / "stepss-cg-studio" / "examples"
VIEWPORT = {"width": 1600, "height": 913}

OUT.mkdir(parents=True, exist_ok=True)


def wait_modal(page, overlay="modal-overlay"):
    """The overlay is shown by dropping a class, which Playwright's visibility
    check does not always settle on; poll the class itself instead."""
    page.wait_for_function(
        "id => !document.getElementById(id).classList.contains('hidden')",
        arg=overlay,
        timeout=15000,
    )


def shot(page, name, scheme):
    path = OUT / f"{name}-{scheme}.png"
    page.screenshot(path=str(path))
    print(f"  {path.name}")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for scheme in ("light", "dark"):
            capture(browser, scheme)
        browser.close()


def capture(browser, scheme):
    """Every figure in one theme, in a fresh page so nothing carries over."""
    page = browser.new_page(viewport=VIEWPORT, device_scale_factor=1,
                            color_scheme=scheme)
    page.goto(URL, wait_until="networkidle")
    page.wait_for_selector("#palette-tree .pal-cat, #palette-tree", timeout=30000)
    shown = page.evaluate("document.documentElement.dataset.theme")
    if shown != scheme:
        sys.exit(f"CG Studio shows the {shown} theme with the system set to {scheme}: "
                 "set Theme to System in its Settings, or start it with a fresh config.")
    time.sleep(2)

    # --- the New-model type picker -------------------------------------
    page.click("#btn-new")
    wait_modal(page)
    time.sleep(1)
    shot(page, "cg-studio-new-model", scheme)
    page.click("#modal-cancel")
    time.sleep(1)

    # --- the editor, on the shipped VFD load model ----------------------
    page.set_input_files("#file-input-dsl", str(EXAMPLES / "inj_vfd_load.txt"))
    page.wait_for_function(
        "() => document.querySelectorAll('#drawflow .drawflow-node').length > 5",
        timeout=30000,
    )
    time.sleep(3)
    page.click("#btn-fit")
    time.sleep(2)
    shot(page, "cg-studio-editor", scheme)

    # --- an inspector on a selected block -------------------------------
    node = page.query_selector("#drawflow .drawflow-node")
    if node:
        node.click()
        time.sleep(1.5)
        shot(page, "cg-studio-inspector", scheme)

    # --- the %parameters metadata table ---------------------------------
    page.click("#meta-tabs >> text=%parameters")
    time.sleep(1.5)
    shot(page, "cg-studio-parameters", scheme)
    page.click("#meta-tabs >> text=%data")
    time.sleep(1)

    # --- Check Model, with the Issues panel open ------------------------
    page.click("#btn-check")
    time.sleep(2)
    if page.query_selector("#issues-wrap.collapsed"):
        page.click("#issues-header")
        time.sleep(1.5)
    shot(page, "cg-studio-check", scheme)

    # --- the Settings modal ---------------------------------------------
    page.click("#btn-settings")
    wait_modal(page, "settings-overlay")   # its own overlay, not #modal-overlay
    time.sleep(1.5)
    shot(page, "cg-studio-settings", scheme)

    page.close()


if __name__ == "__main__":
    sys.exit(main())
