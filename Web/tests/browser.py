"""Exercise the local PDF worker and JSON export using synthetic documents."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io, json, os, threading
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from reportlab.pdfgen.canvas import Canvas


def pdf(n, content):
    buf = io.BytesIO()
    doc = Canvas(buf)
    for _ in range(n):
        doc.drawString(40, 700, content)
        doc.showPage()
    doc.save()
    return dict(name="example.pdf", mimeType="application/pdf", buffer=buf.getvalue())


def test_application():
    folder = Path(__file__).resolve().parents[1] / "dist"
    handler = partial(SimpleHTTPRequestHandler, directory=str(folder))
    with (
        ThreadingHTTPServer(("127.0.0.1", 0), handler) as server,
        sync_playwright() as pw,
    ):
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        try:
            page = browser.new_page()
            page.set_default_timeout(10000)
            errors = []
            requests = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda r: requests.append(r.url))
            origin = f"http://127.0.0.1:{server.server_port}/"
            page.goto(origin)
            for doc, msg in [(pdf(1, ""), "OCR"), (pdf(151, "Text"), "150 pages")]:
                page.set_input_files("#file", doc)
                expect(page.locator("#msg")).to_contain_text(msg)
            page.set_input_files(
                "#file",
                pdf(
                    1,
                    "We propose the Delta Ridge Optimizer. The population is initialized uniformly.",
                ),
            )
            expect(page.locator("#report")).to_be_visible()
            with page.expect_download() as save:
                page.click("#save")
            record = json.loads(save.value.path().read_text())
            assert set(record["decisions"]) == {f"N{i}" for i in range(6)}
            assert record["decisions"]["N3"] != "supported"
            page.goto(origin)
            page.click("#demo")
            expect(page.locator("#report")).to_be_visible()
            assert not errors, errors
            assert all(u.startswith((origin, "blob:", "data:")) for u in requests), (
                requests
            )
        finally:
            browser.close()
            server.shutdown()
    print("Passed local PDF extraction, rejection, JSON export and RIME display.")


if __name__ == "__main__":
    test_application()
