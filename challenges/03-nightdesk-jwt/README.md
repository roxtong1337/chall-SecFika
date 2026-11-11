# SecFika Web CTF 03 — NIGHTDESK

> **Challenge title:** NIGHTDESK — Staff Access Portal  
> **Category:** Web Exploitation  
> **Difficulty:** Easy–Medium  
> **Points:** 250  
> **Flag format:** SecFika{...}

## Participant description (English)

The night shift has ended, but the NIGHTDESK archive is still online. Visitors are given a guest access token and can inspect routine shift records. One document, **ND-900**, remains sealed behind administrator clearance.

Can you convince the archive that you belong behind the desk and recover the director's secret?

*You are not expected to brute-force passwords or scan external hosts. Stay within the challenge application.*

## Deploy to Vercel

Import GitHub repo **roxtong1337/chall-SecFika** as a **new Vercel project**, and configure:

- **Root Directory:** challenges/03-nightdesk-jwt
- **Framework Preset:** Other
- **Build Command:** None (leave empty / default)
- **Output Directory:** leave default (public/ holds static assets)
- **Install Command:** default (npm install, no third-party dependencies)
- **Environment Variables:** SECFIKA_FLAG (custom flag recommended); NIGHTDESK_SIGNING_KEY (random secret recommended)

Deploy. The web UI should be at **/**, and serverless endpoints should be at **/api/session** and **/api/archive**. This challenge does not require Docker, a database, or persistent storage.

**Important:** Do not use the repository's root directory as the Vercel project root. Each challenge is an independent application.

## Local test

Requires Node.js 20+. Run from this directory:

~~~bash
npm test
~~~

For browser testing, use Vercel CLI vercel dev from this directory after linking a Vercel project.

## Organizer notes

The intentional vulnerability exists only in this demonstration app's JWT verifier. Do not reuse it for real authentication. The organizer walkthrough is at **../../organizer/NIGHTDESK_SOLUTION.md** and must not be distributed to participants. The flag is returned only by server-side /api/archive when administrator role is accepted; the frontend does not bundle the flag.
