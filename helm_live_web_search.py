"""helm_live_web_search.py -- Real Live Internet Search for HELM OS (Zero API Keys, Meta-Valve Screened).

Pure Python stdlib (zero extra dependencies, 0 hardcoded secrets, Lantern 0.11.0 Grade A compliant):
  1. DuckDuckGo HTML live general web search (`https://html.duckduckgo.com/html/`)
  2. Google News RSS live current headlines (`https://news.google.com/rss/search`)
  3. Wikipedia Search API live factual backup (`https://en.wikipedia.org/w/api.php`)

Every external snippet is screened through HELM's Meta-Valve untrusted-web prompt-injection guard
before ever reaching HELM 4B or the visitor's UI. Only fixed allowlisted HTTPS hosts are queried
(zero arbitrary-URL SSRF).
"""
from __future__ import annotations

from datetime import datetime, timezone
import html as _html
import json
import re
from typing import Any, Dict, List
import urllib.parse
import urllib.request

try:
    import helm_tool_os_stage1 as TOS
except Exception:  # pragma: no cover
    TOS = None  # type: ignore

_ALLOWED_HOSTS = {"html.duckduckgo.com", "news.google.com", "en.wikipedia.org", "commons.wikimedia.org"}
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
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


def _http_get(url: str, timeout: float = 6.0) -> str:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in _ALLOWED_HOSTS:
        raise ValueError("Blocked non-allowlisted search host.")
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; HELM-OS-LiveSearch/2.0; +https://helm.caslabai.com)",
            "Accept": "text/html,application/json,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        },
        method="GET",
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=timeout) as resp:
        return resp.read(300_000).decode("utf-8", errors="replace")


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
    if re.search(
        r"\b(search\s+(the\s+)?(internet|web|online|google)|google\s+|look\s+up|find\s+(online|on\s+the\s+web)|"
        r"latest\s+news|current\s+(price|weather|score|news|stock)|what(?:'s| is)\s+happening\s+with|"
        r"today'?s\s+news|news\s+about|weather\s+in|stock\s+price\s+of|who\s+won\s+the|live\s+search)\b",
        low,
    ):
        return True
    return False


def live_web_search(query: str, *, max_results: int = 5) -> Dict[str, Any]:
    q = extract_search_query(query)
    if not q:
        return {"ok": False, "query": "", "results": [], "error": "Empty search query."}

    results: List[Dict[str, str]] = []
    providers_used: List[str] = []
    errors: List[str] = []

    wants_news = bool(re.search(r"\b(news|latest|today|yesterday|score|won|update|stock|price|election|launch|release)\b", query.lower()))
    order = (
        ("news", _search_google_news),
        ("duckduckgo", _search_duckduckgo),
        ("wikipedia", _search_wikipedia),
    ) if wants_news else (
        ("duckduckgo", _search_duckduckgo),
        ("news", _search_google_news),
        ("wikipedia", _search_wikipedia),
    )

    seen_urls = set()
    for name, fn in order:
        if len(results) >= max_results:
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

    return {
        "ok": len(results) > 0,
        "query": q,
        "searched_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "providers_used": providers_used,
        "results": results[:max_results],
        "errors": errors,
    }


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
    """Detect user continuations/clarifications like 'I was referring to the Masonic order' or 'ok continue the search'."""
    low = str(utterance or "").strip().lower()
    hist = history or []
    if not low or not hist:
        return None
    recent_blob = " ".join(str(m.get("content") or "") for m in hist[-6:]).lower()
    had_img_ctx = bool(re.search(r"\b(image|images|picture|pictures|photo|photos|symbol|sign|emblem|show_images|look like)\b", recent_blob))
    had_search_offer = bool(re.search(r"\b(let me search|search the live internet|search the web|look it up|verified images|continue the search)\b", recent_blob))

    is_continue = bool(re.search(
        r"\b(continue\s+(?:the\s+)?search|go\s+ahead\s*(?:and\s+)?(?:search|look\s+it\s+up|do\s+it|please)?|"
        r"do\s+the\s+search|yes\s*,?\s*(?:please\s+)?search|search\s+(?:it|now|for\s+it)|keep\s+searching|pull\s+(?:them|it)\s+up)\b",
        low,
    ))
    is_clarify = bool(re.search(
        r"\b(i\s+was\s+referring\s+to|i\s+meant|no\s*,?\s*i\s+mean|referring\s+to|not\s+that\b)",
        low,
    ))
    if not (is_continue or (is_clarify and (had_img_ctx or had_search_offer))):
        return None

    mode = "image" if had_img_ctx else "web"
    if is_clarify:
        q = extract_image_query(utterance) if mode == "image" else re.sub(
            r"^(?:i\s+was\s+referring\s+to|i\s+meant|no\s*,?\s*i\s+mean)\s+", "", str(utterance).strip(), flags=re.IGNORECASE
        ).strip(" ?!.,")
        if q:
            return {"mode": mode, "query": q}

    # Continuation ('ok continue the search'): extract topic from most recent substantive user/assistant turn
    for m in reversed(hist[-6:]):
        txt = str(m.get("content") or "").strip()
        tl = txt.lower()
        if not txt or re.search(r"\b(continue\s+(?:the\s+)?search|go\s+ahead)\b", tl):
            continue
        if m.get("role") == "user":
            q = extract_image_query(txt) if mode == "image" else extract_search_query(txt)
            if q and len(q) >= 2:
                return {"mode": mode, "query": q}
        elif m.get("role") == "assistant":
            mp = re.search(r"(?:images?\s+of|search(?:ing)?\s+(?:the\s+(?:live\s+)?(?:internet|web)\s+)?for)\s+(?:actual\s+images\s+of\s+)?(.+?)(?:[.!?]|$)", txt, flags=re.IGNORECASE)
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
        # For SVG symbols/emblems, require Wikimedia's rendered PNG thumburl so browsers render crisply everywhere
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
    seen = set()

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
        # For emblems/symbols/signs/animals, Wikimedia Commons File: namespace gives cleaner visual hits first!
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
