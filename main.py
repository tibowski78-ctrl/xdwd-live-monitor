from __future__ import annotations

import logging
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import justetf_scraping

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("xdwd-monitor")

ISIN = "IE00BJ0KDQ92"
BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="XDWD Live Monitor")

_latest: dict[str, Any] = {
    "isin": ISIN,
    "status": "connecting",
    "last": None,
    "bid": None,
    "ask": None,
    "change": None,
    "change_pct": None,
    "timestamp": None,
    "exchange": "gettex",
    "error": None,
}
_lock = threading.Lock()


def quote_worker() -> None:
    """Keep one Gettex WebSocket open and cache its latest quote."""
    while True:
        try:
            logger.info("Connecting to JustETF Gettex feed for %s", ISIN)
            for quote in justetf_scraping.iterate_live_quote(ISIN, timeout=15):
                with _lock:
                    _latest.update(
                        status="live",
                        last=quote.last,
                        bid=quote.bid,
                        ask=quote.ask,
                        change=quote.day_to_day,
                        change_pct=quote.day_to_day_percentage,
                        timestamp=quote.timestamp.isoformat(),
                        exchange=quote.exchange,
                        error=None,
                    )
        except Exception as exc:
            logger.warning("Quote feed unavailable: %s", exc)
            with _lock:
                _latest["status"] = "reconnecting"
                _latest["error"] = str(exc)[:240]
            time.sleep(8)


@app.on_event("startup")
def start_quote_worker() -> None:
    threading.Thread(target=quote_worker, name="gettex-feed", daemon=True).start()


@app.get("/")
def home() -> FileResponse:
    return FileResponse(BASE_DIR / "index.html")


@app.get("/api/quote")
def get_quote() -> dict[str, Any]:
    with _lock:
        result = dict(_latest)
    result["server_time"] = datetime.now(timezone.utc).isoformat()
    return result


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
