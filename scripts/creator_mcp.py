"""Read Priya's verified episode receipts, dated discovery observations and owner-authorized metrics."""

import os
import re
from datetime import date
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

import analytics_fetch
from creator_reports import CHANNEL, HANDLE, local_report, now_utc, resolve_receipt
from publish import require

SERVER = MCPServer("Priya Yadav creator reports", version="1.0.0", log_level="WARNING")
LOCAL = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
LIVE = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)


@SERVER.tool(annotations=LOCAL)
def youtube_report() -> dict[str, Any]:
    """Read Priya's first Short receipt and dated private YouTube discovery observations."""
    return local_report("youtube")


@SERVER.tool(annotations=LOCAL)
def instagram_report() -> dict[str, Any]:
    """Read Priya's first Reel receipt and dated private Instagram discovery observations."""
    return local_report("instagram")


@SERVER.tool(annotations=LIVE)
def youtube_live_metrics(start_date: str, end_date: str) -> dict[str, Any]:
    """Read Priya's verified Short via owner-authorized YouTube Analytics over inclusive ISO dates (up to one year)."""
    result = resolve_receipt("youtube")
    start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
    require(0 <= (end - start).days <= 365, "Supply an inclusive window of 1 to 366 days.")
    source = {**result, "source":"YouTube Analytics API, reports.query", "start_date":start.isoformat(), "end_date":end.isoformat()}
    if not os.getenv("PRIYA_YT_ANALYTICS_TOKEN"):
        return {**source, "status":"authorization_required", "required":["PRIYA_YT_ANALYTICS_TOKEN"], "rows":[]}
    rows = analytics_fetch.youtube(result["receipt"]["remote_id"], start, end, expected_channel=CHANNEL)
    return {**source, "status":"fetched", "fetched_at_utc":now_utc(), "rows":rows,
            "freshness":"Daily rows as returned at fetch time. YouTube may delay or revise recent data."}


@SERVER.tool(annotations=LIVE)
def instagram_live_metrics(media_id: str | None = None) -> dict[str, Any]:
    """Read lifetime Insights for Priya's verified Reel. Optionally supply its Graph media ID to skip the recent-media lookup."""
    result = resolve_receipt("instagram")
    require(media_id is None or re.fullmatch(r"[0-9]+", media_id), "Supply Meta's numeric Graph media ID for the published Reel.")
    source = {**result, "source":"Instagram Graph API, media insights", "window":"lifetime"}
    missing = [key for key in ("PRIYA_IG_INSIGHTS_TOKEN", "PRIYA_IG_ACCOUNT_ID") if not os.getenv(key)]
    if missing:
        return {**source, "status":"authorization_required", "required":missing, "rows":[]}
    rows = analytics_fetch.instagram(media_id, expected_shortcode=result["receipt"]["shortcode"], expected_username=HANDLE)
    return {**source, "status":"fetched", "fetched_at_utc":now_utc(), "rows":rows,
            "freshness":"A lifetime snapshot from Meta at fetch time. Missing metrics remain null."}


if __name__ == "__main__":
    SERVER.run(transport="stdio")
