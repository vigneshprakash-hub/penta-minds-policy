#!/usr/bin/env python3
"""
PMRC policy site builder.

  python3 build.py            builds ../public (policy.pentaminds.in) and ../go (go.pentaminds.in/policy-*)

Inputs : config.json, content/*.md, templates/*.html
Needs  : Python 3.9+ and the 'markdown' package (pip install markdown)
Rule   : edit text in content/ or values in config.json, never the generated HTML.
"""
import json, re, shutil, sys, html, hashlib
from pathlib import Path
from urllib.parse import quote
import markdown

ROOT = Path(__file__).resolve().parent
PUB = ROOT.parent / "public"
GO = ROOT.parent / "go"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
POL = CFG["policies"]
BY_SLUG = {p["slug"]: p for p in POL}
BY_ACR = {p["acr"]: p for p in POL}
YEAR = CFG["effective_iso"][:4]


def tpl(name):
    return (ROOT / "templates" / name).read_text(encoding="utf-8")


def fill(text, vars_):
    def sub(m):
        k = m.group(1).strip()
        if k not in vars_:
            raise KeyError(f"Unknown variable {{{{{k}}}}}")
        return str(vars_[k])
    return re.sub(r"\{\{\s*([a-z_]+)\s*\}\}", sub, text)


def content_vars():
    return {
        "org_name": CFG["org_name"], "org_short": CFG["org_short"],
        "contact_email": CFG["contact_email"], "effective": CFG["effective_human"],
        "version": CFG["version"], "about_note": CFG["about_note"],
        "go_host": CFG["go_host"], "policy_host": CFG["policy_host"],
        "main_site": CFG["main_site"], "approver": CFG["approver"],
        "next_review": CFG["next_review_human"],
    }


def resolve_links(md_text):
    # {{link:privacy}} -> /privacy/   {{short:pp}} -> go.pentaminds.in/policy-pp
    md_text = re.sub(r"\{\{link:([a-z-]+)\}\}", lambda m: "/" + m.group(1) + "/", md_text)
    md_text = re.sub(r"\{\{short:([a-z]+)\}\}", lambda m: f"{CFG['go_host']}/policy-{m.group(1)}", md_text)
    return md_text


def split_front(text):
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, flags=re.S)
    if not m:
        raise ValueError("missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)


def render_md(md_text):
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists", "attr_list", "md_in_html", "smarty"],
                           extension_configs={"toc": {"toc_depth": "2"}})
    out = md.convert(md_text)
    out = re.sub(r"<table>", '<div class="table-wrap" tabindex="0" role="region" aria-label="Table, scrolls sideways on small screens"><table>', out)
    out = out.replace("</table>", "</table></div>")
    toc = "".join(f'<li><a href="#{t["id"]}">{html.escape(html.unescape(re.sub(r"<[^>]+>", "", t["name"])), quote=False)}</a></li>'
                  for t in md.toc_tokens)
    return out, toc


def history_md():
    rows = ["## Version history", "", "| Version | Date | Change | Approved by |", "|---|---|---|---|",
            f"| {CFG['version']} | {CFG['effective_human']} | First production release. Replaces the working drafts of 5 December 2026. | {CFG['approver']} |"]
    return "\n".join(rows) + "\n"


def footer_links():
    return "".join(f'<li><a href="/{p["slug"]}/">{p["title"]}</a></li>' for p in POL)


def page(title, desc, path, body, nav=""):
    v = {**content_vars(), "title_tag": f"{title} | {CFG['org_name']}", "description": html.escape(desc, quote=True),
         "canonical": f"{CFG['policy_host']}{path}", "body": body, "footer_links": footer_links(), "year": YEAR,
         "nav_home": ' aria-current="page"' if nav == "home" else "",
         "nav_contact": ' aria-current="page"' if nav == "contact" else "",
         "nav_changelog": ' aria-current="page"' if nav == "changelog" else ""}
    return fill(tpl("page.html"), v)


def write(path, text):
    p = PUB / path.lstrip("/")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def build_policy(p):
    raw = (ROOT / "content" / f"{p['slug']}.md").read_text(encoding="utf-8")
    meta, rest = split_front(raw)
    m = re.search(r"<!--in-short-->(.*?)<!--/in-short-->", rest, flags=re.S)
    if not m:
        raise ValueError(p["slug"] + ": missing in-short block")
    in_short_md = m.group(1).strip()
    rest = rest.replace(m.group(0), "")
    cv = content_vars()
    body_md = resolve_links(fill(rest, cv)) + "\n" + history_md()
    in_short_html, _ = render_md(resolve_links(fill(in_short_md, cv)))
    content_html, toc = render_md(body_md)
    v = {**cv, "title": p["title"], "summary": meta.get("summary", p["summary"]), "id": p["id"], "acr": p["acr"],
         "status": CFG["suite_status"], "owner": p["owner"], "toc": toc, "in_short": in_short_html,
         "content": content_html, "canonical": f"{CFG['policy_host']}/{p['slug']}/",
         "subject_enc": quote(f"[{p['title']}] ")}
    body = fill(tpl("policy_body.html"), v)
    write(f"{p['slug']}/index.html", page(p["title"], p["summary"], f"/{p['slug']}/", body))


def build_plain(slug, nav):
    raw = (ROOT / "content" / f"{slug}.md").read_text(encoding="utf-8")
    meta, rest = split_front(raw)
    cv = content_vars()
    content_html, toc = render_md(resolve_links(fill(rest, cv)))
    v = {**cv, "title": meta["title"], "summary": meta["summary"], "toc": toc, "content": content_html}
    body = fill(tpl("plain_body.html"), v)
    write(f"{slug}/index.html", page(meta["title"], meta["summary"], f"/{slug}/", body, nav))


def build_hub():
    items = []
    for p in POL:
        items.append(
            f'<li><span class="no">{p["n"]}</span><div><h3><a href="/{p["slug"]}/">{p["title"]}</a></h3>'
            f'<p>{html.escape(p["summary"])}</p><span class="meta">{html.escape(p["audience"])}. Version {CFG["version"]}, effective {CFG["effective_human"]}. Owner: {p["owner"]}.</span></div>'
            f'<div class="go">Short link<code>go.pentaminds.in/policy-{p["acr"]}</code></div></li>')
    mail = CFG["contact_email"]
    helps = [
        ("Report a concern about behaviour", f"mailto:{mail}?subject={quote('[Conduct] ')}", "Code of Conduct, section on reporting"),
        ("Make a privacy request or complaint", f"mailto:{mail}?subject={quote('[Privacy] ')}", "Access, correct, erase, withdraw consent"),
        ("Ask to use the Council name or logo", f"mailto:{mail}?subject={quote('[Brand] ')}", "Brand Policy, permission process"),
        ("Make a general complaint", f"mailto:{mail}?subject={quote('[Grievance] ')}", "Contact and complaints page"),
        ("Report a security problem", "/.well-known/security.txt", "Security contact"),
    ]
    help_links = "".join(f'<li><a href="{h}">{t}</a><span>{d}</span></li>' for t, h, d in helps)
    v = {**content_vars(), "status": CFG["suite_status"], "register": "".join(items), "help_links": help_links}
    body = fill(tpl("hub_body.html"), v)
    desc = "Code of Conduct, Terms and Conditions, Privacy Policy, Data Protection Policy, Research and Outreach Policy, Brand Policy and Cookies Policy of the Penta Minds Research Council."
    write("index.html", page("Policies and guidelines", desc, "/", body, "home"))


def build_404():
    body = ('<main id="main" class="hub"><div class="doc"><h1>Page not found</h1>'
            '<p>That address does not match a policy page. Start from the <a href="/">list of all policies</a> '
            f'or write to <a href="mailto:{CFG["contact_email"]}">{CFG["contact_email"]}</a>.</p></div></main>')
    t = page("Page not found", "Page not found.", "/404.html", body)
    t = t.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex">')
    write("404.html", t)


def build_machine_files():
    base = CFG["policy_host"]
    urls = ["/"] + [f"/{p['slug']}/" for p in POL] + ["/contact/", "/changelog/"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"<url><loc>{base}{u}</loc><lastmod>{CFG['effective_iso']}</lastmod></url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    manifest = {"entity": "pmrc", "suite_version": CFG["version"], "effective": CFG["effective_iso"],
                "contact": CFG["contact_email"], "policies": []}
    for p in POL:
        src = (PUB / p["slug"] / "index.html").read_bytes()
        manifest["policies"].append({
            "id": p["id"], "slug": p["slug"], "title": p["title"], "version": CFG["version"],
            "major": int(CFG["version"].split(".")[0]), "status": "in-force", "effective": CFG["effective_iso"],
            "owner": p["owner"], "url": f"{base}/{p['slug']}/", "short": f"{CFG['go_host']}/policy-{p['acr']}",
            "requiresAcceptance": p["slug"] in ("code-of-conduct", "data-protection", "research-outreach"),
            "sha256": hashlib.sha256(src).hexdigest()})
    write("policy-manifest.json", json.dumps(manifest, indent=2) + "\n")
    write(".well-known/security.txt",
          f"Contact: mailto:{CFG['contact_email']}\nExpires: {int(YEAR)+1}-12-15T00:00:00Z\nPreferred-Languages: en\n"
          f"Canonical: {base}/.well-known/security.txt\nPolicy: {CFG['go_host']}/policy\n")
    headers = (
        "/*\n"
        "  Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
        "object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'\n"
        "  Strict-Transport-Security: max-age=31536000; includeSubDomains\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: geolocation=(), camera=(), microphone=(), interest-cohort=()\n"
        "  Cross-Origin-Opener-Policy: same-origin\n"
        "/assets/*\n  Cache-Control: public, max-age=86400\n"
        "/policy-manifest.json\n  Access-Control-Allow-Origin: *\n  Cache-Control: public, max-age=300\n")
    write("_headers", headers)
    legacy = {"/policy.html": "/", "/policies/terms-and-conditions.html": "/terms/",
              "/policies/code-of-conduct.html": "/code-of-conduct/", "/policies/data-protection-policy.html": "/data-protection/",
              "/policies/research-and-outreach-policy.html": "/research-outreach/", "/policies/brand-policy.html": "/brand/",
              "/policies/cookies-policy.html": "/cookies/", "/privacy-policy.html": "/privacy/",
              "/terms-and-condition.html": "/terms/"}
    write("_redirects", "# Old draft addresses, permanent\n" + "\n".join(f"{a} {b} 301" for a, b in legacy.items()) + "\n")
    nginx = (
        "# policy.pentaminds.in, static files. Include inside the server block for that host.\n"
        "root /var/www/policy.pentaminds.in;\nindex index.html;\nerror_page 404 /404.html;\n"
        "add_header Content-Security-Policy \"default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'\" always;\n"
        "add_header Strict-Transport-Security \"max-age=31536000; includeSubDomains\" always;\n"
        "add_header X-Content-Type-Options nosniff always;\nadd_header Referrer-Policy strict-origin-when-cross-origin always;\n"
        "add_header Permissions-Policy \"geolocation=(), camera=(), microphone=(), interest-cohort=()\" always;\n"
        "location / { try_files $uri $uri/ =404; }\n"
        "location /assets/ { add_header Cache-Control \"public, max-age=86400\"; }\n"
        + "".join(f"location = {a} {{ return 301 {b}; }}\n" for a, b in legacy.items()))
    (PUB.parent / "docs").mkdir(exist_ok=True)
    (PUB.parent / "docs" / "nginx-policy.conf").write_text(nginx, encoding="utf-8")


def go_routes():
    routes = {"/policy": f"{CFG['policy_host']}/"}
    for p in POL:
        target = f"{CFG['policy_host']}/{p['slug']}/"
        routes[f"/policy-{p['acr']}"] = target
        for a in p["aliases"]:
            routes[f"/policy-{a}"] = target
    return routes


def build_go():
    if GO.exists():
        shutil.rmtree(GO)
    GO.mkdir(parents=True)
    routes = go_routes()
    lines = ["# go.pentaminds.in, policy short links (temporary redirects so targets can change)"]
    for a, b in routes.items():
        lines += [f"{a} {b} 302", f"{a}/ {b} 302"]
    (GO / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")
    nginx = ["# go.pentaminds.in, add inside the server block for that host."]
    nginx += [f"location = {a} {{ return 302 {b}; }}\nlocation = {a}/ {{ return 302 {b}; }}" for a, b in routes.items()]
    (GO / "nginx-go-policy.conf").write_text("\n".join(nginx) + "\n", encoding="utf-8")
    ht = ["# go.pentaminds.in, Apache (.htaccess, mod_alias)", "RewriteEngine Off"]
    ht += [f"Redirect 302 {a} {b}" for a, b in routes.items()]
    (GO / ".htaccess").write_text("\n".join(ht) + "\n", encoding="utf-8")
    # Static fallback pages for hosts that cannot do server redirects (meta refresh, no scripts).
    for a, b in routes.items():
        d = GO / a.lstrip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting</title>'
            f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={b}">'
            f'<link rel="canonical" href="{b}"></head><body><p>Redirecting to <a href="{b}">{b}</a>.</p></body></html>\n',
            encoding="utf-8")
    (GO / "routes.json").write_text(json.dumps(routes, indent=2) + "\n", encoding="utf-8")


def main():
    if PUB.exists():
        for child in PUB.iterdir():
            if child.name != "assets":
                shutil.rmtree(child) if child.is_dir() else child.unlink()
    for p in POL:
        build_policy(p)
    build_plain("contact", "contact")
    build_plain("changelog", "changelog")
    build_hub()
    build_404()
    build_machine_files()
    build_go()
    print("Built", len(POL), "policies,", len(go_routes()), "short-link routes")


if __name__ == "__main__":
    sys.exit(main())
