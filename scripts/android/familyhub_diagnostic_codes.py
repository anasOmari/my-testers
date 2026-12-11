"""Output allowlisted error counts only; never retain Android log text."""
import collections
import json
import re
import subprocess
from pathlib import Path

CODES = frozenset("cancelled unknown invalid-argument deadline-exceeded not-found already-exists permission-denied resource-exhausted failed-precondition aborted out-of-range unimplemented internal unavailable data-loss unauthenticated".split())
def summarize(raw):
    counts = collections.Counter()
    for code in re.findall(r"\[firebase_functions/([a-z-]+)\]", raw):
        if code in CODES:
            counts[code] += 1
    for tag in ("UnknownHostException", "SSLHandshakeException", "SocketTimeoutException", "ConnectException"):
        count = raw.count(tag)
        if count:
            counts[tag] = count
    return dict(counts)

if __name__ == "__main__":
    result = subprocess.run(["adb", "logcat", "-d", "-v", "brief"], capture_output=True, text=True)
    Path("results/diagnostic-codes.json").write_text(json.dumps(summarize(result.stdout)))
