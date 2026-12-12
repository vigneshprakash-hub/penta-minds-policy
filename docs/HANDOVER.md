# PMRC Policy Site: handover for Security Operations

Release: policy suite 1.0, effective 15 December 2026 (value set in `source/config.json`)

## 1. What was found in the first-copy drafts (PM_Policies.zip)

| Finding | Where | What this release does |
|---|---|---|
| Privacy and Terms were full-screen accept/deny popups over an embedded copy of the main site. "Deny" locked visitors out. | privacy policy.html, terms and condition.html | Removed. Policies are ordinary pages. Terms bind by use or account sign-up. Consent is collected at the point where data is collected, not by blocking the site |
| Both popups saved acceptance in browser storage under one shared key, keyed by an email address that could be read from the web address (`?email=`). Accepting one counted as accepting the other, and email addresses travelled in URLs. | same | Removed. No browser storage, no emails in URLs. Consent records belong in each platform (see the blueprint, section 7.1) |
| Privacy, Terms, Code of Conduct and Brand text was an outline of instructions ("Describe information actually collected…") with a note that the owner must confirm the clauses. | all four priority files | Rewritten as complete policies in one structure: control block, in-short box, numbered clauses, definitions, roles, exceptions, related policies, review, version history |
| Other three policies had the same outline form and a contact line saying "Replace this placeholder". | cookies, data protection, research and outreach | Rewritten as complete policies in the same structure. Contact is the live address writeus@pentaminds.in |
| Contact links had no `mailto:` so they opened as broken page links. | five pages | Fixed. All links tested |
| Colours were #10284d, #ff922e and #e87924, not the official palette. | all pages | Replaced with navy #062858, orange #F56A01 and white |
| Pages had no version, effective date, owner, canonical address, or 404; the hub page had unclosed tags; footer was fixed over the text; fonts named but never loaded. | all pages | Added. Valid structure, normal footer, system font stacks |
| "Institution" wording and AI-heavy examples. | ROP, Terms | Reworded. Each policy states that the Council researches technologies of all kinds, and that AI is the current focus only because it is the most prominent emerging technology |

## 2. What is in this package

```
public/     upload to policy.pentaminds.in (static files, no server code)
go/         redirect rules and fallback pages for go.pentaminds.in/policy-*
source/     config.json, content/*.md (the policy text), templates/, build.py
docs/       this guide, nginx-policy.conf, footer-snippet.html
```

Policy pages: `/code-of-conduct/`, `/terms/`, `/privacy/`, `/data-protection/`, `/research-outreach/`, `/brand/`, `/cookies/`, plus `/contact/`, `/changelog/`, `/404.html`, `/sitemap.xml`, `/robots.txt`, `/policy-manifest.json`, `/.well-known/security.txt`.

## 3. Short links (go.pentaminds.in)

| Short link | Goes to | Also works |
|---|---|---|
| /policy | policy.pentaminds.in/ | |
| /policy-coc | /code-of-conduct/ | /policy-conduct |
| /policy-tc | /terms/ | /policy-terms |
| /policy-pp | /privacy/ | /policy-privacy |
| /policy-dpp | /data-protection/ | /policy-data-protection |
| /policy-rop | /research-outreach/ | /policy-research, /policy-outreach |
| /policy-bp | /brand/ | /policy-brand |
| /policy-cp | /cookies/ | /policy-cookies |

Print the acronym forms in documents and footers. All are temporary (302) redirects so targets can change.

## 4. Deploying

**policy.pentaminds.in**
1. Create the DNS record for `policy` pointing at the chosen static host or server, with HTTPS.
2. Upload the contents of `public/` as the site root.
3. Apply security headers: `public/_headers` works as is on Cloudflare Pages and Netlify; for Nginx include `docs/nginx-policy.conf`.
4. Confirm `/` , `/privacy/` and `/.well-known/security.txt` load over HTTPS and that old draft addresses (for example `/policies/terms-and-conditions.html`) redirect (rules are in `_redirects` and the Nginx file).

**go.pentaminds.in** (add these routes to the existing short-link setup; do not replace other routes)
- Cloudflare Pages or Netlify: merge `go/_redirects`.
- Nginx: include `go/nginx-go-policy.conf`.
- Apache or cPanel: merge `go/.htaccess`.
- Host with no redirect support: upload the folders in `go/` (each has an `index.html` that forwards with a meta refresh).

**Changing text or values**
1. Edit `source/content/<policy>.md` or `source/config.json` (dates, version, contact, owners).
2. Run `pip install markdown` once, then `python3 source/build.py`.
3. Review the diff, deploy `public/` and `go/`, and record the change in `source/content/changelog.md`.
Never edit the generated HTML.

## 5. Replace the old popups on the Council sites

1. Remove the popup pages and the iframe, the `WEBSITE_URL`/`STORAGE_KEY` code and any stored acceptance data.
2. Paste the footer links from `docs/footer-snippet.html` into every site footer.
3. Add the form notice and unticked checkbox under every form that collects personal data, the pre-join notice before every meeting, and the first-message notice in the website assistant (all in the same file).
4. Add a cookie notice to any site that sets optional cookies (the Cookies Policy says none are set until consent). The policy site itself sets none.

## 6. Values chosen for this release (confirm or change in the text)

| Item | Value used | Where |
|---|---|---|
| Effective date, next review | 15 December 2026, 15 December 2027 | config.json |
| Contact for every route | writeus@pentaminds.in with subject tags [Policy], [Conduct], [Privacy], [Brand], [Cookies], [Research], [Grievance], [Security] | all pages |
| Retention | Enquiries 12 months; assistant chats 90 days; recordings 12 months; attendance 3 years; logs 12 months | Privacy section 9 |
| Response times | Rights requests: acknowledge 7 days, respond 30 days. Grievances: acknowledge 24 hours, resolve 15 days. Conduct: acknowledge 3 working days | Privacy, Terms, Code of Conduct |
| Liability cap | INR 1,000 where nothing was paid | Terms 14.2 |
| Law and courts | Laws of India; courts in India with jurisdiction (no city named) | Terms 15 |
| Appeals | 10 working days to the Advisory Committee | Code of Conduct 16.2 |
| Minimum logo sizes | 24 px (8 mm) compact mark, 120 px (30 mm) full logo | Brand 6.3 |
| Roles named | Executive Director, Managing Director, Data Protection Lead, Head of Research, Head of Outreach, Infrastructure Division, Grievance Officer | all pages |

## 7. Before go-live: must be true or the text must change

1. **Board approval.** Each page says it is approved by the Board of Directors. Record the approval before publishing.
2. **Roles exist.** Data Protection Lead and Grievance Officer are designated, with named people recorded internally. The pages name roles, not people.
3. **Mailbox routing.** Messages tagged `[Conduct: Advisory Committee]` must go only to the Advisory Committee, and `[Conduct]` and `[Privacy]` messages must be restricted to the people who handle them. Set mail rules on writeus@pentaminds.in, or create dedicated mailboxes and update `config.json`.
4. **Privacy matches practice.** Check every collection point listed in Privacy section 4 against what the sites actually collect, and remove or add rows. Confirm the website assistant and meeting platform statements (14.1, 14.2) match how they run.
5. **Cookies match the sites.** Scan each Council site. Cookies section 4.1 says only strictly necessary cookies are set. If any analytics, embed or tracker is found, add it to the policy and add the consent notice before launch.
6. **Retention is enforceable.** Set up the deletion jobs that the retention table promises.
7. **Terms and Privacy legal review.** Have an Indian lawyer review all seven, especially the liability, jurisdiction, children, and data-rights clauses, and confirm the Council's legal form and whether to publish a registered address.
8. **Community mentions.** The Brand Policy names the Ascend Nexus Circle as an example. Remove that line if the community is not yet public.
9. **Logo.** The site shows a text wordmark. Add the official logo files to `public/assets/` and the Brand Policy brand kit when ready.

## 8. Acceptance tests

| # | Test | Pass |
|---|---|---|
| 1 | Open each short link in section 3 | Lands on the right page over HTTPS in one step |
| 2 | Open each page at desktop and mobile widths, keyboard only | Skip link works, focus is visible, tables scroll inside their box, no sideways page scroll |
| 3 | Print each policy | Title, ID, version and effective date appear; navigation is hidden |
| 4 | Run a header scan | Matches `_headers` (CSP, HSTS, nosniff, referrer policy) |
| 5 | Open the browser tools on the policy site | No cookies set, no storage used, no requests to other hosts |
| 6 | Visit each Council site | Footer links present; no old popup; cookie notice only where optional cookies exist |
| 7 | Submit a test form | Notice and unticked checkbox shown; consent recorded with the policy version |
| 8 | Join a test meeting | Pre-join notice shown before recording starts |
| 9 | Send a test email for each subject tag | Reaches only the intended people |
| 10 | Check `/policy-manifest.json` | Lists seven policies with version 1.0 and the right short links |

## 9. Known limits of this release

- No PDF files are generated; visitors use Print or save as PDF. The blueprint's checksum step can be added later.
- No archive of earlier versions exists yet because 1.0 is the first release; when 1.1 is built, copy the old `public/<policy>/` to `public/archive/<policy>/1.0/` and mark it `noindex`.
- The policies are drafted to the structure and standards of Indian data protection and consumer-facing terms, but they are not legal advice and need the review in section 7.
