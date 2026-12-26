#!/usr/bin/env python3
"""Serve the repository locally with byte-range support for Lia timing review."""

from __future__ import annotations

import mimetypes
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


class RangeRequestHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *args: object, **kwargs: object) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        path = Path(self.translate_path(urlsplit(self.path).path))
        if path.is_dir():
            index = path / "index.html"
            if index.is_file():
                path = index
            else:
                self.send_error(404, "File not found")
                return None
        if not path.is_file():
            self.send_error(404, "File not found")
            return None

        size = path.stat().st_size
        start, end, status = 0, size - 1, 200
        range_header = self.headers.get("Range")
        if range_header:
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header.strip())
            if not match:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None
            left, right = match.groups()
            if left:
                start = int(left)
                if right:
                    end = min(int(right), size - 1)
            else:
                suffix = int(right or 0)
                if suffix <= 0:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return None
                start = max(0, size - suffix)
            if start >= size or end < start:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None
            status = 206

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", mimetypes.guess_type(str(path))[0] or "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        self._range = (start, length)
        file = path.open("rb")
        file.seek(start)
        return file

    def copyfile(self, source, outputfile) -> None:
        _, remaining = getattr(self, "_range", (0, None))
        while remaining is None or remaining > 0:
            chunk = source.read(64 * 1024 if remaining is None else min(64 * 1024, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            if remaining is not None:
                remaining -= len(chunk)


if __name__ == "__main__":
    address = ("127.0.0.1", 8765)
    print(f"Serving RSEE from http://{address[0]}:{address[1]}/")
    ThreadingHTTPServer(address, RangeRequestHandler).serve_forever()
