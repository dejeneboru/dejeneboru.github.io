#!/usr/bin/env python3
"""Builds the public Boundseal page: fills the contact into index.template.html and writes index.html.

    python3 build.py

How people reach you is set below. If FORM_URL is set (for example a Google Form), the page links to it
and the address does not appear at all. Otherwise the address is written into the page scrambled and
only shown when a visitor clicks "Show email address", which keeps most address-collecting bots out.
With JavaScript off, the address is spelled out as "name [at] host [dot] com" instead.
"""
import base64
import html
import pathlib
import sys

CONTACT = "dejene.boru@gmail.com"
FORM_URL = ""

here = pathlib.Path(__file__).resolve().parent


def contact_block():
    if FORM_URL:
        return f'<a class="button primary" href="{html.escape(FORM_URL)}">Request the readiness review</a>'
    if not CONTACT:
        sys.exit("build.py: set CONTACT or FORM_URL")
    # Reversed, then base64: not in the page in readable form, and no "@" or "mailto:" for a bot to find.
    scrambled = base64.b64encode(CONTACT[::-1].encode()).decode()
    # Without JavaScript: the address spelled out, so a person can type it but a simple scraper does not match it.
    user, host = CONTACT.split("@")
    spelled = html.escape(f"{user} [at] {host.replace('.', ' [dot] ')}") + " (replace [at] with @ and [dot] with .)"
    return (f'<button type="button" class="button primary reveal" data-c="{scrambled}">Email to request the review</button>'
            f'<noscript><span class="noscript-contact">Email: {spelled}</span></noscript>'
            '<script>document.querySelectorAll("button.reveal").forEach(function (b) {'
            'b.addEventListener("click", function () {'
            'var a = atob(b.dataset.c).split("").reverse().join("");'
            'var l = document.createElement("a"); l.href = "mail" + "to:" + a + "?subject=Boundseal%20readiness%20review"; l.textContent = a;'
            'b.replaceWith(l); }); });</script>')


def main():
    page = (here / "index.template.html").read_text(encoding="utf-8").replace("{{CONTACT}}", contact_block())
    (here / "index.html").write_text(page, encoding="utf-8")
    print("built index.html")


if __name__ == "__main__":
    main()
