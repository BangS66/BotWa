
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
import re
import time
import os
import sys
from datetime import datetime, timedelta
import logging

# A robust regex that matches international phone numbers with optional spaces or hyphens
PHONE_REGEX = re.compile(r"(\+\d{1,3}[\s-]?\d[\d\s-]{4,}\d)")

# ======================================================
# FIX PLAYWRIGHT PATH UNTUK PYINSTALLER (SOLUSI FINAL)
# ======================================================

def fix_playwright_browser_path():
    if getattr(sys, 'frozen', False):
        # Lokasi folder dist/WhatsAppExtractor/playwright/.local-browsers
        base = sys._MEIPASS if hasattr(sys, "_MEIPASS") else os.path.dirname(sys.executable)
        browser_path = os.path.join(base, "playwright", ".local-browsers")
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = browser_path
    else:
        # Mode development normal → pakai default browser
        pass

fix_playwright_browser_path()

class WhatsAppExtractor:
    # Fragile selectors
    PANE_SIDE_SELECTOR = "#pane-side"
    CHAT_ITEM_SELECTOR = "#pane-side ._2wP_Y, #pane-side div[role='row'], #pane-side ._8nE1Y"
    GROUP_MEMBER_SELECTOR = "div[role='listitem']"

    def __init__(self):
        self.play = None
        self.browser = None
        self.page = None

    def login(self):
        # Start Playwright and open Chromium (visible) so user can scan QR
        self.play = sync_playwright().start()
        # persistent context could be used to keep session; for simplicity we open a browser window
        self.browser = self.play.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        self.page.goto("https://web.whatsapp.com")
        # wait until the QR canvas appears (user has to scan)
        try:
            self.page.wait_for_selector("canvas", timeout=0)
        except PWTimeout:
            pass

    def wait_logged_in(self):
        # Wait for an element that exists only after login (the chats pane). This selector may change.
        try:
            self.page.wait_for_selector("div[role='grid'], #pane-side", timeout=0)
        except PWTimeout:
            pass

    def _normalize_phone(self, raw):
        # Remove spaces and hyphens
        p = re.sub(r"[\s\-()]", "", raw)
        # Ensure it starts with +
        if not p.startswith("+"):
            # try to detect leading 0 (local ID) and convert to +62 if looks Indonesian
            if p.startswith("0"):
                p = "+62" + p[1:]
        return p

    def _parse_date(self, date_str):
        if date_str == "Yesterday":
            return datetime.now() - timedelta(days=1)
        elif "/" in date_str:
            try:
                return datetime.strptime(date_str, "%m/%d/%Y")
            except ValueError:
                return datetime.strptime(date_str, "%d/%m/%Y")
        elif ":" in date_str:
            return datetime.now()
        return None

    def scan_all_chats(self, date_from=None, max_scrolls=200):
        contacts = []
        seen = set()

        self.page.wait_for_selector(self.PANE_SIDE_SELECTOR, timeout=10000)

        last_count = 0
        for _ in range(max_scrolls):
            items = self.page.query_selector_all(self.CHAT_ITEM_SELECTOR)
            if not items:
                # fallback generic items
                items = self.page.query_selector_all(f"{self.PANE_SIDE_SELECTOR} *")

            for item in items:
                try:
                    text = item.text_content() or ""

                    if date_from:
                        try:
                            item_date_str = item.query_selector("span[aria-label]").inner_text()
                            item_date = self._parse_date(item_date_str)
                            if item_date and item_date < datetime.strptime(date_from, "%Y-%m-%d"):
                                return contacts
                        except Exception:
                            pass

                    for m in PHONE_REGEX.findall(text):
                        phone = self._normalize_phone(m)
                        if phone not in seen:
                            seen.add(phone)
                            contacts.append({"phone": phone, "chat": text.strip()[:120]})
                except Exception:
                    logging.exception("Failed to parse item")

            try:
                self.page.evaluate("document.querySelector('#pane-side').scrollBy(0, 800)")
            except Exception:
                self.page.keyboard.press("PageDown")

            time.sleep(0.6)
            if len(seen) == last_count:
                break
            last_count = len(seen)

        return contacts

    def scan_group_members(self):
        contacts = []
        seen = set()

        # User needs to manually open the group info pane
        # A more advanced implementation could automate this

        try:
            self.page.wait_for_selector(self.GROUP_MEMBER_SELECTOR, timeout=10000)

            members = self.page.query_selector_all(self.GROUP_MEMBER_SELECTOR)

            for member in members:
                text = member.text_content() or ""
                for m in PHONE_REGEX.findall(text):
                    phone = self._normalize_phone(m)
                    if phone not in seen:
                        seen.add(phone)
                        contacts.append({"phone": phone, "chat": "Group Member"})

        except Exception as e:
            raise Exception("Could not find group members. Please make sure you have opened a group's info pane before scanning.")

        return contacts
