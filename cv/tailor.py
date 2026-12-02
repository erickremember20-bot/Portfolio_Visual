#!/usr/bin/env python3
"""Role-tailored résumés. Each variant reuses the base CV (base_cv.py) and only changes
the headline, summary, bullet wording and skill order to mirror the job's language.
Rule: reword and reorder true facts, never add claims.

Usage:  python3 tailor.py kraken   -> out/Erick_Teixeira_CV_Kraken.html (+ PDF via render.js)
"""
import copy, os, sys
from base_cv import build, EN

VARIANTS = {}

# --------------------------------------------------------------- Kraken · Product Manager (UX + interaction design, social investing)
k = copy.deepcopy(EN)
k['headline'] = ('Senior Product Designer · Interaction Design, Interactive Prototyping (Figma, Code, AI) '
                 '&amp; Product Ownership · User Research, Funnel Metrics')
k['sum'] = ('Senior Product Designer with 13 years building consumer digital products end to end, from choosing the '
            'customer problem to launch and post-launch iteration. I own product decisions on my projects: I define the '
            'scope, what ships first, the success metric and how to measure it, and I design the complete flows myself, '
            'including information hierarchy, copy, defaults, empty states, loading and failure states. I build realistic '
            'interactive prototypes in Figma, in code (HTML, CSS, JavaScript) and with AI tools (Claude Code, Figma via MCP), '
            'and validate them in usability sessions before committing to a build. Research has changed my designs: on a '
            'booking product, testing a grey wireframe before any visual design reshaped the flow, and bookings rose 2.5× after '
            'launch (95% CI 1.37–4.78; p = 0.002). I work with large audience communities (400K+ WhatsApp members, 3.7M YouTube '
            'subscribers) and define first-party event tracking to read funnel data after launch.')
canal = k['jobs'][0]
canal[2] = ('Product and interaction design across Marketing, Sales and Technology (Growth team), owning features '
            'from problem definition to launch.')
canal[3] = [
 '<b>ThumbDrop, AI-powered internal product (owner, end to end):</b> chose the customer problem (every thumbnail queued '
 'for the design team), defined the success metric (time to a published thumbnail) and the first scope. Shipped two iterative '
 'versions, each validated in usability sessions with 6 users; V1 testing showed the interface demanded design knowledge, so '
 'V2 redesigned the flow for non-designers. Built the interactive prototype and front-end with AI tools, integrating the Gemini '
 'and PhotoRoom APIs, with cost shown before every action and explicit loading, failure and retry states. Result: a published '
 'thumbnail in 3 minutes in a recorded production vs a 30-minute average before; six thumbnails live on two YouTube channels.',
 '<b>AI rollout skill (Claude Code + Figma MCP):</b> scoped and built an AI workflow that turns our design team\'s rules and '
 'review history into a reusable skill, then measured it: full site takeover in 27 min vs ~1 day by hand; 30 ad pieces in '
 '11 min, screen-recorded; JOVI Y21 Black Friday campaign approved with zero change requests. Every review finding becomes '
 'a new rule, so each launch informs the next iteration.',
 '<b>Canaltech Link Hub (product owner):</b> replaced a rented link page with an owned product. Defined the first-party '
 'events (link click, newsletter sign-up, consent choice) to read the funnel after launch; designed every interaction state '
 '(hover, press, focus, disabled, accepted), an accessible consent dialog (LGPD) and graceful failure when assets are missing; '
 'validated with 176 automated Playwright assertions.',
 '<b>CT em Campo, Canaltech × Netshoes sponsorship:</b> owned the dedicated product surface from contract constraints to '
 'launch: cut the purchase journey from six steps to three by removing exits, with the coupon pre-applied and a fixed CTA. '
 'Delivered solo in 15 days and adopted as the standard for sponsorship projects.',
 '<b>Audience and community:</b> design work for communities of 400K+ WhatsApp members, 3.7M YouTube subscribers and 500K+ '
 'Instagram followers; content I directed has passed 50 million views.',
 '<b>Stakeholders:</b> translated commercial rules and sponsorship contracts into product requirements, acceptance criteria '
 'and interfaces, aligning advertisers, leadership and engineering.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it work.']
peti = k['jobs'][1]
peti[3] = [
 '<b>Nega Nagô, consumer booking product (owner, end to end, live at neganago.com):</b> defined the problem (a 40+ price list '
 'sent as an image in DMs, every question a round trip), ran usability research with 4 user profiles in 2 rounds (grey '
 'wireframe, then high-fidelity prototype) and redesigned the journey from 6 steps with waiting to 3 without. Designed the '
 'information hierarchy, copy in the customer\'s own vocabulary, live price and deposit feedback, and availability pulled from '
 'the owner\'s Google Calendar. Built the documented design system (9 sets, 36 variants) and the front-end.',
 '<b>Measured outcome:</b> bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; p = 0.002) in a quantitative '
 'before-and-after analysis; 4/4 test participants completed the flow without explanation.',
 '<b>Vitrine do Artesanato:</b> weekly campaign landing pages turning TV audience into qualified traffic.']
k['skills'] = [
 ('Product ownership', 'problem selection and prioritization, scoping an initial release, success metrics, acceptance criteria, '
  'launch and post-launch iteration, funnel analysis, before-and-after impact measurement, first-party event tracking, '
  'stakeholder management'),
 ('Interaction design', 'end-to-end user flows and journeys, information architecture and hierarchy, UX writing and microcopy, '
  'defaults, feedback and system states (empty, loading, error, retry), first-use and repeat-use experiences, mobile-first and '
  'responsive design, accessibility (WCAG)'),
 ('Prototyping', 'realistic interactive prototypes in Figma, in code (HTML, CSS, JavaScript) and with AI tools (Claude Code, '
  'Figma via MCP); transitions and edge-case states; developer handoff with clear flows and states; automated UI tests (Playwright)'),
 ('User research', 'usability testing, moderated sessions, qualitative research, personas and user profiles, research that '
  'changed design decisions, behavior and motivation analysis'),
 ('AI', 'AI agents and agentic workflows (Claude Code), reusable agent skills, MCP, LLM workflows (Claude, Gemini), generative AI '
  'APIs, prompt and context design, QA of AI output'),
 ('Design systems and UI', 'Figma (components, variants, variables, auto layout), design tokens, documentation, visual design'),
 ('Tools', 'Figma, Claude Code, Playwright, Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['kraken'] = ('Erick_Teixeira_CV_Kraken', k)

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    for key in sys.argv[1:] or VARIANTS:
        name, data = VARIANTS[key]
        open(os.path.join('out', name + '.html'), 'w').write(build(data))
        print('out/' + name + '.html')
