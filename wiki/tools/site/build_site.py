#!/usr/bin/env python3
"""Dung site tinh tu HTML MediaWiki da render (ban dich) -> thu muc dist/.
Dung: python3 -I build_site.py <vi.xml> <thu_muc_html> <i18n_dir> <site_dir> <dist_dir>
  <site_dir> chua: assets/ (css, js), site.config.json
Bien moi truong: IMG_BASE (mac dinh lay tu site.config.json: image_base)."""
import sys, os, re, json, html, hashlib, shutil, collections, urllib.parse
import xml.etree.ElementTree as ET
import lxml.html as LH
from lxml import etree

NS = "http://www.mediawiki.org/xml/export-0.11/"
ORIG = "https://stardewvalleywiki.com/"
SKIP_PREFIX = ("File:", "Category:", "Special:", "Template:", "Module:", "Help:", "MediaWiki:", "User:", "Talk:")


def slug(title):
    s = title.replace(" ", "_")
    return re.sub(r"[^A-Za-z0-9_.\-()]", lambda m: "~%x" % ord(m.group(0)), s)


def sprite_url(base, name):
    n = name.replace(" ", "_")
    h = hashlib.md5(n.encode("utf-8")).hexdigest()
    return "%s/%s/%s" % (h[0], h[:2], urllib.parse.quote(n))


def load_titles(xml):
    out = []
    for ev, el in ET.iterparse(xml):
        if el.tag == "{%s}page" % NS:
            if el.find("{%s}ns" % NS).text == "0":
                out.append(el.find("{%s}title" % NS).text)
            el.clear()
    return out


def render_name(t):  # trung voi render_sweep.py
    return re.sub(r"[^\w.-]", "_", t)[:100] + ".html"


def fold(s):
    import unicodedata
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


class Site:
    def __init__(self, titles, labels, cfg):
        self.titles = set(titles)
        self.tnorm = {t.replace(" ", "_"): t for t in titles}
        self.labels = labels
        self.cfg = cfg
        self.base = cfg.get("image_base", "img").rstrip("/")

    # ---- lien ket ----
    def href_to_title(self, href):
        h = html.unescape(href)
        if h.startswith("/index.php/"):
            t, _, frag = h[len("/index.php/"):].partition("#")
            return urllib.parse.unquote(t), frag
        if h.startswith("#"):
            return None, h[1:]
        return None, None

    def transform(self, frag_html, title, en_html=None):
        frag_html = re.sub(r"\{\{#seo:.*?\}\}", "", frag_html, flags=re.S)
        root = LH.fragment_fromstring(frag_html, create_parent="div")
        en_ids = re.findall(r'<h[2-6][^>]*><span class="mw-headline" id="([^"]+)"', en_html) if en_html else []
        # bo muc luc MW, nut sua, khung lien ket ngon ngu
        for el in root.xpath('//*[@id="toc"] | //*[contains(@class,"mw-editsection")] | //link[@rel="mw-deduplicated-inline-style"] | //meta'):
            el.getparent().remove(el)
        for a in root.xpath('//a[contains(@class,"new")]'):
            t = a.get("title", "")
            if re.match(r"^(De|Es|Fr|It|Ja|Ko|Hu|Pt|Ru|Tr|Zh|Pl|Cs|Nl|Sv|Uk):", t):
                a.set("data-lang", "1")
        for p in root.xpath('//p[.//a[@data-lang]]'):
            others = [x for x in p.iter("a") if x.get("data-lang") is None]
            txt = re.sub(r"\s+", "", "".join(p.itertext()))
            lang = "".join(re.sub(r"\s+", "", "".join(x.itertext())) for x in p.iter("a") if x.get("data-lang"))
            if not others and txt == lang and p.getparent() is not None:
                p.getparent().remove(p)
        # tieu de: h2/h3.. dung id tren span.mw-headline
        for hd in root.xpath("//h2|//h3|//h4|//h5|//h6"):
            sp = hd.find('span[@class="mw-headline"]')
            if sp is not None and sp.get("id"):
                hd.set("id", sp.get("id"))
                inner = html.escape(sp.text or "", quote=False) + "".join(LH.tostring(c, encoding="unicode") for c in sp)
                for c in list(hd):
                    hd.remove(c)
                tmp = LH.fragment_fromstring("<x>" + inner + "</x>")
                hd.text = tmp.text
                for c in list(tmp):
                    hd.append(c)
        # giu id neo cua ban EN (lien ket #Muc tu bai khac va tu wiki goc van chay)
        hds = root.xpath("//h2[@id]|//h3[@id]|//h4[@id]|//h5[@id]|//h6[@id]")
        if en_ids and len(en_ids) == len(hds):
            have = set(root.xpath("//@id"))
            for hd, eid in zip(hds, en_ids):
                eid = html.unescape(eid)
                if hd.get("id") != eid and eid not in have:
                    sp = etree.Element("span"); sp.set("id", eid)
                    sp.tail = hd.text; hd.text = None
                    hd.insert(0, sp); have.add(eid)
        # nhan giao dien (N7): khop ca phan tu
        for el in root.xpath("//th|//td[@id='infoboxsection']"):
            if el.find(".//img") is not None:
                continue
            raw = re.sub(r"\s+", " ", el.text_content()).strip()
            vi = self.labels.get(raw)
            if vi and not len(el.xpath(".//a")) and not len(el.xpath(".//*[not(self::span)]")):
                for c in list(el):
                    el.remove(c)
                el.text = vi
        # hinh anh
        for sp in root.xpath('//span[contains(@class,"mw-broken-media")]'):
            name = (sp.text_content() or "").strip()
            name = re.sub(r"^File:", "", name)
            if not name:
                continue
            img = etree.Element("img")
            img.set("data-img", sprite_url(self.base, name))  # JS ghep voi image_base trong site.config.json
            img.set("alt", "")
            img.set("title", re.sub(r"\.\w+$", "", name))
            img.set("loading", "lazy")
            img.set("decoding", "async")
            img.set("class", "spr")
            w = sp.get("data-width")
            if w and w.isdigit():
                img.set("width", w)
            h = sp.get("data-height")
            if h and h.isdigit():
                img.set("height", h)
            outer = sp
            par = sp.getparent()
            if par is not None and par.tag == "a":
                outer = par
                par = par.getparent()
            if par is not None and par.tag == "span" and (par.get("typeof") or "").find("mw:") >= 0:
                outer = par
                par = par.getparent()
            img.tail = outer.tail
            par.replace(outer, img)
        # lien ket
        for a in root.xpath("//a[@href]"):
            href = a.get("href")
            if href.startswith("http"):
                a.set("rel", "noopener")
                a.set("target", "_blank")
                continue
            if href.startswith("#"):
                continue
            t, frag = self.href_to_title(href)
            if t is None and href.startswith("/index.php?"):
                self.unwrap(a); continue
            if t is None:
                self.unwrap(a); continue
            t = t.replace("_", " ")
            if t.startswith(SKIP_PREFIX) or t not in self.titles:
                self.unwrap(a)
                continue
            a.set("href", "{{ROOT}}w/%s.html%s" % (slug(t), ("#" + frag) if frag else ""))
            for k in ("title", "class"):
                if k in a.attrib and k != "class":
                    del a.attrib[k]
        # bang
        for tb in root.xpath("//table"):
            self.table(tb)
        return root

    def unwrap(self, a):
        par = a.getparent()
        if par is None:
            return
        idx = par.index(a)
        txt = a.text or ""
        kids = list(a)
        tail = a.tail or ""
        prev = a.getprevious()
        if txt:
            if prev is None:
                par.text = (par.text or "") + txt
            else:
                prev.tail = (prev.tail or "") + txt
        for i, c in enumerate(kids):
            par.insert(idx + i, c)
        if kids:
            kids[-1].tail = (kids[-1].tail or "") + tail
        else:
            if txt:
                if prev is None:
                    par.text = (par.text or "") + tail
                else:
                    prev.tail = (prev.tail or "") + tail
            else:
                if prev is None:
                    par.text = (par.text or "") + tail
                else:
                    prev.tail = (prev.tail or "") + tail
        par.remove(a)

    def table(self, tb):
        cls = tb.get("class", "")
        rows = tb.xpath(".//tr")
        simple = bool(rows) and not tb.xpath(".//*[@rowspan or @colspan]") and not tb.xpath(".//table//table") \
            and "infobox" not in cls and not tb.xpath("ancestor::table")
        head = None
        if simple:
            hr = [r for r in rows if r.xpath("./th") and not r.xpath("./td")]
            if hr:
                head = [re.sub(r"\s+", " ", th.text_content()).strip() for th in hr[0].xpath("./th")]
        if head and len([r for r in rows if r.xpath("./td")]) < 3:
            head = None  # bang it dong: giu dang bang, cuon ngang neu rong
        wrap = etree.Element("div")
        wrap.set("class", "tbl-wrap" + (" cards" if head else ""))
        par = tb.getparent()
        if par is None:
            return
        wrap.tail = tb.tail
        tb.tail = None
        par.replace(tb, wrap)
        wrap.append(tb)
        if head:
            for r in rows:
                tds = r.xpath("./td")
                if not tds:
                    continue
                if len(tds) == len(head):
                    for td, lab in zip(tds, head):
                        td.set("data-label", lab)
                else:
                    wrap.set("class", "tbl-wrap")  # khong dong nhat -> cuon ngang
                    break

    # ---- muc luc ----
    def toc(self, root):
        items = []
        for hd in root.xpath("//h2|//h3"):
            i = hd.get("id")
            if not i:
                continue
            txt = re.sub(r"\s+", " ", hd.text_content()).strip()
            items.append((int(hd.tag[1]), i, txt))
        return items


def main(xml, htmldir, i18n, sitedir, dist, enhtml=None):
    cfg = json.load(open(os.path.join(sitedir, "site.config.json"), encoding="utf-8"))
    if os.environ.get("IMG_BASE"):
        cfg["image_base"] = os.environ["IMG_BASE"]
    labels = json.load(open(os.path.join(i18n, "labels.json"), encoding="utf-8"))
    titles = load_titles(xml)
    site = Site(titles, labels, cfg)
    if os.path.exists(dist):
        shutil.rmtree(dist)
    os.makedirs(os.path.join(dist, "w"))
    shutil.copytree(os.path.join(sitedir, "assets"), os.path.join(dist, "assets"))
    shell = open(os.path.join(sitedir, "shell.html"), encoding="utf-8").read()
    seen = {}
    wc = collections.Counter()
    outpages, pageids = {}, {}
    index = []
    missing = 0
    for t in titles:
        f = os.path.join(htmldir, render_name(t))
        if not os.path.exists(f):
            missing += 1
            continue
        s = slug(t)
        if s in seen:
            print("TRUNG slug", t, seen[s])
        seen[s] = t
        fe = os.path.join(enhtml, render_name(t)) if enhtml else None
        en_h = open(fe, encoding="utf-8").read() if fe and os.path.exists(fe) else None
        root = site.transform(open(f, encoding="utf-8").read(), t, en_h)
        toc = site.toc(root)
        body = "".join(LH.tostring(c, encoding="unicode") if not isinstance(c, str) else c for c in root)
        body = (root.text or "") + body
        tochtml = ""
        if len(toc) >= 3:
            tochtml = '<nav class="toc" aria-label="Mục lục"><b class="toc-t">Mục lục</b><ol>' + "".join(
                '<li class="l%d"><a href="#%s">%s</a></li>' % (lv, html.escape(i, quote=True), html.escape(x)) for lv, i, x in toc) + "</ol></nav>"
        plain = re.sub(r"\s+", " ", root.text_content()).strip()
        wc.update(w.lower() for w in re.findall(r"[^\W\d_]+", plain))
        index.append({"t": t, "u": "w/%s.html" % s, "x": plain[:160]})
        orig = ORIG + urllib.parse.quote(t.replace(" ", "_"))
        body = '<h1 class="pg-title" data-pagefind-meta="title">%s</h1>\n%s' % (html.escape(t), body)
        page = (shell.replace("{{PFATTR}}", "data-pagefind-body").replace("{{TITLE}}", html.escape(t)).replace("{{BODY}}", body).replace("{{TOC}}", tochtml)
                .replace("{{ORIG}}", orig).replace("{{PAGEKIND}}", "article"))
        page = page.replace("{{ROOT}}", "../")
        outpages[s + ".html"] = page
        pageids[s + ".html"] = {html.unescape(x) for x in re.findall(r'\bid="([^"]+)"', page)}
    # neo khong con (do cat lich su phien ban, hoac loi san co cua wiki goc) -> ve dau trang thay vi neo chet
    fixed = [0, 0]
    def fixlink(m):
        tgt, frag = m.group(1), m.group(2)
        fixed[0] += 1
        if urllib.parse.unquote(html.unescape(frag)) in pageids.get(tgt, ()):
            return m.group(0)
        fixed[1] += 1
        return 'href="../w/%s"' % tgt
    for fn, page in outpages.items():
        page = re.sub(r'href="\.\./w/([^"#]+\.html)#([^"]+)"', fixlink, page)
        open(os.path.join(dist, "w", fn), "w", encoding="utf-8").write(page)
    print("lien ket neo lien bai", fixed[0], "-> ve dau trang", fixed[1])
    # A-Z
    by = collections.defaultdict(list)
    for t in sorted(seen.values(), key=lambda x: fold(x).lower()):
        c = fold(t[0]).upper()
        by[c if c.isalpha() else "#"].append(t)
    az = ['<h1 class="pg-title">Tất cả bài viết</h1><p class="lead">%d bài, xếp theo tên trang (tên trang giữ nguyên tiếng Anh để liên kết không gãy).</p>' % len(seen)]
    az.append('<nav class="azbar">' + "".join('<a href="#az-%s">%s</a>' % (k, k) for k in sorted(by)) + "</nav>")
    for k in sorted(by):
        az.append('<h2 id="az-%s">%s</h2><ul class="azlist">' % (k, k) + "".join(
            '<li><a href="w/%s.html">%s</a></li>' % (slug(t), html.escape(t)) for t in by[k]) + "</ul>")
    write_simple(dist, "tat-ca.html", "Tất cả bài viết", "\n".join(az), shell, "")
    # trang chu
    home = open(os.path.join(sitedir, "home.html"), encoding="utf-8").read()
    home = re.sub(r"\{\{LINK:([^}]+)\}\}", lambda m: "w/%s.html" % slug(m.group(1)) if m.group(1) in seen.values() else "tat-ca.html", home)
    write_simple(dist, "index.html", "", home, shell, "home")
    dl = open(os.path.join(sitedir, "tai-ve.html"), encoding="utf-8").read()
    write_simple(dist, "tai-ve.html", "Tải bản Việt hóa", dl, shell, "")
    write_simple(dist, "tim-kiem.html", "Tìm kiếm", open(os.path.join(sitedir, "tim-kiem.html"), encoding="utf-8").read(), shell, "search")
    write_simple(dist, "404.html", "Không tìm thấy trang", '<h1 class="pg-title">Không tìm thấy trang</h1><p>Trang này không có trong wiki. Hãy thử <a href="{{ROOT}}tim-kiem.html">tìm kiếm</a> hoặc xem <a href="{{ROOT}}tat-ca.html">danh sách tất cả bài viết</a>.</p>', shell, "")
    json.dump(index, open(os.path.join(dist, "assets", "pages.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    vocab = collections.defaultdict(list)
    for wd, n in wc.most_common():
        f = fold(wd)
        if len(vocab[f]) < 6:
            vocab[f].append(wd)
    vocab = {k: v for k, v in vocab.items() if len(v) > 1 or v[0] != k}
    json.dump(vocab, open(os.path.join(dist, "assets", "vocab.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    shutil.copy(os.path.join(sitedir, "site.config.json"), os.path.join(dist, "site.config.json"))
    open(os.path.join(dist, ".nojekyll"), "w").write("")
    print("trang", len(seen), "thieu html", missing, "-> ", dist)


def write_simple(dist, name, title, body, shell, kind):
    page = (shell.replace("{{PFATTR}}", "").replace("{{TITLE}}", html.escape(title) or "Wiki Stardew Valley Việt hóa").replace("{{BODY}}", body)
            .replace("{{TOC}}", "").replace("{{ORIG}}", ORIG).replace("{{PAGEKIND}}", kind or "page"))
    page = page.replace("{{ROOT}}", "")
    open(os.path.join(dist, name), "w", encoding="utf-8").write(page)


if __name__ == "__main__":
    main(*sys.argv[1:7])
