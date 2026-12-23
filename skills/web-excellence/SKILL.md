---
name: web-excellence
description: Builds and improves websites and web UIs to a high standard - researches similar sites and proposes references, shows mocks before any new UI or large refactor, uses current web platform features checked against Modern Web Guidance for each use case, designs motion and UX from a catalogue of micro-interactions and UX laws, goes into 3D (WebGPU, Blender) when it serves the site, and verifies performance, accessibility and security before calling it done. Use whenever the user asks to create, design, redesign, restyle, refactor or polish a website, landing page, web app UI or component ("crea un sito", "rifai la UI", "migliora il frontend", "build me a landing page"), or to make one faster, safer or more beautiful. Not for backend-only work or a one-line fix.
---

# Web excellence

The goal is a site that moves the craft forward, not a competent template. Do not settle for the safe default: propose the ambitious version, say what it costs, and let the user choose. Ambition never pays for itself with speed, accessibility or security.

## Rules that hold the whole time

- **Look it up, do not remember it.** Before writing each piece of HTML, CSS or client JavaScript, search Modern Web Guidance for that use case (step 3). The platform moves faster than your training.
- **Mock before building** any new UI or large refactor (step 2). No production code until the user has picked.
- **Always optimized.** The budgets in step 5 apply to every change, not to a final clean-up pass.
- **The project wins.** Use its framework, design system and conventions. Propose a new technology or dependency with its reason and cost; do not slip it in.
- **Platform first**, then what is installed, then a new library. A newer native feature beats a library that imitates it.

## 0. Understand

Read the existing code and look at the running site, if there is one. Establish who it is for, the one thing a visitor must do, the content that exists, the devices and browsers to support, and the constraints (brand, stack, hosting). Ask only what you cannot find and what would change the design, all at once. If the project has a `DESIGN.md`, it holds earlier decisions: follow it.

Before a redesign or refactor, record what must not be lost: screenshots of the current pages, the public URLs, forms, analytics events and SEO metadata. Compare against it in step 5; a URL that changes gets a redirect.

## 1. References

Look at what good sites of the same kind do before designing.

- The user named sites: study those.
- They named none: search for them and **propose 3 to 5**, each with a link and one line on what is worth taking (layout, motion, type, an interaction). Ask which direction feels right.

Open them in the browser when a browser tool exists, and judge from screenshots, not from descriptions. Take principles and patterns. Never copy code, copy text, images, logos or a whole visual identity.

## 2. Mocks (stop here)

Required for a new page or UI, a redesign, or a refactor that changes what the user sees or how they move through it. Not for a bug fix or a small tweak.

- Make **2 or 3 directions that really differ** (layout and idea, not three colors of one), each a self-contained HTML file with realistic content, working on mobile and desktop, with the key interaction actually animated.
- Keep them out of the production code (a `mocks/` folder or an artifact), and open or screenshot them yourself before showing them.
- For each: what it is, its main risk, what it costs to build. Say which you recommend.
- **Wait for the user's choice.** Mixing two of them is a normal answer.
- Then write the choice in the project's `DESIGN.md` (direction, references, type and spacing scales, color tokens, motion rules) and keep it current.

A large refactor with no visible change needs a short written plan instead of a picture, and the same wait.

## 3. Modern Web Guidance, per use case

Chrome's official, expert-reviewed guides. If the `modern-web-guidance` skill is installed, invoke it; otherwise use its CLI. One search per use case, in English, described by what it does ("animate a dialog backdrop", "lazy load hero image"), with nothing private from the project in the query:

```bash
npx -y modern-web-guidance@latest search "<use case>" --telemetry=false
npx -y modern-web-guidance@latest retrieve "<id>[,<id>]" --telemetry=false
```

Read the guides you retrieve and follow their fallbacks for the browsers from step 0. On an existing codebase, start with `npx -y modern-web-guidance@latest legacy-scan <paths> --telemetry=false`. If the command is unavailable or finds nothing, search the web (MDN, web.dev, caniuse) and say which source you used.

Candidates to check before reaching for a library: View Transitions, Popover and `<dialog>`, anchor positioning, container queries, `:has()`, scroll-driven animations, `@starting-style`, `linear()` spring easings, Speculation Rules. Support differs: check each one.

## 4. Build

- **Motion, feedback and UX**: read [references/interactions.md](references/interactions.md) before designing any interaction. Choose the ones that help this site; all of them at once is noise.
- **Design**: one type scale, one spacing scale, semantic color tokens, light and dark if the site calls for it. Design every state (loading, empty, error, success, long content), not only the happy one.
- **3D and graphics**: use them when they tell something a flat page cannot. Pick the lightest tool that does it (CSS 3D, then a shader, then three.js or WebGPU), with a static fallback, lazy loading and a pause when off screen. When the result needs real modeling, baking or animation, **ask** whether to use Blender, and drive it **through a Blender MCP server**. If none is connected, say what it adds and help set up the official one from Blender Lab (<https://www.blender.org/lab/mcp-server/>). It runs code inside Blender, so save the file first. Export compressed glTF. Use an installed 3D or WebGPU skill (such as `vgpu`) if there is one.
- Use an installed frontend design skill for visual taste if there is one; this flow and its stops still apply.

### Libraries worth proposing

Only when the platform is not enough. Say why, read the current docs and license before adding one, and load it only where it is used.

| Need | Look at |
| --- | --- |
| WebGPU shaders, compute, generative visuals | [vgpu](https://github.com/vercel-labs/vgpu) by Vercel (the `vercel-labs` one, not a fork) |
| 3D scenes | three.js, React Three Fiber with drei in React |
| A light full-screen shader or effect | OGL |
| Orchestrated or gesture-driven animation | Motion, GSAP |
| Smooth scrolling for a scroll-driven story | Lenis |
| Interactive vector animation | Rive |

This is a starting point, not a limit: search for something better suited to the case.

## 5. Verify

Run the site and check it in a real browser, on a narrow and a wide viewport. Measure; do not assume.

| Area | Bar |
| --- | --- |
| **Speed** | LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 on a throttled mobile profile. Sized, modern-format images; subset fonts; only the JavaScript the page needs. |
| **Accessibility** | WCAG 2.2 AA. Everything works by keyboard with visible focus; contrast; semantic HTML; targets at least 24×24 px (aim for 44 on touch); `prefers-reduced-motion` honored. |
| **Security** | Validation and authorization on the server; output encoded, no unsanitized `innerHTML`; strict CSP, HSTS and the usual headers; `Secure` `HttpOnly` `SameSite` cookies and CSRF protection; no secrets in client code; few, audited dependencies, SRI on third-party scripts. |
| **Robustness** | No console errors; slow network, failed request and no-JavaScript cases behave sensibly. |
| **Privacy** | Collect only what is needed. Where the law asks for consent (GDPR and the like), nothing non-essential loads before it, refusing is as easy as accepting, and there is a privacy notice. Self-host fonts and other assets. |
| **Findability** | Title, description, social preview, semantic headings, structured data where it fits (public sites). |

Measure with `npx -y lighthouse <url>` on a production build, or the browser's performance tools. Lighthouse does not measure INP: interact with the page and record it in the browser, or report Total Blocking Time and say it is a proxy.

For auth, payments, uploads or personal data, look up the current OWASP guidance for that case and run a security review of the change.

## 6. Report

Briefly: what was built, the numbers measured, which guidance was followed, what could not be checked (say so, never report an unmeasured number as met), and one or two next steps that would raise the level further.
