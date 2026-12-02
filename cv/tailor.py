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

# --------------------------------------------------------------- Pragmatike · UX/UI Designer, boutique hotel / wellness website redesign
h = copy.deepcopy(EN)
h['headline'] = ('Senior UX/UI &amp; Web Designer · Website Redesign, Premium Visual Design, Booking Journeys '
                 '&amp; Brand-to-Digital · Figma')
h['sum'] = ('Senior UX/UI and Web Designer with 13 years across brand, art direction and digital products. I lead website '
            'projects end to end: research, site structure and navigation, wireframes, interactive prototypes, high-fidelity '
            'UI and developer handoff, then quality review through delivery. My background in art direction and brand shows '
            'in typography, spacing, imagery and visual storytelling, and I translate brand guidelines and photography '
            'direction into consistent, conversion-focused web experiences. I have designed and launched booking journeys '
            '(a beauty and wellness booking site where bookings rose 2.5× after launch), premium campaign landing pages for '
            'brands like Netshoes, Apple and Samsung, and my own portfolio site, built from Figma to code. I work closely '
            'with brand and marketing stakeholders and developers, and I use AI tools to speed up exploration and prototyping.')
c = h['jobs'][0]
c[2] = 'Web, UX/UI and visual design across Marketing, Sales and Technology, from brand concept to launched pages.'
c[3] = [
 '<b>CT em Campo, Canaltech × Netshoes (website redesign, end to end):</b> replaced a generic portal template with a dedicated, '
 'premium landing experience: campaign brand and key visual, site structure, layouts, UI, a 2-mode design system and the '
 'launched page. Cut the purchase journey from six steps to three with clear hierarchy, a fixed CTA and a pre-applied coupon. '
 'Delivered solo in 15 days; adopted as the standard for sponsorship projects.',
 '<b>Canaltech Link Hub (web redesign):</b> redesigned the brand\'s link page into an owned site with clear navigation, '
 'refined typography and layout, every interaction state, an accessible consent dialog (WCAG, LGPD) and analytics events; '
 'handed off as a single 55 KB HTML file validated by 176 automated tests.',
 '<b>Site takeovers and campaign pages:</b> designed premium campaign experiences for Apple, Samsung, Huawei, Motorola and '
 'JOVI, translating brand guidelines and key visuals into consistent web, social and display layouts; built an AI workflow in '
 'Figma that rolls out a full campaign in minutes, approved with zero change requests.',
 '<b>ThumbDrop (internal web product):</b> research, user flows, prototypes and UI for a non-designer audience; two iterations '
 'tested with 6 users each; production time from a 30-minute average to 3 minutes.',
 '<b>Art direction and storytelling:</b> visual language and imagery direction for content across YouTube (3.7M), Instagram '
 '(500K+) and WhatsApp (400K+), with more than 50 million views.',
 '<b>Stakeholders:</b> worked directly with marketing, sales leadership, advertisers and developers to keep brand and delivery consistent.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) at Canaltech.']
pp = h['jobs'][1]
pp[3] = [
 '<b>Nega Nagô, beauty and wellness booking website (live at neganago.com):</b> led the full redesign of how clients discover '
 'services and book: research with 4 user profiles in 2 rounds (wireframes, then high-fidelity prototype), service discovery '
 'with art-directed imagery, a booking journey with live price and deposit, real availability from the owner\'s calendar, and '
 'enquiries sent straight to WhatsApp. Built the design system (9 sets, 36 variants) and the published website.',
 '<b>Result:</b> the booking journey went from 6 steps with waiting to 3 without, and bookings rose from 16 to 40 per month '
 '(2.5×; 95% CI 1.37–4.78; p = 0.002).',
 '<b>Vitrine do Artesanato:</b> weekly landing pages for TV campaigns, turning audience into qualified traffic.']
h['skills'] = [
 ('Web and UX/UI design', 'website redesign, information architecture, site structure and navigation, user journeys (discovery, '
  'exploration, enquiry, booking), wireframes, interactive prototypes, high-fidelity UI, responsive and mobile-first design, '
  'conversion-focused design, accessibility (WCAG)'),
 ('Visual design', 'typography, layout and spacing, art direction, photography and imagery direction, visual storytelling, '
  'premium brand expression, translating brand guidelines into digital experiences'),
 ('Delivery', 'developer handoff, design systems and documentation, design QA through implementation, collaboration with brand, '
  'marketing and development partners; HTML, CSS and JavaScript prototypes'),
 ('Research', 'user research, usability testing, user flows, before-and-after impact measurement'),
 ('AI', 'AI-assisted exploration and prototyping (Claude Code, Figma via MCP), generative AI for imagery and motion'),
 ('Tools', 'Figma (components, variants, variables, auto layout), Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['hotel'] = ('Erick_Teixeira_CV_UXUI_Web', h)

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    for key in sys.argv[1:] or VARIANTS:
        name, data = VARIANTS[key]
        open(os.path.join('out', name + '.html'), 'w').write(build(data))
        print('out/' + name + '.html')
