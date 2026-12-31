"""
title: Búsqueda web general
description: Busca en internet (Bing con respaldo DuckDuckGo, Google News RSS para noticias, StackOverflow y GitHub para docs) y lee páginas públicas como texto limpio. Sin claves.
version: 2.1.0
author: Gothan
"""

import asyncio
import base64
import html as html_lib
import ipaddress
import json
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from http.cookiejar import CookieJar

_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
_HEADERS = {
    "User-Agent": _UA,
    "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}
_MAX_BYTES = 2_000_000


class _TextExtractor(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())

    def text(self):
        return " ".join(self.parts)


def _html_to_text(h):
    p = _TextExtractor()
    p.feed(h)
    return p.text()


def _fetch(opener, url, data=None, headers=None, timeout=25):
    h = dict(_HEADERS, **(headers or {}))
    req = urllib.request.Request(url, data=data, headers=h)
    with opener.open(req, timeout=timeout) as r:
        return r.read(_MAX_BYTES).decode("utf-8", "ignore")


def _opener():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))



# ------------------------------------------------- Guardia anti-filtración
# Nada de código del usuario, secretos ni rutas internas debe salir en una
# consulta hacia internet. Si la consulta parece eso, se bloquea entera.
_PATRONES_SECRETOS = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
    r"|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY"
    r"|(password|passwd|contrase\u00f1a|api[_-]?key|token|secret)\s*[:=]\s*\S+"
    r"|[A-Za-z]:\\\\|/(home|Users|var|etc|root)/)",
    re.IGNORECASE,
)


def _consulta_segura(query):
    """Devuelve el motivo de bloqueo o None si la consulta puede salir."""
    q = (query or "").strip()
    if len(q) > 180:
        return "consulta demasiado larga (parece texto pegado, no una búsqueda)"
    if "```" in q or q.count("\n") >= 2:
        return "la consulta contiene un bloque de código o varias líneas"
    if _PATRONES_SECRETOS.search(q):
        return "la consulta contiene algo que parece un secreto o una ruta interna"
    simbolos = sum(q.count(c) for c in "{}();=<>")
    if simbolos >= 6:
        return "la consulta parece código, no una búsqueda"
    return None

# ------------------------------------------------------- Guardia anti-SSRF
def _es_publica(url):
    """True solo si la URL es http(s) y su host resuelve a IP pública.

    Bloquea localhost, red local y direcciones reservadas para que el
    modelo no pueda usar `leer` contra servicios internos del servidor.
    """
    partes = urllib.parse.urlparse(url)
    if partes.scheme not in ("http", "https") or not partes.hostname:
        return False
    try:
        infos = socket.getaddrinfo(partes.hostname, None)
    except socket.gaierror:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            return False
    return True


class _RedirectSeguro(urllib.request.HTTPRedirectHandler):
    # Cada redirección se vuelve a validar: una página pública no puede
    # redirigir la lectura hacia una dirección interna.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _es_publica(newurl):
            raise urllib.error.URLError("Redirección a dirección no pública bloqueada")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


# ---------------------------------------------------------------- Bing web
def _decode_ck(u):
    m = re.search(r"u=a1([^&]+)", u)
    if m:
        try:
            b = m.group(1)
            return base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)).decode("utf-8", "ignore")
        except Exception:
            pass
    return u


def _parse_bing(body, num=10):
    items = re.findall(r'<li class="b_algo"(.*?)</li>', body, re.S)
    out = []
    for it in items:
        m = re.search(r'<a class="tilk"[^>]*href="([^"]+)"', it) or re.search(
            r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"', it
        )
        h2 = re.search(r'<h2[^>]*>(.*?)</h2>', it, re.S)
        if not m or not h2:
            continue
        title = html_lib.unescape(re.sub("<[^>]+>", "", h2.group(1))).strip()
        sn = re.findall(r"<p[^>]*>(.*?)</p>", it, re.S)
        snip = html_lib.unescape(re.sub("<[^>]+>", "", sn[-1])).strip() if sn else ""
        out.append({"title": title, "url": _decode_ck(m.group(1)), "snippet": snip})
    return out[:num]


class _BingSession:
    def __init__(self):
        self._op = _opener()
        try:
            self._op.open(urllib.request.Request("https://www.bing.com/", headers={"User-Agent": _UA}), timeout=15)
        except Exception:
            pass

    def search(self, q, num=10, filtros=None):
        params = {"q": q, "count": "10", "form": "QBTB", "mkt": "es-ES", "setlang": "es", "first": "1"}
        if filtros:
            params["filters"] = filtros
        data = urllib.parse.urlencode(params).encode()
        headers = {"Referer": "https://www.bing.com/", "Content-Type": "application/x-www-form-urlencoded"}
        body = _fetch(self._op, "https://www.bing.com/search", data=data, headers=headers)
        return _parse_bing(body, num)


def _bing_search(q, num=10, filtros=None):
    return _BingSession().search(q, num, filtros)


def _parse_ddg(body, num=10):
    links = re.findall(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)
    if not links:
        return []
    snips = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', body, re.S)
    snips = [html_lib.unescape(re.sub("<[^>]+>", "", s)).strip() for s in snips]
    out = []
    for i, (u, ti) in enumerate(links[:num]):
        uu = u
        if "uddg=" in u:
            full = "https:" + u if u.startswith("//") else u
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(full).query)
            uu = qs.get("uddg", [u])[0]
        out.append({
            "title": html_lib.unescape(re.sub("<[^>]+>", "", ti)).strip(),
            "url": uu,
            "snippet": snips[i] if i < len(snips) else "",
        })
    return out


def _ddg_search_sync(q, num=10):
    op = _opener()
    body = _fetch(op, "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q),
                  headers={"Referer": "https://html.duckduckgo.com/"})
    return _parse_ddg(body, num)


async def _ddg_search(q, num=10, tries=3):
    last = ""
    for t in range(tries):
        try:
            res = await asyncio.to_thread(_ddg_search_sync, q, num)
            if res:
                return res
            last = "anomaly (sin resultados)"
        except Exception as e:
            last = str(e)
        await asyncio.sleep(0.8 + t * 0.7)
    return [{"error": f"DDG sin resultados: {last}"}]


# ------------------------------------------------------------- Google News
def _parse_rss_items(body, num=8):
    items = re.findall(r"<item>(.*?)</item>", body, re.S)
    out = []
    for it in items[:num]:
        t = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it)
        l = re.search(r"<link>(.*?)</link>", it)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it)
        s = re.search(r"<source[^>]*>(.*?)</source>", it)
        if not (t and l):
            continue
        out.append({
            "title": html_lib.unescape(t.group(1)).strip(),
            "url": html_lib.unescape(l.group(1)).strip(),
            "snippet": (html_lib.unescape(s.group(1)).strip() + " · " + (d.group(1) if d else "")) if s else (d.group(1) if d else ""),
        })
    return out


def _google_news_sync(q, num=8, lang="es"):
    hl = "es" if lang == "es" else "en"
    gl = "ES" if lang == "es" else "US"
    ceid = "ES:es" if lang == "es" else "US:en"
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}&hl={hl}&gl={gl}&ceid={ceid}"
    op = _opener()
    body = _fetch(op, url, headers={"Accept": "application/rss+xml, text/xml, application/xml, */*"})
    return _parse_rss_items(body, num)


# ------------------------------------------------------------------- Docs
def _so_search(q, num=6):
    url = ("https://api.stackexchange.com/2.3/search/advanced?order=desc&sort=relevance&q="
           + urllib.parse.quote(q) + "&site=stackoverflow&pagesize=" + str(num))
    op = _opener()
    j = json.loads(_fetch(op, url, headers={"Accept": "application/json"}))
    out = []
    for h in j.get("items", []):
        title = html_lib.unescape(h.get("title", ""))
        out.append({
            "title": title,
            "url": h.get("link", ""),
            "snippet": f"score {h.get('score', 0)} · {h.get('answer_count', 0)} respuestas"
                       + (" · " + ", ".join(h.get("tags", [])) if h.get("tags") else ""),
        })
    return out


def _gh_search(q, num=5):
    url = ("https://api.github.com/search/repositories?q=" + urllib.parse.quote(q)
           + "&sort=stars&order=desc&per_page=" + str(num))
    op = _opener()
    j = json.loads(_fetch(op, url, headers={"Accept": "application/vnd.github+json"}))
    out = []
    for r in j.get("items", []):
        out.append({
            "title": r["full_name"],
            "url": r.get("html_url", ""),
            "snippet": (r.get("description") or "") + (f" · ★{r.get('stargazers_count', 0)}" if r.get("stargazers_count") is not None else ""),
        })
    return out


def _leer_sync(url, max_chars):
    if not _es_publica(url):
        return ("Bloqueado: solo se leen URL públicas http(s). "
                "Las direcciones locales o de red interna no se descargan.")
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(CookieJar()), _RedirectSeguro()
    )
    html_body = _fetch(opener, url)
    if "<html" not in html_body.lower()[:2000]:
        return html_body[: max(2000, int(max_chars))]
    return _html_to_text(html_body)[: max(2000, int(max_chars))]


# ------------------------------------------------------------------ Tools
class Tools:
    async def buscar(self, query: str, num: int = 8, modo: str = "web", idioma: str = "es") -> list:
        """Busca en internet y devuelve resultados con título, URL y snippet.

        Args:
            query: Texto a buscar.
            num: Número de resultados (1-15).
            modo: "web" (general), "news" (noticias), "docs" (documentación/técnicas).
            idioma: "es" o "en".
        Returns:
            Lista de resultados {title, url, snippet}.
        """
        motivo = _consulta_segura(query)
        if motivo:
            return [{"error": f"Búsqueda bloqueada por la guardia anti-filtración: {motivo}. Reformula con términos genéricos, sin código ni datos del proyecto."}]
        num = max(1, min(int(num or 8), 15))
        modo = (modo or "web").lower().strip()
        results = []
        if modo == "news":
            try:
                results = await asyncio.to_thread(_google_news_sync, query, num, idioma)
            except Exception:
                results = []
            if not results:
                try:
                    results = await asyncio.to_thread(_bing_search, query, num, "news")
                except Exception:
                    pass
            return results[:num]
        if modo == "docs":
            try:
                results = await asyncio.to_thread(_so_search, query, min(num, 6))
            except Exception:
                pass
            try:
                gh = await asyncio.to_thread(_gh_search, query, min(num, 5))
                results.extend(gh)
            except Exception:
                pass
            if len(results) < num:
                try:
                    extra = await asyncio.to_thread(
                        _bing_search, f"{query} (docs OR documentación OR reference)", num
                    )
                    results.extend(extra)
                except Exception:
                    pass
            return results[:num]
        # web
        try:
            results = await asyncio.to_thread(_bing_search, query, num)
        except Exception:
            results = []
        if len(results) < num:
            try:
                seen = {r["url"] for r in results}
                extra = await _ddg_search(query, num)
                for r in extra:
                    if r.get("url") and r["url"] not in seen:
                        results.append(r)
                        seen.add(r["url"])
            except Exception:
                pass
        return results[:num]

    async def leer(self, url: str, max_chars: int = 12000) -> str:
        """Descarga una URL pública y devuelve su contenido como texto limpio (sin HTML).

        Args:
            url: URL pública a leer. Direcciones locales o internas se bloquean.
            max_chars: Máximo de caracteres de texto a devolver.
        Returns:
            Texto de la página.
        """
        try:
            return await asyncio.to_thread(_leer_sync, url, max_chars)
        except Exception as e:
            return f"No pude leer la URL: {e}"

    async def buscar_en_web(self, query: str, num: int = 8) -> list:
        """Alias rápido: búsqueda web general.

        Args:
            query: Texto a buscar.
            num: Número de resultados (1-15).
        Returns:
            Lista de resultados {title, url, snippet}.
        """
        return await self.buscar(query, num=num)
