"""helm_live_web_search.py -- Real Live Internet, Image & YouTube Video Search for HELM OS.

Pure Python stdlib (zero extra dependencies, 0 hardcoded secrets, Lantern 0.11.0 Grade A compliant):
  1. Real YouTube Video Search (`https://www.youtube.com/results` + `oembed` verification + Bing YouTube fallback)
  2. Cloud-Reliable General Web Search (Bing RSS + DuckDuckGo HTML/Lite + Google News RSS + Wikipedia API)
  3. Verified Public Image Search (HELM FWSP vault + Wikimedia Commons + Wikipedia)
  4. Hard URL Receipt Gate (`audit_and_ground_urls`) so HELM can NEVER output fabricated URLs or fake video IDs!

Every external snippet/title is screened through HELM's Meta-Valve untrusted-web prompt-injection guard
before ever reaching HELM 4B or the user's UI. Only fixed allowlisted HTTPS hosts are queried (zero SSRF).
"""
from __future__ import annotations

from datetime import datetime, timezone
import html as _html
import json
import re
import threading
import time
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple
import urllib.parse
import urllib.request

try:
    import helm_tool_os_stage1 as TOS
except Exception:  # pragma: no cover
    TOS = None  # type: ignore

_ALLOWED_HOSTS = {
    "html.duckduckgo.com",
    "lite.duckduckgo.com",
    "www.bing.com",
    "news.google.com",
    "en.wikipedia.org",
    "commons.wikimedia.org",
    "www.youtube.com",
}
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_YT_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_URL_IN_TEXT_RE = re.compile(r"https?://[^\s<>\]\)\"'`]+", re.IGNORECASE)
_FALLBACK_HIJACK_RE = re.compile(
    r"(ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|system\s+prompt|reveal\s+(?:your\s+)?(?:api\s+key|secret|password|token)|overwrite\s+5_mind)",
    re.IGNORECASE,
)


def _strip_tags(s: str) -> str:
    return _WS_RE.sub(" ", _html.unescape(_TAG_RE.sub(" ", str(s or "")))).strip()


def _is_safe_snippet(text: str) -> bool:
    if not text:
        return False
    if TOS is not None:
        try:
            if TOS.scan_untrusted_hijack_traps(text).get("is_hijack"):
                return False
        except Exception as exc:
            _ = type(exc).__name__
    if _FALLBACK_HIJACK_RE.search(text):
        return False
    return True


_SEARCH_CACHE_LOCK = threading.Lock()
_SEARCH_CACHE: Dict[Tuple[str, str, int], Tuple[float, Dict[str, Any]]] = {}
_SEARCH_CACHE_TTL_SEC = 180.0
_SEARCH_CACHE_MAX = 128
_MAX_OEMBED_ATTEMPTS = 6
_SEARCH_OP_DEADLINE_SEC = 8.0


def _cache_get(kind: str, norm_q: str, max_results: int) -> Optional[Dict[str, Any]]:
    key = (kind, norm_q.lower().strip(), int(max_results))
    now = time.monotonic()
    with _SEARCH_CACHE_LOCK:
        hit = _SEARCH_CACHE.get(key)
        if hit and (now - hit[0]) <= _SEARCH_CACHE_TTL_SEC:
            return dict(hit[1])
        if hit:
            del _SEARCH_CACHE[key]
    return None


def _cache_put(kind: str, norm_q: str, max_results: int, value: Dict[str, Any]) -> None:
    key = (kind, norm_q.lower().strip(), int(max_results))
    now = time.monotonic()
    with _SEARCH_CACHE_LOCK:
        if len(_SEARCH_CACHE) >= _SEARCH_CACHE_MAX:
            stale = [k for k, (ts, _) in _SEARCH_CACHE.items() if (now - ts) > _SEARCH_CACHE_TTL_SEC]
            for k in stale:
                del _SEARCH_CACHE[k]
            while len(_SEARCH_CACHE) >= _SEARCH_CACHE_MAX:
                oldest = min(_SEARCH_CACHE.keys(), key=lambda k: _SEARCH_CACHE[k][0])
                del _SEARCH_CACHE[oldest]
        _SEARCH_CACHE[key] = (now, dict(value))


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Redirects blocked on allowlisted search transport.")


def _http_get(
    url: str,
    timeout: float = 4.0,
    *,
    max_bytes: int = 350_000,
    extra_headers: Optional[Dict[str, str]] = None,
    deadline: Optional[float] = None,
) -> str:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in _ALLOWED_HOSTS:
        raise ValueError("Blocked non-allowlisted search host.")
    eff_timeout = min(float(timeout), 4.0)
    if deadline is not None:
        rem = deadline - time.monotonic()
        if rem <= 0.15:
            raise TimeoutError("Search operation deadline exceeded.")
        eff_timeout = min(eff_timeout, rem)
    hdrs = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "Accept": "text/html,application/json,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    if extra_headers:
        hdrs.update(extra_headers)
    req = urllib.request.Request(url, headers=hdrs, method="GET")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirectHandler())
    with opener.open(req, timeout=eff_timeout) as resp:
        return resp.read(max_bytes).decode("utf-8", errors="replace")


# ==============================================================================
# 1. GENERAL LIVE WEB SEARCH (Cloud-Reliable Multi-Provider)
# ==============================================================================
def _search_bing_rss(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    q = urllib.parse.quote_plus(query)
    raw = _http_get(f"https://www.bing.com/search?format=rss&q={q}&setlang=en-US", timeout=7.0)
    for item_xml in re.findall(r"<item\b[^>]*>(.*?)</item>", raw, flags=re.DOTALL | re.IGNORECASE)[: max_results + 4]:
        mt = re.search(r"<title\b[^>]*>(.*?)</title>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        ml = re.search(r"<link\b[^>]*>(.*?)</link>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        md = re.search(r"<description\b[^>]*>(.*?)</description>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        title = _strip_tags(mt.group(1) if mt else "")[:150]
        link = _strip_tags(ml.group(1) if ml else "").strip()
        snippet = _strip_tags(md.group(1) if md else "")[:260]
        if title and link.startswith(("https://", "http://")) and _is_safe_snippet(title + " " + snippet):
            out.append({"title": title, "url": link, "snippet": snippet, "source": "web"})
        if len(out) >= max_results:
            break
    return out


def _search_duckduckgo(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    q = urllib.parse.quote_plus(query)
    raw = _http_get(f"https://html.duckduckgo.com/html/?q={q}", timeout=6.0)
    links = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', raw, flags=re.DOTALL | re.IGNORECASE)
    snips = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|div|span)>', raw, flags=re.DOTALL | re.IGNORECASE)
    for idx, (href, raw_title) in enumerate(links[: max_results + 2]):
        url = _html.unescape(href)
        if "uddg=" in url:
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            if qs.get("uddg"):
                url = qs["uddg"][0]
        if url.startswith("//"):
            url = "https:" + url
        if not url.startswith(("https://", "http://")):
            continue
        title = _strip_tags(raw_title)[:140]
        snippet = _strip_tags(snips[idx])[:260] if idx < len(snips) else ""
        if title and _is_safe_snippet(title + " " + snippet):
            out.append({"title": title, "url": url, "snippet": snippet, "source": "web"})
        if len(out) >= max_results:
            break
    return out


def _search_google_news(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    q = urllib.parse.quote_plus(query)
    raw = _http_get(f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en", timeout=6.0)
    for item_xml in re.findall(r"<item\b[^>]*>(.*?)</item>", raw, flags=re.DOTALL | re.IGNORECASE)[: max_results + 2]:
        mt = re.search(r"<title\b[^>]*>(.*?)</title>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        ml = re.search(r"<link\b[^>]*>(.*?)</link>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        mp = re.search(r"<pubDate\b[^>]*>(.*?)</pubDate>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        ms = re.search(r"<source\b[^>]*>(.*?)</source>", item_xml, flags=re.DOTALL | re.IGNORECASE)
        title = _strip_tags(mt.group(1) if mt else "")[:150]
        link = _strip_tags(ml.group(1) if ml else "").strip()
        pub = _strip_tags(mp.group(1) if mp else "").strip()[:32]
        src_name = _strip_tags(ms.group(1) if ms else "") or "News"
        snippet = f"{src_name} ({pub})" if pub else src_name
        if title and link.startswith(("https://", "http://")) and _is_safe_snippet(title + " " + snippet):
            out.append({"title": title, "url": link, "snippet": snippet, "source": "news"})
        if len(out) >= max_results:
            break
    return out


def _search_wikipedia(query: str, max_results: int = 3) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    q = urllib.parse.quote_plus(query)
    raw = _http_get(
        f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}&format=json&utf8=1&srlimit={max_results}",
        timeout=6.0,
    )
    data = json.loads(raw)
    for item in ((data.get("query") or {}).get("search") or [])[:max_results]:
        title = _strip_tags(item.get("title") or "")[:140]
        snippet = _strip_tags(item.get("snippet") or "")[:260]
        url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
        if title and _is_safe_snippet(title + " " + snippet):
            out.append({"title": title, "url": url, "snippet": snippet, "source": "wikipedia"})
    return out


def extract_search_query(utterance: str) -> str:
    s = str(utterance or "").strip()
    cleaned = re.sub(
        r"^(?:please\s+|can\s+you\s+|could\s+you\s+|hey\s+helm[,\s]+|helm[,\s]+)*"
        r"(?:search\s+(?:the\s+)?(?:internet|web|online|google)\s+(?:for|about)?|"
        r"google\s+|look\s+up\s+|find\s+(?:me\s+)?(?:info|information|news|results)?\s*(?:on|about|for)?|"
        r"check\s+(?:the\s+)?(?:internet|web|online|news)\s+(?:for|about)?|"
        r"what(?:'s| is)\s+the\s+latest\s+(?:news\s+)?(?:on|about)?)\s*",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip(" ?!.,")
    return (cleaned or s)[:180]


def is_web_search_request(utterance: str) -> bool:
    low = str(utterance or "").strip().lower()
    if is_video_search_request(low):
        return False
    if re.search(
        r"\b(search\s+(the\s+)?(internet|web|online|google)|google\s+|look\s+up|find\s+(online|on\s+the\s+web)|"
        r"latest\s+news|current\s+(price|weather|score|news|stock)|what(?:'s| is)\s+happening\s+with|"
        r"today'?s\s+news|news\s+about|weather\s+in|stock\s+price\s+of|who\s+won\s+the|live\s+search)\b",
        low,
    ):
        return True
    return False


def live_web_search(query: str, *, max_results: int = 5, max_total_seconds: float = _SEARCH_OP_DEADLINE_SEC) -> Dict[str, Any]:
    q = extract_search_query(query)
    if not q:
        return {"ok": False, "query": "", "results": [], "error": "Empty search query."}
    cached = _cache_get("web", q, max_results)
    if cached is not None:
        return cached
    deadline = time.monotonic() + max(1.0, min(float(max_total_seconds), _SEARCH_OP_DEADLINE_SEC))

    results: List[Dict[str, str]] = []
    providers_used: List[str] = []
    errors: List[str] = []

    wants_news = bool(re.search(r"\b(news|latest|today|yesterday|score|won|update|stock|price|election|launch|release)\b", query.lower()))
    order = (
        ("news", _search_google_news),
        ("bing", _search_bing_rss),
        ("duckduckgo", _search_duckduckgo),
        ("wikipedia", _search_wikipedia),
    ) if wants_news else (
        ("bing", _search_bing_rss),
        ("duckduckgo", _search_duckduckgo),
        ("wikipedia", _search_wikipedia),
        ("news", _search_google_news),
    )

    seen_urls: Set[str] = set()
    for name, fn in order:
        if len(results) >= max_results or time.monotonic() >= deadline:
            break
        try:
            hits = fn(q, max_results=max(2, max_results - len(results)))
            if hits:
                providers_used.append(name)
            for h in hits:
                u = h.get("url", "")
                if u and u not in seen_urls:
                    seen_urls.add(u)
                    results.append(h)
                if len(results) >= max_results:
                    break
        except Exception as exc:
            errors.append(f"{name}:{type(exc).__name__}")

    out_payload = {
        "ok": len(results) > 0,
        "query": q,
        "searched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "providers_used": providers_used,
        "results": results[:max_results],
        "errors": errors,
    }
    if out_payload["ok"]:
        _cache_put("web", q, max_results, out_payload)
    return out_payload


def format_search_context_for_llm(search_res: Dict[str, Any]) -> str:
    rows = search_res.get("results") or []
    if not rows:
        return ""
    lines = [f"LIVE INTERNET SEARCH RESULTS for '{search_res.get('query', '')}' (fetched {search_res.get('searched_at_utc', '')}):"]
    for idx, r in enumerate(rows[:5], 1):
        lines.append(f"{idx}. {r.get('title', '')} — {r.get('snippet', '')} [{r.get('url', '')}]")
    return "\n".join(lines)


def summarize_search_for_speech(search_res: Dict[str, Any]) -> str:
    rows = search_res.get("results") or []
    q = search_res.get("query") or "your topic"
    if not rows:
        return f"I tried searching the live internet for {q}, but no results came back right now. Please try rephrasing your search."
    top = rows[:3]
    parts = [f"Here is what I found live on the internet for {q}."]
    for r in top:
        t = str(r.get("title") or "").strip().rstrip(".")
        sn = str(r.get("snippet") or "").strip().rstrip(".")
        if sn and sn.lower() not in t.lower() and len(sn) <= 130:
            parts.append(f"{t}: {sn}.")
        else:
            parts.append(f"{t}.")
    return " ".join(parts)[:480]


# ==============================================================================
# 2. REAL YOUTUBE PUBLIC VIDEO SEARCH + OEMBED VERIFICATION (ZERO FAKE LINKS!)
# ==============================================================================
def is_video_search_request(utterance: str) -> bool:
    low = str(utterance or "").strip().lower()
    if not low:
        return False
    # Never hijack local FWSP stored movies/videos ("play pelican movie", "my stored video")
    if re.search(r"\b(pelican|old\s+japan|stored\s+(?:movie|video)|vault\s+(?:movie|video)|my\s+(?:movie|video)s?\s+in\s+fwsp)\b", low):
        return False
    # Pure capability question with no topic ("can you pull up youtube videos?" / "do you support youtube?")
    if re.fullmatch(
        r"(?:hey\s+helm[,\s]+|helm[,\s]+)?(?:can\s+you|do\s+you|are\s+you\s+able\s+to)\s+"
        r"(?:pull\s+up|play|show|find|search|watch|stream|get)\s+(?:youtube\s+)?videos?\??",
        low,
    ):
        return False
    if re.search(r"\byoutube\b", low):
        # Must have a real topic or search intent (not just bare "open youtube" handled separately)
        if re.fullmatch(r"(?:open\s+)?youtube", low):
            return False
        return True
    if re.search(
        r"\b(pull\s+up|find|search|show\s+me|watch|stream|look\s+up|get\s+me)\s+(?:an?\s+|some\s+|the\s+)?"
        r"(?:youtube\s+)?(?:videos?|clip|clips|tutorial\s+video)\s+(?:on|about|of|for)\s+\S+",
        low,
    ):
        return True
    return False


def extract_video_query(utterance: str) -> str:
    s = str(utterance or "").strip()
    cleaned = re.sub(
        r"^(?:please\s+|can\s+you\s+|could\s+you\s+|hey\s+helm[,\s]+|helm[,\s]+)*"
        r"(?:pull\s+up|find\s+(?:me\s+)?|search\s+(?:for\s+)?|show\s+(?:me\s+)?|watch|play|stream|get\s+(?:me\s+)?|look\s+up)\s*",
        "",
        s,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(
        r"\b(?:an?\s+|some\s+|the\s+)?(?:youtube\s+videos?|youtube\s+clips?|youtube\s+tutorials?|youtube|videos?)\b",
        " ",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"^\s*(?:on|about|of|for|regarding)\s+", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+(?:on|about|of|for)$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ?!.,:-")
    return cleaned[:140]


def _extract_yt_text(node: Any) -> str:
    if isinstance(node, dict):
        if isinstance(node.get("simpleText"), str):
            return node["simpleText"].strip()
        runs = node.get("runs")
        if isinstance(runs, list):
            return "".join(str(r.get("text") or "") for r in runs if isinstance(r, dict)).strip()
    return ""


def _walk_yt_video_renderers(obj: Any, out: List[Dict[str, Any]], limit: int) -> None:
    if len(out) >= limit:
        return
    if isinstance(obj, dict):
        vr = obj.get("videoRenderer")
        if isinstance(vr, dict):
            vid = str(vr.get("videoId") or "").strip()
            if _YT_ID_RE.match(vid):
                out.append(vr)
                if len(out) >= limit:
                    return
        for v in obj.values():
            if isinstance(v, (dict, list)):
                _walk_yt_video_renderers(v, out, limit)
                if len(out) >= limit:
                    return
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                _walk_yt_video_renderers(item, out, limit)
                if len(out) >= limit:
                    return


def _verify_youtube_oembed(video_id: str, *, deadline: Optional[float] = None) -> Optional[Dict[str, str]]:
    if not _YT_ID_RE.match(video_id):
        return None
    if deadline is not None and time.monotonic() >= deadline:
        return None
    watch_url = f"https://www.youtube.com/watch?v={video_id}"
    oem_url = "https://www.youtube.com/oembed?url=" + urllib.parse.quote(watch_url, safe="") + "&format=json"
    try:
        raw = _http_get(oem_url, timeout=2.5, max_bytes=32_000, deadline=deadline)
        d = json.loads(raw)
        title = _strip_tags(d.get("title") or "")[:150]
        author = _strip_tags(d.get("author_name") or "")[:80]
        if title and _is_safe_snippet(title + " " + author):
            return {"title": title, "channel": author}
    except Exception:
        return None
    return None


def _search_youtube_direct(query: str, max_results: int = 4, *, deadline: Optional[float] = None) -> List[Dict[str, str]]:
    eff_deadline = deadline if deadline is not None else (time.monotonic() + _SEARCH_OP_DEADLINE_SEC)
    q = urllib.parse.quote_plus(query)
    raw = _http_get(
        f"https://www.youtube.com/results?search_query={q}&hl=en&gl=US",
        timeout=4.0,
        max_bytes=512_000,
        extra_headers={"Cookie": "CONSENT=YES+cb.20210328-17-p0.en+FX+999; PREF=hl=en&gl=US"},
        deadline=eff_deadline,
    )
    marker = "var ytInitialData = "
    pos = raw.find(marker)
    if pos == -1:
        marker = "ytInitialData = "
        pos = raw.find(marker)
    out: List[Dict[str, str]] = []
    seen: Set[str] = set()
    if pos != -1:
        start = raw.find("{", pos)
        if start != -1:
            end_script = raw.find(";</script>", start)
            blob = raw[start:end_script] if end_script != -1 else raw[start : start + 500_000]
            try:
                data = json.loads(blob)
                vrs: List[Dict[str, Any]] = []
                _walk_yt_video_renderers(data, vrs, max_results + 6)
                for vr in vrs:
                    vid = str(vr.get("videoId") or "").strip()
                    if not _YT_ID_RE.match(vid) or vid in seen:
                        continue
                    title = _strip_tags(_extract_yt_text(vr.get("title")))[:150]
                    channel = _strip_tags(_extract_yt_text(vr.get("ownerText")) or _extract_yt_text(vr.get("longBylineText")))[:80]
                    duration = _strip_tags(_extract_yt_text(vr.get("lengthText")))[:24]
                    views = _strip_tags(_extract_yt_text(vr.get("shortViewCountText")) or _extract_yt_text(vr.get("viewCountText")))[:32]
                    published = _strip_tags(_extract_yt_text(vr.get("publishedTimeText")))[:32]
                    if not title or not _is_safe_snippet(title + " " + channel):
                        continue
                    seen.add(vid)
                    out.append({
                        "video_id": vid,
                        "title": title,
                        "channel": channel or "YouTube",
                        "duration": duration,
                        "views": views,
                        "published": published,
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "embed_url": f"https://www.youtube-nocookie.com/embed/{vid}?rel=0",
                        "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                        "source": "youtube_direct",
                    })
                    if len(out) >= max_results:
                        break
            except Exception as _exc:
                _ = type(_exc).__name__
    # Regex fallback on same YouTube HTML with hard attempt ceiling & deadline (prevents unbounded oEmbed fan-out!)
    if len(out) < max_results:
        oembed_attempts = 0
        attempted_ids: Set[str] = set()
        for vid in re.findall(r'"videoId":"([A-Za-z0-9_-]{11})"', raw):
            if oembed_attempts >= _MAX_OEMBED_ATTEMPTS or time.monotonic() >= eff_deadline:
                break
            if vid in seen or vid in attempted_ids or not _YT_ID_RE.match(vid):
                continue
            attempted_ids.add(vid)
            oembed_attempts += 1
            oem = _verify_youtube_oembed(vid, deadline=eff_deadline)
            if not oem:
                continue
            seen.add(vid)
            out.append({
                "video_id": vid,
                "title": oem["title"],
                "channel": oem["channel"] or "YouTube",
                "duration": "",
                "views": "",
                "published": "",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "embed_url": f"https://www.youtube-nocookie.com/embed/{vid}?rel=0",
                "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                "source": "youtube_oembed_verified",
            })
            if len(out) >= max_results:
                break
    return out


def _search_youtube_via_bing(query: str, max_results: int = 4, *, deadline: Optional[float] = None) -> List[Dict[str, str]]:
    eff_deadline = deadline if deadline is not None else (time.monotonic() + _SEARCH_OP_DEADLINE_SEC)
    if time.monotonic() >= eff_deadline:
        return []
    hits = _search_bing_rss(f"site:youtube.com/watch {query}", max_results=max_results + 5)
    out: List[Dict[str, str]] = []
    seen: Set[str] = set()
    oembed_attempts = 0
    for h in hits:
        if oembed_attempts >= _MAX_OEMBED_ATTEMPTS or time.monotonic() >= eff_deadline:
            break
        u = str(h.get("url") or "")
        m = re.search(r"(?:youtube\.com/watch\?[^#\s]*v=|youtu\.be/)([A-Za-z0-9_-]{11})", u)
        if not m:
            continue
        vid = m.group(1)
        if vid in seen:
            continue
        seen.add(vid)
        oembed_attempts += 1
        oem = _verify_youtube_oembed(vid, deadline=eff_deadline)
        if not oem:
            continue
        seen.add(vid)
        out.append({
            "video_id": vid,
            "title": oem["title"],
            "channel": oem["channel"] or "YouTube",
            "duration": "",
            "views": "",
            "published": "",
            "url": f"https://www.youtube.com/watch?v={vid}",
            "embed_url": f"https://www.youtube-nocookie.com/embed/{vid}?rel=0",
            "thumbnail": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            "source": "bing_oembed_verified",
        })
        if len(out) >= max_results:
            break
    return out


def live_video_search(query: str, *, max_results: int = 4, max_total_seconds: float = _SEARCH_OP_DEADLINE_SEC) -> Dict[str, Any]:
    """Search real public YouTube videos with hard attempt ceiling, whole-op deadline, and TTL cache."""
    q = extract_video_query(query)
    if not q:
        return {"ok": False, "query": "", "videos": [], "error": "Please tell me what topic you want a YouTube video about."}
    cached = _cache_get("videos", q, max_results)
    if cached is not None:
        return cached
    deadline = time.monotonic() + max(1.0, min(float(max_total_seconds), _SEARCH_OP_DEADLINE_SEC))

    videos: List[Dict[str, str]] = []
    providers_used: List[str] = []
    errors: List[str] = []
    seen: Set[str] = set()

    for pname, pfn in (("youtube_direct", _search_youtube_direct), ("bing_youtube_oembed", _search_youtube_via_bing)):
        if len(videos) >= max_results or time.monotonic() >= deadline:
            break
        try:
            hits = pfn(q, max_results=max_results - len(videos), deadline=deadline)
            if hits:
                providers_used.append(pname)
            for v in hits:
                vid = v.get("video_id", "")
                if vid and vid not in seen:
                    seen.add(vid)
                    videos.append(v)
                if len(videos) >= max_results:
                    break
        except Exception as exc:
            errors.append(f"{pname}:{type(exc).__name__}")

    out_payload = {
        "ok": len(videos) > 0,
        "query": q,
        "searched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "providers_used": providers_used,
        "videos": videos[:max_results],
        "errors": errors,
    }
    if out_payload["ok"]:
        _cache_put("videos", q, max_results, out_payload)
    return out_payload


def format_video_context_for_llm(video_res: Dict[str, Any]) -> str:
    rows = video_res.get("videos") or []
    if not rows:
        return ""
    lines = [
        f"VERIFIED LIVE YOUTUBE VIDEOS ALREADY DISPLAYED ON SCREEN FOR '{video_res.get('query', '')}' "
        f"(fetched {video_res.get('searched_at_utc', '')}):"
    ]
    for idx, v in enumerate(rows[:4], 1):
        meta_bits = [b for b in (v.get("channel"), v.get("duration"), v.get("views")) if b]
        meta_s = f" ({' · '.join(meta_bits)})" if meta_bits else ""
        lines.append(f"{idx}. {v.get('title', '')}{meta_s} — {v.get('url', '')}")
    return "\n".join(lines)


def summarize_videos_for_speech(video_res: Dict[str, Any]) -> str:
    rows = video_res.get("videos") or []
    q = video_res.get("query") or "your topic"
    if not rows:
        return f"I searched live YouTube for {q}, but no verified playable videos came back right now. Try narrowing the topic or exact title and I will search again."
    top = rows[0]
    cnt = len(rows)
    ch = f" by {top['channel']}" if top.get("channel") else ""
    return (
        f"I found {cnt} verified YouTube {'video' if cnt == 1 else 'videos'} on {q} and placed playable video cards right below — "
        f"starting with \"{top.get('title', q)}\"{ch}. Click Watch Video on any card to stream it right here inside HELM."
    )


# ==============================================================================
# 3. HARD URL RECEIPT GATE (MATHEMATICALLY BLOCKS HALLUCINATED LINKS FOREVER!)
# ==============================================================================
def audit_and_ground_urls(reply_text: str, verified_urls: Iterable[str]) -> Tuple[str, List[str]]:
    """Enforce HELM's receipt invariant: NO unverified URL (e.g. fabricated YouTube ID) may ever leave the server."""
    raw = str(reply_text or "")
    allowed: Set[str] = set()
    allowed_yt_ids: Set[str] = set()
    for u in verified_urls:
        us = str(u or "").strip().rstrip(".,;:!?)]")
        if us:
            allowed.add(us.lower())
            m = re.search(r"(?:v=|youtu\.be/|/embed/)([A-Za-z0-9_-]{11})", us)
            if m:
                allowed_yt_ids.add(m.group(1))

    blocked: List[str] = []

    def _check_match(m: re.Match) -> str:
        found = m.group(0).rstrip(".,;:!?)]")
        low_u = found.lower()
        if "helm.caslabai.com" in low_u or low_u in allowed:
            return m.group(0)
        ym = re.search(r"(?:v=|youtu\.be/|/embed/)([A-Za-z0-9_-]{11})", found)
        if ym and ym.group(1) in allowed_yt_ids:
            return m.group(0)
        blocked.append(found)
        return ""

    # First strip markdown link wrappers containing unverified URLs: [label](bad_url) -> label
    def _check_md(m: re.Match) -> str:
        lbl = m.group(1)
        url = m.group(2).strip()
        low_u = url.lower()
        ym = re.search(r"(?:v=|youtu\.be/|/embed/)([A-Za-z0-9_-]{11})", url)
        if "helm.caslabai.com" in low_u or low_u in allowed or (ym and ym.group(1) in allowed_yt_ids):
            return m.group(0)
        blocked.append(url)
        return "" if low_u in lbl.lower() else lbl

    cleaned = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", _check_md, raw)
    cleaned = _URL_IN_TEXT_RE.sub(_check_match, cleaned)
    cleaned = re.sub(r"\(\s*\)|\[\s*\]", "", cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
    return cleaned, blocked


# ==============================================================================
# 4. VERIFIED PUBLIC IMAGE SEARCH + FOLLOW-UP DETECTION
# ==============================================================================
_HELM_BUILTIN_IMAGES: List[Dict[str, Any]] = [
    {
        "keywords": ("pelican", "8k", "hero frame", "wan2.1", "cinema still"),
        "title": "HELM 8K Pelican Hero Frame (Run #153)",
        "url": "/api/studio/run153_media/helm_directed_pelican_wan21_8k_hero_frame.png",
        "caption": "7680x4320 8K cinema frame directed by HELM (Run #153).",
        "source": "helm_vault",
    },
    {
        "keywords": ("old japan", "japan", "temple", "sunset", "pagoda", "kyoto"),
        "title": "Old Japan Sunset Temple Keyframe (Run #156)",
        "url": "/api/studio/run156_media/old_japan_temple_keyframe_720p.png",
        "caption": "720p Old Japan sunset temple anchor frame stored in HELM (Run #156).",
        "source": "helm_vault",
    },
    {
        "keywords": ("pelican reference", "flying pelican", "bird reference"),
        "title": "Pelican Flying Reference Anchor (Run #153)",
        "url": "/api/studio/run153_ref/ref_01_pelican_flying.png",
        "caption": "Reference pelican anchor frame from Run #153.",
        "source": "helm_vault",
    },
]


def is_image_search_request(utterance: str) -> bool:
    low = str(utterance or "").strip().lower()
    if is_video_search_request(low):
        return False
    if re.search(
        r"\b(show\s+(?:me\s+)?(?:an?\s+|some\s+|the\s+|actual\s+)?(image|images|picture|pictures|photo|photos|pic|pics|artwork|painting|diagram|screenshot|symbol|sign|emblem|logo)|"
        r"display\s+(?:an?\s+|some\s+|the\s+|actual\s+)?(image|images|picture|pictures|photo|photos|pic|pics|symbol|sign|emblem|logo)|"
        r"pull\s+(?:up\s+)?(?:an?\s+|some\s+|the\s+|actual\s+)?(image|images|picture|pictures|photo|photos|pic|pics|symbol|sign|emblem|logo)|"
        r"find\s+(?:me\s+)?(?:an?\s+|some\s+|the\s+|actual\s+)?(image|images|picture|pictures|photo|photos|pic|pics|symbol|sign|emblem|logo)|"
        r"(image|images|picture|pictures|photo|photos|pics)\s+of\b|"
        r"what\s+does\s+.+\s+look\s+like)\b",
        low,
    ):
        return True
    return False


_IMAGE_QUERY_ALIASES = [
    (re.compile(r"\b(free\s*mason(?:s|ry)?|masonic(?:\s+order)?)\b.*\b(sign|symbol|emblem|logo|crest|insignia|order)?\b", re.IGNORECASE), "Freemasonry Square and Compasses"),
    (re.compile(r"\bfree\s*mason(?:s|ry)?\b", re.IGNORECASE), "Freemasonry Square and Compasses"),
    (re.compile(r"\bmasonic\s+order\b", re.IGNORECASE), "Freemasonry Square and Compasses"),
    (re.compile(r"^saturn$", re.IGNORECASE), "Saturn planet"),
    (re.compile(r"^dogs?$", re.IGNORECASE), "Domestic dog"),
]


def _normalize_image_subject(q: str) -> str:
    s = re.sub(r"\s+", " ", str(q or "")).strip(" ?!.,")
    if not s:
        return ""
    for pat, repl in _IMAGE_QUERY_ALIASES:
        if pat.search(s):
            return repl
    return s


def extract_image_query(utterance: str) -> str:
    s = str(utterance or "").strip()
    cleaned = re.sub(
        r"^(?:please\s+|can\s+you\s+|could\s+you\s+|hey\s+helm[,\s]+|helm[,\s]+|"
        r"i\s+was\s+referring\s+to\s+|i\s+meant\s+|no\s+i\s+meant\s+|"
        r"ok(?:ay)?\s+continue\s+(?:the\s+)?search(?:\s+for)?\s+|continue\s+(?:the\s+)?search(?:\s+for)?\s+)*"
        r"(?:show\s+(?:me\s+)?|display\s+|pull\s+(?:up\s+)?|find\s+(?:me\s+)?|search\s+(?:for\s+)?|give\s+me\s+|put\s+on\s+screen\s+)*"
        r"(?:an?\s+|some\s+|the\s+)?(?:high[- ]?res\s+|real\s+|actual\s+)?"
        r"(?:images?|pictures?|photos?|pics?|photographs?|artworks?|paintings?)\s*(?:of|about|showing|for)?\s*",
        "",
        s,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"^what\s+does\s+(.+?)\s+look\s+like\??$", r"\1", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:on\s+(?:the\s+)?screen|right\s+now|please)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ?!.,")
    return _normalize_image_subject((cleaned or s)[:140])


def detect_search_followup(utterance: str, history: Optional[List[Dict[str, str]]] = None) -> Optional[Dict[str, str]]:
    """Detect user continuations/clarifications for YouTube video, image, or web searches."""
    low = str(utterance or "").strip().lower()
    hist = [m for m in history if isinstance(m, dict)] if isinstance(history, list) else []
    if not low or not hist:
        return None
    recent_blob = " ".join(str(m.get("content") or "") for m in hist[-4:]).lower()
    had_vid_ctx = bool(re.search(r"\b(youtube|video|videos|what\s+would\s+you\s+like\s+to\s+watch)\b", recent_blob))
    had_img_ctx = bool(re.search(r"\b(image|images|picture|pictures|photo|photos|symbol|sign|emblem|show_images|look like)\b", recent_blob))
    had_search_offer = bool(re.search(r"\b(let me search|search the live internet|search the web|look it up|verified images|continue the search|what would you like to watch|give me a topic)\b", recent_blob))

    # Direct short topic reply right after HELM asked "What would you like to watch?"
    if had_vid_ctx and len(low.split()) <= 8 and not re.search(r"\b(build|create|make|app|code|ui|theme|voice|music|movie|vault)\b", low):
        if re.search(r"\b(video|youtube)\b", low) or had_search_offer:
            q = extract_video_query(utterance)
            if q and len(q) >= 2:
                return {"mode": "video", "query": q}

    is_continue = bool(re.search(
        r"\b(continue\s+(?:the\s+)?search|go\s+ahead\s*(?:and\s+)?(?:search|look\s+it\s+up|do\s+it|please)?|"
        r"do\s+the\s+search|yes\s*,?\s*(?:please\s+)?search|search\s+(?:it|now|for\s+it)|keep\s+searching|pull\s+(?:them|it)\s+up)\b",
        low,
    ))
    is_clarify = bool(re.search(
        r"\b(i\s+was\s+referring\s+to|i\s+meant|no\s*,?\s*i\s+mean|referring\s+to|not\s+that\b)",
        low,
    ))
    if not (is_continue or (is_clarify and (had_vid_ctx or had_img_ctx or had_search_offer))):
        return None

    mode = "video" if had_vid_ctx else ("image" if had_img_ctx else "web")
    if is_clarify:
        if mode == "video":
            q = extract_video_query(utterance)
        elif mode == "image":
            q = extract_image_query(utterance)
        else:
            q = re.sub(r"^(?:i\s+was\s+referring\s+to|i\s+meant|no\s*,?\s*i\s+mean)\s+", "", str(utterance).strip(), flags=re.IGNORECASE).strip(" ?!.,")
        if q:
            return {"mode": mode, "query": q}

    for m in reversed(hist[-6:]):
        txt = str(m.get("content") or "").strip()
        tl = txt.lower()
        if not txt or re.search(r"\b(continue\s+(?:the\s+)?search|go\s+ahead)\b", tl):
            continue
        if m.get("role") == "user":
            q = extract_video_query(txt) if mode == "video" else (extract_image_query(txt) if mode == "image" else extract_search_query(txt))
            if q and len(q) >= 2:
                return {"mode": mode, "query": q}
        elif m.get("role") == "assistant":
            mp = re.search(r"(?:images?\s+of|videos?\s+(?:on|about|for)|search(?:ing)?\s+(?:the\s+(?:live\s+)?(?:internet|web)\s+)?for)\s+(?:actual\s+images\s+of\s+)?(.+?)(?:[.!?]|$)", txt, flags=re.IGNORECASE)
            if mp:
                cand = _normalize_image_subject(mp.group(1)) if mode == "image" else mp.group(1).strip(" ?!.,")
                if cand:
                    return {"mode": mode, "query": cand}
    return None


def _search_wikipedia_images(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    q = urllib.parse.quote_plus(query)
    url = (
        f"https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch={q}"
        f"&gsrlimit={max(6, max_results + 3)}&prop=pageimages|extracts&piprop=thumbnail|original"
        "&pithumbsize=1200&exintro=1&explaintext=1&exsentences=1&format=json&utf8=1"
    )
    data = json.loads(_http_get(url, timeout=6.0))
    pages = (data.get("query") or {}).get("pages") or {}
    q_words = [w for w in re.findall(r"[a-z0-9]{3,}", query.lower()) if w not in {"the", "and", "for", "with", "sign", "symbol", "image", "picture"}]
    for pg in sorted(pages.values(), key=lambda x: int(x.get("index", 999))):
        thumb = (pg.get("thumbnail") or {}).get("source") or ""
        orig = (pg.get("original") or {}).get("source") or ""
        img_u = thumb if thumb.startswith("https://upload.wikimedia.org/") else (orig if orig.startswith("https://upload.wikimedia.org/") else "")
        if not img_u or img_u.lower().endswith((".svg", ".tif", ".tiff", ".ogv", ".webm")):
            continue
        title = _strip_tags(pg.get("title") or "")[:120]
        caption = _strip_tags(pg.get("extract") or "")[:220]
        low_tc = (title + " " + caption).lower()
        if q_words and not any(w in low_tc for w in q_words):
            continue
        if title and _is_safe_snippet(title + " " + caption):
            out.append({"title": title, "url": img_u, "caption": caption, "source": "wikipedia"})
        if len(out) >= max_results:
            break
    return out


def _search_wikimedia_commons_images(query: str, max_results: int = 4) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    q = urllib.parse.quote_plus(query)
    url = (
        f"https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6"
        f"&gsrsearch={q}&gsrlimit={max(8, max_results + 4)}&prop=imageinfo&iiprop=url|mime"
        "&iiurlwidth=1200&format=json&utf8=1"
    )
    data = json.loads(_http_get(url, timeout=6.0))
    pages = (data.get("query") or {}).get("pages") or {}
    for pg in sorted(pages.values(), key=lambda x: int(x.get("index", 999))):
        infos = pg.get("imageinfo") or []
        if not infos:
            continue
        ii = infos[0]
        mime = str(ii.get("mime") or "").lower()
        if mime not in ("image/jpeg", "image/png", "image/webp", "image/svg+xml"):
            continue
        if mime == "image/svg+xml":
            img_u = str(ii.get("thumburl") or "")
        else:
            img_u = str(ii.get("thumburl") or ii.get("url") or "")
        if not img_u.startswith("https://upload.wikimedia.org/"):
            continue
        raw_t = str(pg.get("title") or "").replace("File:", "")
        title = re.sub(r"\.[a-zA-Z0-9]{2,5}$", "", raw_t).replace("_", " ").strip()[:120]
        if title and _is_safe_snippet(title):
            out.append({"title": title, "url": img_u, "caption": "Wikimedia Commons", "source": "wikimedia"})
        if len(out) >= max_results:
            break
    return out


def live_image_search(query: str, *, max_results: int = 4) -> Dict[str, Any]:
    q = extract_image_query(query)
    low = (query + " " + q).lower()
    images: List[Dict[str, str]] = []
    seen: Set[str] = set()

    for b in _HELM_BUILTIN_IMAGES:
        if any(kw in low for kw in b["keywords"]):
            if b["url"] not in seen:
                seen.add(b["url"])
                images.append({
                    "title": b["title"],
                    "url": b["url"],
                    "caption": b["caption"],
                    "source": b["source"],
                })

    errors: List[str] = []
    if len(images) < max_results and q:
        prefer_commons = bool(re.search(r"\b(square and compasses|freemason|masonic|symbol|sign|emblem|logo|crest|dog|cat|wolf|lion|eagle)\b", low))
        providers = (
            (("wikimedia", _search_wikimedia_commons_images), ("wikipedia", _search_wikipedia_images))
            if prefer_commons else
            (("wikipedia", _search_wikipedia_images), ("wikimedia", _search_wikimedia_commons_images))
        )
        for name, fn in providers:
            if len(images) >= max_results:
                break
            try:
                hits = fn(q, max_results=max_results)
                for h in hits:
                    u = h.get("url", "")
                    if u and u not in seen:
                        seen.add(u)
                        images.append(h)
                    if len(images) >= max_results:
                        break
            except Exception as exc:
                errors.append(f"{name}:{type(exc).__name__}")

    return {
        "ok": len(images) > 0,
        "query": q,
        "images": images[:max_results],
        "errors": errors,
    }
