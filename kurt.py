#!/usr/bin/env python3
"""the cashctrl contacts as a phonebook for the yealink: http://kurt.local:8000/phonebook.xml
asks cashctrl every 30 minutes. right now: http://kurt.local:8000/refresh"""
import os
import threading
import time
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cashctrl import Client
from dotenv import load_dotenv
from icecream import ic

HERE = os.path.dirname(os.path.abspath(__file__))
PHONEBOOK = os.path.join(HERE, "phonebook.xml")
PORT = int(os.environ.get("PORT", 8000))
EVERY = 30 * 60   # seconds between two looks at cashctrl
AT_MOST = 10      # seconds: asked again sooner, the answer is the one from just now
NUMBER_TYPES = ["phoneWork", "phonePrivate", "mobileWork", "mobilePrivate"]

load_dotenv(os.path.join(HERE, ".env"))  # API_KEY, ORGANIZATION, LANGUAGE
_lock = threading.Lock()
_asked, _count = 0.0, 0


def refresh():
    """cashctrl's people -> phonebook.xml. how many have a number"""
    global _asked, _count
    with _lock:
        if time.monotonic() - _asked < AT_MOST: return _count
        root = ET.Element("ProblemliIPPhoneDirectory")
        for person in Client().person.list(sort="id", dir="ASC"):
            numbers = [person[kind] for kind in NUMBER_TYPES if person[kind] is not None]
            if not numbers: continue
            entry = ET.SubElement(root, "DirectoryEntry")
            ET.SubElement(entry, "Name").text = person["name"]
            for number in numbers: ET.SubElement(entry, "Telephone").text = number.replace(" ", "")
        ET.ElementTree(root).write(PHONEBOOK + ".tmp", xml_declaration=True, encoding="utf-8")
        os.replace(PHONEBOOK + ".tmp", PHONEBOOK)  # never a half-written phonebook
        _asked, _count = time.monotonic(), len(root)
        ic("refreshed", _count)
        return _count


def keep_fresh():
    while True:
        try: refresh()
        except Exception as e: ic("cashctrl", e)
        time.sleep(EVERY)


class Handler(BaseHTTPRequestHandler):
    """the phonebook and /refresh, nothing else of this folder (the .env is in it)"""
    def log_message(self, *args): pass

    def reply(self, status, body, mime="text/plain; charset=utf-8"):
        self.send_response(status); self.send_header("Content-Type", mime); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/refresh":
            try: self.reply(200, f"{refresh()} in the phonebook\n".encode())
            except Exception as e:
                ic("cashctrl", e)
                self.reply(502, b"cashctrl does not answer: the phonebook is the one from last time\n")
        elif path == "/phonebook.xml" and os.path.exists(PHONEBOOK):
            with open(PHONEBOOK, "rb") as f: self.reply(200, f.read(), "text/xml; charset=utf-8")
        else:
            self.reply(404, b"/phonebook.xml or /refresh\n")


if __name__ == "__main__":
    threading.Thread(target=keep_fresh, daemon=True).start()
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()
