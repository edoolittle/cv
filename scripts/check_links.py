"""Audit external PDF destinations once, retaining every edition and page."""
import argparse
import collections
import concurrent.futures
import csv
from datetime import date
import html
import http.client
import ipaddress
import os
from pathlib import Path
import re
import socket
import threading
import time
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit

import pymupdf as pdf

from check_layout import EDITIONS

DOI_HOSTS = {"doi.org", "dx.doi.org", "www.doi.org"}
REDIRECTS = {301, 302, 303, 307, 308}
LIMITS = collections.defaultdict(lambda: threading.Semaphore(2))


def collect(paths):
    targets = collections.defaultdict(lambda: collections.defaultdict(set))
    for path in paths:
        with pdf.open(path) as doc:
            count = 0
            for page in doc:
                for link in page.get_links():
                    if link["kind"] == pdf.LINK_GOTO:
                        continue
                    # A missing scheme may turn an intended URL into a file action.
                    raw = link.get("uri") or link.get("file") or "(empty destination)"
                    targets[raw][path.name].add(page.number + 1)
                    count += 1
            if not count:
                raise ValueError(f"No external links found in {path.name}")
    return targets


def parse(url):
    if any(ord(c) < 32 for c in url) or "\\" in url:
        raise ValueError("invalid URL characters")
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("missing or unsupported web scheme")
    if parts.username is not None or parts.port not in (None, 80, 443):
        raise ValueError("credentials or nonstandard port")
    if parts.hostname in DOI_HOSTS:
        doi = unquote(parts.path[1:])
        if not re.fullmatch(r"10\.[0-9]{4,9}/\S+", doi):
            raise ValueError("malformed DOI")
    return parts


def public_socket(address, timeout, source_address=None):
    # Pin the connection to the checked address, retaining the original
    # hostname for the HTTP Host header, SNI and certificate verification.
    host, port = address
    addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    for info in sorted(addresses, key=lambda a: a[0] != socket.AF_INET):
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_global and not ip.is_multicast:
            return socket.create_connection((str(ip), port), timeout, source_address)
    raise OSError("no public destination")


def request(parts):
    host = parts.hostname.encode("idna").decode("ascii")
    cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    target = quote(parts.path or "/", safe="/:;@!$&'()*+,=-._~%")
    if parts.query:
        target += "?" + quote(parts.query, safe="/?:;@!$&'()*+,=-._~%")
    with LIMITS[host]:
        conn = cls(host, parts.port, timeout=8)
        conn._create_connection = public_socket
        try:
            # Some sites reject HEAD. Read GET headers only, including for videos.
            conn.request("GET", target, headers={
                "User-Agent": "CV-Link-Check/1.0 (+https://github.com/edoolittle/cv)",
                "Accept": "text/html,application/pdf,*/*",
                "Connection": "close",
            })
            with conn.getresponse() as response:
                return response.status, response.getheader("Location")
        finally:
            conn.close()


def fetch(parts):
    for attempt in range(2):
        try:
            result = request(parts)
            if result[0] not in {404, 410, 500, 502, 503, 504} or attempt:
                return result
        except (OSError, http.client.HTTPException):
            if attempt:
                raise
        time.sleep(1)


def check(url, offline=False):
    if url.lower().startswith("mailto:"):
        if re.fullmatch(r"mailto:[^@\s?]+@[^@\s?]+\.[^@\s?]+", url, re.I):
            return "syntax only", "email"
        return "broken", "malformed email link"
    seen = set()
    resolved = False
    for hop in range(9):
        prefix = "DOI resolved; " if resolved else ""
        try:
            url = urldefrag(url).url
            parts = parse(url)
            if offline:
                return "syntax only", "offline"
            if url in seen:
                return "review", prefix + "redirect loop or cookies required"
            seen.add(url)
            status, location = fetch(parts)
            doi = parts.hostname in DOI_HOSTS
            detail = f"{parts.hostname} HTTP {status}"
            if status in REDIRECTS and location:
                url = urljoin(url, location)
                if doi and urlsplit(url).hostname not in DOI_HOSTS:
                    resolved = True
                continue
            if status in {404, 410}:
                if doi:
                    return "broken", "DOI not found at resolver: " + detail
                return "broken", prefix + detail
            if 200 <= status < 300:
                return "ok", prefix + detail
            return "review", prefix + detail
        except UnicodeError:
            return "review", prefix + "invalid encoding"
        # Certificate verification failures inherit from both OSError and ValueError.
        except (OSError, http.client.HTTPException) as exc:
            return "review", prefix + type(exc).__name__
        except ValueError as exc:
            return ("review" if hop else "broken"), prefix + str(exc)
    return "review", "redirect limit exceeded"


def locations(refs):
    return "; ".join(f"{name} p. {', '.join(map(str, sorted(pages)))}"
                     for name, pages in sorted(refs.items()))


def load_verified(path=Path(__file__).with_name("verified_links.csv")):
    """Only explicit human reviews can change this baseline."""
    verified = {}
    with path.open(encoding="utf8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["url", "expected_review", "checked_on", "evidence"]:
            raise ValueError(f"Invalid review columns in {path}")
        for row in reader:
            url = row["url"]
            if None in row or not all(row.values()) or url in verified:
                raise ValueError(f"Invalid or duplicate review at {path}:{reader.line_num}")
            parse(url)
            date.fromisoformat(row["checked_on"])
            verified[url] = row
    return verified


def classify(results, verified):
    """Apply the baseline after network checks, never as a URL skip list."""
    output = {}
    for url, (state, detail) in results.items():
        record = verified.get(url)
        if record and state in {"review", "broken"}:
            expected = record["expected_review"]
            if state == "review" and detail == expected:
                state = "verified"
                detail += f" ({record['evidence']}, {record['checked_on']})"
            else:
                detail += f" (previously: {expected})"
        output[url] = (state, detail)
    return output


def report(results, targets):
    counts = collections.Counter(state for state, _ in results.values())
    dois = sum(bool(re.match(r"https?://(?:(?:dx|www)\.)?doi\.org/", url, re.I))
               for url in results)
    summary = ["## CV link audit", "", f"{len(results)} destinations ({dois} DOI links). " +
               ", ".join(f"{n} {s}" for s, n in sorted(counts.items())) + ".", ""]
    details = []
    for url, (state, why) in sorted(results.items(), key=lambda item: item[1][0]):
        message = f"{state}: {why} | {locations(targets[url])} | {url}"
        safe = html.escape(message).replace("\n", " ").replace("\r", " ")
        details.append(safe)
        if state in {"broken", "review"}:
            summary.append(safe)
    if counts["broken"] or counts["review"]:
        print(f"::warning title=CV link audit::{counts['broken']} broken, "
              f"{counts['review']} to review. See the job summary for pages and URLs.")
    for name, lines in (("link-report.md", summary[:4] + details),
                        (os.getenv("GITHUB_STEP_SUMMARY"), summary)):
        if name:
            Path(name).write_text("\n".join(lines[:4]) + "<pre>\n" +
                                  "\n".join(lines[4:]) + "\n</pre>\n", encoding="utf8")
    print(summary[2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="check syntax without web requests")
    parser.add_argument("--strict", action="store_true", help="fail on broken links")
    args = parser.parse_args()
    verified = load_verified()
    targets = collect(map(Path, EDITIONS))
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        results = dict(zip(targets, pool.map(lambda url: check(url, args.offline), targets)))
    results = classify(results, verified)
    report(results, targets)
    return int(args.strict and any(state == "broken" for state, _ in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())
