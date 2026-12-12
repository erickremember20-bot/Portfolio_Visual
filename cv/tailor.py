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

# --------------------------------------------------------------- CGK · Senior Designer & Creative Strategist (e-commerce, Amazon/DTC, performance creative)
e = copy.deepcopy(EN)
e['headline'] = ('Senior Designer &amp; Creative Strategist · E-commerce, Performance Creative, Art Direction '
                 '&amp; AI-Assisted Imagery · Figma, Photoshop')
e['sum'] = ('Senior Designer and Creative Strategist with 13 years in art direction, brand, e-commerce and performance '
            'creative, including 5 years designing for a B2C e-commerce brand. I take a business goal, turn product benefits '
            'and customer insight into a creative approach and a clear brief, and own the work through to delivery while '
            'staying hands-on: product pages, landing pages, campaign key visuals, paid social and display creative, '
            'packaging-style product assets and image retouching and compositing in Photoshop. I build reusable Figma '
            'components and templates to keep brands consistent across SKUs and channels, and I use AI daily for product '
            'imagery, variations and new creative workflows; one of them rolls out a full campaign into 30 ad formats in '
            '11 minutes, approved with zero change requests. Campaigns I designed and directed for Apple, Samsung, Huawei, '
            'Motorola, Netshoes and JOVI have passed 50 million views.')
j = e['jobs'][0]
j[2] = 'Senior visual, e-commerce and performance creative across Marketing, Sales and Technology, in the Growth team.'
j[3] = [
 '<b>Performance creative at scale:</b> own campaign creative from the commercial goal to delivery for brands like Apple, '
 'Samsung, Huawei, Motorola and JOVI: key visuals, site takeovers, Meta (feed, stories, reels), Google Display and Performance '
 'Max. Built an AI workflow on reusable Figma components and templates that rolls out a key visual into 30 formats in 11 min '
 '(vs an estimated 5–7.5 h by hand); the JOVI Y21 Black Friday campaign was approved with zero change requests.',
 '<b>AI-assisted imagery:</b> designed the generative AI production workflow (Higgsfield) adopted by the design and video '
 'teams: product image manipulation and compositing that took hours in Photoshop now takes about 30 minutes; also produced '
 'an AI video campaign featuring Lu do Magalu for Canaltech Ofertas on WhatsApp.',
 '<b>CT em Campo, Canaltech × Netshoes (e-commerce landing page):</b> concept, brand, key visual, 18 assets across 6 placements '
 'and a conversion-focused landing page: the purchase journey went from six steps to three, with clear hierarchy, a fixed CTA '
 'and a pre-applied coupon. Delivered solo in 15 days; adopted as the standard for sponsorship projects.',
 '<b>Creative direction and QA:</b> write briefs and give day-to-day feedback and approvals; built a self-serve version of the '
 'rollout workflow so the sales team can produce on-brand pieces, with automated checks and my visual QA.',
 '<b>Messaging into visual stories:</b> translate commercial rules, product benefits and sponsorship contracts into headlines, '
 'layouts and creative recommendations, working with marketing, sales, leadership and advertisers.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that sped up my team and the teams around it.']
o = e['jobs'][3]
o[3] = ['<b>B2C e-commerce (5 years):</b> product pages, campaign and seasonal creative, product images and print-ready '
        'artwork for a pop culture apparel store, plus a network of 5+ themed social pages that drove audience and traffic to the store.']
t = e['jobs'][2]
t[3] = ['<b>E-commerce and product:</b> Magento store (banners, seasonal campaigns, product page updates) and social media; '
        'trophies and awards for Nike, Google and TOTVS, from 3D model to produced physical piece.']
e['skills'] = [
 ('E-commerce and performance creative', 'product pages, landing pages, conversion-focused layouts, campaign key visuals, '
  'paid social (Meta feed, stories, reels), Google Display and Performance Max, creative variations and testing, '
  'before-and-after performance measurement'),
 ('Creative strategy and direction', 'translating business goals and customer insight into creative approaches, creative '
  'briefs, messaging hierarchy and headline refinement, feedback and approvals, visual QA, guiding partners'),
 ('Visual design', 'art direction, layout, typography, hierarchy, color, composition, visual storytelling, brand consistency '
  'across brands, SKUs and channels'),
 ('Image production', 'Photoshop retouching and compositing, AI-assisted product imagery and video (Higgsfield, Nano Banana, '
  'Kling), print-ready artwork'),
 ('Systems and AI workflows', 'reusable Figma components and templates, variables, auto layout, production-ready files; AI '
  'agents (Claude Code) and Figma via MCP for creative rollout at scale'),
 ('Tools', 'Figma, Photoshop, Illustrator, After Effects, Premiere Pro, Blender')]
VARIANTS['ecom'] = ('Erick_Teixeira_CV_Ecommerce_Creative', e)

# --------------------------------------------------------------- Begun · Brand strategist (AI training: decks, briefs, guidelines)
b = copy.deepcopy(EN)
b['headline'] = ('Creative Director &amp; Brand Designer · Brand Strategy, Campaign Creative, Visual Identity Guidelines, '
                 'Pitch Decks &amp; Creative Briefs')
b['sum'] = ('Creative director and senior brand designer with 13 years in brand, campaigns and digital products, including '
            '6 years leading creative direction at my own studio and 5 years directing brand campaigns in-house at '
            'Canaltech (Magalu Group). I write creative briefs, build brand positioning and visual identity guidelines, '
            'design sponsorship and leadership pitch decks, and ship the campaign creative myself. Work I directed for '
            'Apple, Samsung, Huawei, Motorola, Netshoes and JOVI has passed 50 million views; a sponsorship activation I '
            'led for Netshoes, with its own brand book, became the company standard for sponsored projects. I care about '
            'narrative structure as much as craft: clear messaging hierarchy, one idea per slide, and documents that '
            'stakeholders can act on. I also evaluate and refine AI-generated creative daily as part of my workflow.')
j = b['jobs'][0]
j[2] = 'In-house creative direction and brand design across Marketing, Sales and Technology (Growth team).'
j[3] = [
 '<b>Sponsorship and brand campaign (CT em Campo, Canaltech × Netshoes):</b> built the activation\'s brand and brand book, '
 'key visual, 18 assets across 6 placements and a 2-mode design system; delivered solo in 15 days and adopted as the '
 'standard for sponsored activations with any partner brand.',
 '<b>Campaign creative direction:</b> creative concepts, key visuals and rollouts for Apple, Samsung, Huawei, Motorola and '
 'JOVI across site takeovers, social and display; storytelling and visual language for YouTube (3.7M), Instagram (500K+) and '
 'WhatsApp (400K+), with 50M+ views.',
 '<b>Briefs, guidelines and decks:</b> turned the design team\'s specs and quality rules into written guidelines and a '
 'reusable creative brief (formats, copy, assets, brand rules); designed the leadership pitch deck and interview presentations '
 'for this workflow, and translated sponsorship contracts into creative requirements for advertisers and leadership.',
 '<b>AI creative evaluation:</b> built and reviewed an AI workflow that rolls out a campaign into 30 formats in 11 minutes, '
 'with automated checks and my creative review; every review finding becomes a written rule. Campaign approved with zero '
 'change requests.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it work.']
pp = b['jobs'][1]
pp[3] = [
 '<b>Studio founder and creative director (6 years):</b> brand identity, positioning and creative direction for clients, from '
 'brief to delivery.',
 '<b>Nega Nagô:</b> brand and product for a braiding studio in São Paulo: visual language, art-directed imagery (13 images with '
 'a written visual contract for colour, light and angle), documented design system and website; bookings rose from 16 to 40 per month.',
 '<b>Vitrine do Artesanato:</b> weekly campaign landing pages for the client\'s TV campaigns on RedeTV.']
b['skills'] = [
 ('Brand strategy and identity', 'brand positioning, visual identity systems, brand books and guidelines, multi-brand and '
  'sponsor modes, messaging hierarchy'),
 ('Creative direction', 'campaign concepts, key visuals, creative briefs, art direction, imagery direction, feedback and '
  'approvals, rollout across channels'),
 ('Decks and documents', 'pitch and sponsorship decks, leadership presentations, one-pagers, guideline documents, campaign '
  'plans and trackers, narrative structure and data visualization'),
 ('AI', 'evaluating and refining AI-generated creative, generative AI for images and video, AI workflows in Figma (Claude Code, MCP)'),
 ('Tools', 'Figma, Photoshop, Illustrator, After Effects, Premiere Pro, Google Slides, Keynote, Excel / Google Sheets')]
VARIANTS['brand'] = ('Erick_Teixeira_CV_Brand_Creative_Direction', b)

# --------------------------------------------------------------- AIOS · Web Designer (growth, conversion, AI-native, design to code)
a = copy.deepcopy(EN)
a['headline'] = ('Growth &amp; Web Designer · Conversion-Focused Landing Pages, Funnels and Booking Flows · '
                 'AI-Native Design to Code (Claude Code, Figma MCP)')
a['sum'] = ('Growth and web designer with 13 years in design and digital products, on the Growth team at Canaltech (Magalu Group). '
            'I own pages end to end: find what blocks the user, shape the offer and value proposition, design, build the front-end '
            'and measure the result. My booking flow for a beauty studio (neganago.com) cut the journey from 6 steps to 3 and took '
            'bookings from 16 to 40 per month (2.5×; p = 0.002). I design with hierarchy, copy flow, proof and friction in mind, '
            'not decoration. I am AI-native: I built an AI skill in Claude Code that generates full campaign rollouts inside Figma '
            'via MCP (30 pieces in 11 minutes, approved with zero change requests), and I ship my own designs as code with AI '
            '(HTML, CSS, JavaScript), responsive, accessible and tested with Playwright. Highlight of the Month (September 2026) '
            'for AI work that changed how my team works.')
c = a['jobs'][0]
c[2] = 'Growth team. Landing pages, sponsored pages, campaign creative and internal products, from insight to live page.'
c[3] = [
 '<b>CT em Campo, sponsored deal page (Canaltech × Netshoes):</b> removed everything that led readers away from the purchase '
 '(network ads, recommendations, competing brands) and cut the journey from six steps to three, with a single-column layout, '
 'sticky CTA, pre-applied coupon and live countdown. Brand, 2-mode design system, 18 assets across 6 placements and the coded '
 'landing page, delivered solo in 15 days and adopted as the standard for sponsored projects.',
 '<b>AI rollout skill (Claude Code + Figma MCP):</b> turned the design team\'s specs, quality rules and review history into a '
 'reusable AI skill that rolls out a key visual into every format (site takeover, Meta, Google Display, Performance Max) inside '
 'Figma with real components and variables, plus automated checks. 30 pieces in 11 min 9 s vs an estimated 5–7.5 h by hand; '
 'JOVI Black Friday site takeover in 27 min, approved with zero change requests.',
 '<b>Canaltech Link Hub, owned page replacing Linktree:</b> design system, clear hierarchy across eight destinations, LGPD '
 'consent and first-party click events, shipped as a single 55 KB HTML file with no build step, validated by 176 automated tests.',
 '<b>ThumbDrop, AI thumbnail editor (internal product):</b> research, prototyping and front-end in HTML, CSS and JavaScript with '
 'the Gemini and PhotoRoom APIs; usability tests with 6 people per round; a thumbnail in 3 minutes vs a 30-minute average.',
 '<b>AI in the team workflow:</b> designed the generative AI production workflow (Higgsfield) adopted by the design and video '
 'teams; image work that took hours now takes about 30 minutes.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for this AI work.']
pp = a['jobs'][1]
pp[3] = [
 '<b>Nega Nagô, booking flow (live at neganago.com):</b> replaced an image catalog sent in DMs (13 categories, 40+ price '
 'combinations) with a booking flow: clear service and price discovery, the 30% deposit shown upfront on every price screen, '
 'only free days from the owner\'s Google Calendar, and the client arrives in WhatsApp with everything decided. Research with 4 '
 'user profiles in 2 rounds, design system (9 sets, 36 variants) and the published front-end.',
 '<b>Result:</b> 6 steps with waiting became 3 without, and bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; '
 'p = 0.002), measured before and after launch.',
 '<b>Vitrine do Artesanato:</b> weekly landing pages for the client\'s TV campaigns on RedeTV.']
a['skills'] = [
 ('Conversion and growth design', 'landing pages, funnels, booking and onboarding flows, value propositions and offer hierarchy, '
  'copy flow, social proof, friction reduction, before-and-after impact measurement, first-party click tracking'),
 ('AI-native workflow', 'Claude Code, AI agents and reusable agent skills, MCP with Figma (design to code and code to design), '
  'LLM workflows (Claude, Gemini), generative AI for imagery and video, QA of AI output'),
 ('Design to code', 'HTML, CSS, JavaScript, responsive and mobile-first front-end, page weight and image optimization (WebP), '
  'accessibility (WCAG), automated testing with Playwright'),
 ('Design systems', 'Figma components, variants, variables and auto layout, design tokens mapped to CSS, templates for scale, '
  'multi-brand modes, documentation'),
 ('Research', 'usability testing, user flows, qualitative research, behavior and motivation analysis'),
 ('Tools', 'Figma, Claude Code, Playwright, Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['aios'] = ('Erick_Teixeira_CV_Growth_Web_Designer', a)

# --------------------------------------------------------------- Creative Specialist · AI video, paid social ads, consumer brands
v = copy.deepcopy(VARIANTS['ecom'][1])
v['headline'] = ('Creative Specialist · AI Video Generation (Kling, Higgsfield), Video Editing, Paid Social Ads (Meta) '
                 '&amp; Static Ad Creative for Consumer Brands')
v['sum'] = ('Hands-on creative and graphic designer with 13 years in campaign creative for consumer and tech brands, including '
            '5 years designing for a B2C e-commerce brand. I turn a brief into ready-to-publish assets on my own, from concept '
            'and hook to final delivery: AI-generated video, edited video, static ads and social content. I produce AI video '
            'with Higgsfield, Nano Banana and Kling, including a Black Friday campaign video for Canaltech (Magalu Group), and I '
            'designed the generative AI workflow now used by the design and video teams. I create paid social and display '
            'creative for brands like Apple, Samsung, Motorola, Netshoes and JOVI, and produce variations at scale: one AI '
            'workflow I built rolls out a campaign into 30 ad formats in 11 minutes, approved with zero change requests. '
            'Content I directed has passed 50 million views.')
j = v['jobs'][0]
j[2] = 'Campaign creative, AI video and paid social assets for consumer and tech brands, in the Growth team.'
j[3] = [
 '<b>AI video:</b> produced a generative AI campaign video for Canaltech\'s Black Friday, featuring Lu do Magalu introducing '
 'Canaltech Ofertas on WhatsApp; designed the generative AI production workflow (Higgsfield) adopted by the design and video '
 'teams, so the video team now produces supporting videos and scenes on its own, and image work that took hours takes about 30 minutes.',
 '<b>Paid social and display creative:</b> key visuals and ads for Apple, Samsung, Huawei, Motorola and JOVI across Meta (feed, '
 'stories, reels), Google Display, Performance Max and site takeovers, adapting style and messaging to each brand.',
 '<b>Variations at scale:</b> built an AI workflow that rolls out a key visual into every ad format with brand and safe-area '
 'rules: 30 pieces in 11 min (vs an estimated 5–7.5 h by hand); the JOVI Black Friday campaign was approved with zero change requests.',
 '<b>From brief to delivery, independently:</b> CT em Campo (Canaltech × Netshoes): concept, brand, key visual, 18 assets across '
 '6 placements, motion for Reels and a landing page, delivered solo in 15 days and adopted as the standard for sponsored campaigns.',
 '<b>Content:</b> visual language for YouTube (3.7M), Instagram (500K+) and WhatsApp (400K+) content with 50M+ views; thumbnails '
 'and an AI thumbnail tool for the video team.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce.']
pp = v['jobs'][1]
pp[3] = [
 '<b>AI video projects:</b> experimental short film testing a complete AI production pipeline (concept in Nano Banana 2, '
 'animation in Kling 3.0) and AI brand storytelling and logo animation pieces.',
 '<b>Nega Nagô:</b> brand, 13 art-directed images (with a written visual contract for colour, light and angle) and website for a '
 'braiding studio; bookings rose from 16 to 40 per month.',
 '<b>Vitrine do Artesanato:</b> weekly campaign creative and landing pages for the client\'s TV campaigns on RedeTV.']
v['skills'] = [
 ('AI video and image generation', 'Higgsfield, Kling 3.0, Nano Banana 2, prompt writing for image and video, AI production '
  'pipelines from concept to animation, QA of AI output'),
 ('Video', 'editing and motion in Premiere Pro and After Effects, short-form video for Reels and social'),
 ('Performance and social creative', 'Meta ads (feed, stories, reels), Google Display and Performance Max, static ads, hooks and '
  'concepts, creative variations, safe areas and specs per platform'),
 ('Graphic design', 'layout, typography, hierarchy, color, art direction, key visuals, brand consistency across multiple brands'),
 ('Tools', 'Higgsfield, Kling, Premiere Pro, After Effects, Photoshop, Illustrator, Figma')]
VARIANTS['aivideo'] = ('Erick_Teixeira_CV_Creative_Specialist_AI_Video', v)

# --------------------------------------------------------------- Teachable · Senior Performance Designer (AI-first creative machines)
t = copy.deepcopy(VARIANTS['aivideo'][1])
t['headline'] = ('Senior Performance Designer · AI-First Creative Machines, Paid Social Statics, Motion &amp; AI Video, '
                 'Landing Pages and CRO · Figma, Adobe, Claude Code')
t['sum'] = ('Senior designer with 13 years in design, including 5 years in-house on the Growth team at Canaltech (Magalu Group) '
            'creating paid media creative for Apple, Samsung, Huawei, Motorola, Netshoes and JOVI, and 5 years designing for a B2C '
            'e-commerce brand. I design and produce the creative myself and build AI systems that scale it: an AI skill in Claude '
            'Code that rolls out a key visual into every ad format inside Figma via MCP, on brand, with automated checks (30 pieces '
            'in 11 minutes vs an estimated 5–7.5 h by hand; approved with zero change requests). I produce video without filming, '
            'with generative AI (Higgsfield, Nano Banana, Kling), and designed the AI workflow now used by the design and video teams. '
            'I understand the funnel past the ad: I designed and coded a booking flow that took a business from 16 to 40 bookings '
            'per month (2.5×; p = 0.002), measured before and after launch. Highlight of the Month (September 2026) for AI work.')
j = t['jobs'][0]
j[2] = 'Growth team. Paid media creative, AI creative workflows and conversion pages for consumer and tech brands.'
j[3] = [
 '<b>AI creative machine (Claude Code + Figma MCP):</b> turned the design team\'s specs, brand rules and review history into a '
 'reusable AI skill that generates every format from one key visual (site takeover, Meta feed, stories and reels, Google Display, '
 'Performance Max) with real components and variables, plus automated checks for sizes, safe areas and minimum text size. '
 '30 pieces in 11 min 9 s; JOVI Black Friday site takeover in 27 min, approved with zero change requests. Built a self-serve '
 'version so the sales team can produce on-brand pieces.',
 '<b>AI video and imagery:</b> produced a generative AI campaign video for Canaltech\'s Black Friday (Lu do Magalu introducing '
 'Canaltech Ofertas on WhatsApp); designed the generative AI workflow (Higgsfield) adopted by the design and video teams, cutting '
 'image work from hours to about 30 minutes and letting the video team produce supporting scenes on its own.',
 '<b>Paid media creative:</b> statics, key visuals, motion and site takeovers for Apple, Samsung, Huawei, Motorola and JOVI across '
 'Meta, Google Display and Performance Max; headlines and messaging hierarchy adapted to each brand and placement.',
 '<b>CT em Campo, Canaltech × Netshoes (ad to landing page):</b> concept, key visual, 18 assets across 6 placements, Reels motion '
 'and the coded landing page; cut the purchase journey from six steps to three with a sticky CTA and pre-applied coupon. Solo in '
 '15 days; adopted as the standard for sponsored campaigns.',
 '<b>ThumbDrop, AI tool for the video team:</b> designed and coded an AI thumbnail editor connecting the Gemini and PhotoRoom APIs; '
 'a thumbnail in 3 minutes vs a 30-minute average.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce.']
pp = t['jobs'][1]
pp[3] = [
 '<b>Nega Nagô, booking funnel (neganago.com):</b> research, design system and front-end for a booking flow that shows price and '
 'deposit upfront and removes waiting; 6 steps became 3 and bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; '
 'p = 0.002), measured before and after launch.',
 '<b>AI video projects:</b> experimental short film with a complete AI production pipeline (Nano Banana 2 for concept, Kling 3.0 '
 'for animation) and AI brand storytelling and logo animation pieces.',
 '<b>Vitrine do Artesanato:</b> weekly campaign creative and landing pages for the client\'s TV campaigns on RedeTV.']
t['skills'] = [
 ('AI creative workflows', 'Claude Code, AI agents and reusable skills, MCP with Figma, generative AI APIs (Gemini, PhotoRoom), '
  'Higgsfield, Nano Banana, Kling, prompt writing for image and video, automated QA of AI output'),
 ('Performance creative', 'static ads, carousels, motion and short-form video for Meta (feed, stories, reels), Google Display and '
  'Performance Max, creative variations at scale, platform specs and safe areas, headlines and messaging hierarchy'),
 ('Funnel and conversion', 'landing pages, booking and checkout-style flows, friction reduction, before-and-after impact '
  'measurement, first-party click tracking'),
 ('Design and video', 'art direction, layout, typography, key visuals, brand consistency across brands; motion and editing in '
  'After Effects and Premiere Pro'),
 ('Front-end', 'HTML, CSS, JavaScript, API integration, automated testing with Playwright'),
 ('Tools', 'Figma, Photoshop, Illustrator, After Effects, Premiere Pro, Claude Code, Higgsfield, Kling')]
VARIANTS['teachable'] = ('Erick_Teixeira_CV_Senior_Performance_Designer', t)

# --------------------------------------------------------------- Sr Product Designer · B2C & AI Prototyping (US company, rental search, LatAm remote)
b = copy.deepcopy(EN)
b['headline'] = ('Senior Product Designer · B2C &amp; AI Prototyping · Consumer flows, Design Systems, '
                 'Claude Code and Figma MCP')
b['loc'] = 'São Paulo, Brazil · Remote across Latin America'
b['sum'] = ('Senior Product Designer with 13 years in design and digital products, owning consumer experiences from problem '
            'framing to a shipped flow. My most recent B2C launch is a search-to-booking product: a 40+ price list sent as an '
            'image became a three-step flow where the customer picks a style, sees price and deposit upfront, chooses a free day '
            'from the owner\'s real calendar and books, live at neganago.com. Bookings rose from 16 to 40 per month (2.5×; 95% CI '
            '1.37–4.78; p = 0.002). I use Claude, Claude Code and Figma via MCP to go from idea to a working, code-backed '
            'prototype, test it with users, and refine it into production-quality design and front-end. I build design systems '
            'from the ground up in Figma (components, variants, variables with modes) mapped to CSS tokens, and I take on problems '
            'nobody handed me, like the generative AI workflow I proposed and the design and video teams adopted.')
canal = b['jobs'][0]
canal[2] = ('Product and visual design in the Growth team of a high-traffic tech portal (3.7M YouTube subscribers, 400K+ WhatsApp '
            'members), working across Marketing, Sales and Technology.')
canal[3] = [
 '<b>ThumbDrop, AI-powered product (owner, end to end):</b> framed the problem (every thumbnail queued for the design team), '
 'prototyped V1 in Claude Design, tested it with 6 people, then went back to paper, built V2 with Claude Code ⇄ Figma via MCP '
 'and redesigned it for non-designers, tested again with 6 people. Integrated the Gemini and PhotoRoom APIs with cost shown '
 'before every action. A published thumbnail in 3 minutes in a recorded production vs a 30-minute average before.',
 '<b>CT em Campo, consumer sponsorship surface (Canaltech × Netshoes):</b> replaced the portal template with a dedicated surface: '
 'the purchase journey went from six steps to three, with the coupon pre-applied and a fixed CTA on mobile. Built the brand, a '
 '2-mode design system mapped to CSS, 18 assets across 6 placements and the coded front-end, solo in 15 days; adopted as the '
 'standard for sponsorship projects.',
 '<b>AI rollout skill (Claude Code + Figma MCP):</b> wrote our design team\'s specs, quality rules and review history as an AI '
 'skill that works inside the real Figma file with components, variables and text styles: 30 pieces in 11 min 9 s, '
 'screen-recorded; JOVI Y21 Black Friday campaign approved with zero change requests.',
 '<b>Canaltech Link Hub:</b> design system, accessible consent dialog (LGPD), every interaction state and first-party click '
 'telemetry in a single 55 KB HTML file, validated by 176 automated Playwright assertions.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce design.']
peti = b['jobs'][1]
peti[3] = [
 '<b>Nega Nagô, consumer booking product (owner, end to end, live at neganago.com, 2026):</b> framed the problem (13 categories '
 'and 40+ price combinations in an image sent by DM, every question a round trip), ran usability research with 4 user profiles '
 'in 2 rounds (grey wireframe, then high-fidelity prototype) and redesigned the journey from 6 steps with waiting to 3 without. '
 'Mobile-first UI, copy in the customer\'s own vocabulary, live price and deposit, instant postal-code address lookup and '
 'availability pulled from the owner\'s Google Calendar.',
 '<b>Design system from the ground up:</b> documented in Figma (9 sets, 36 variants) and shipped as the published front-end, '
 'prototyped with Claude Code ⇄ Figma via MCP; Figma-to-code fidelity verified with Playwright at both breakpoints.',
 '<b>Measured outcome:</b> bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; p = 0.002) in a before-and-after analysis.',
 '<b>Vitrine do Artesanato:</b> weekly campaign landing pages turning TV audience into qualified traffic.']
b['skills'] = [
 ('B2C product design', 'end-to-end consumer flows (search, selection, booking, checkout-style journeys), multi-step '
  'flows, problem framing, information architecture, UX writing, system states (empty, loading, error), mobile-first and '
  'responsive web, accessibility (WCAG)'),
 ('AI prototyping', 'Claude, Claude Code and Figma via MCP: idea to working, code-backed prototype (HTML, CSS, '
  'JavaScript, API integration), refined into production design; reusable agent skills; generative AI APIs (Gemini, PhotoRoom); '
  'automated UI tests with Playwright'),
 ('Visual and interaction design', 'UI craft, typography, hierarchy, motion, interaction details and states'),
 ('Figma and design systems', 'components, variants, variables with modes, auto layout, interactive prototypes, design tokens '
  'mapped to CSS, documentation'),
 ('Product thinking', 'usability testing, qualitative research, success metrics, before-and-after measurement, first-party event '
  'tracking, explaining decisions, alternatives and trade-offs, cross-functional work with product, engineering and sales'),
 ('Tools', 'Figma, Claude Code, Claude, Playwright, Photoshop, Illustrator, After Effects')]
VARIANTS['b2c_ai'] = ('Erick_Teixeira_CV_Senior_Product_Designer_B2C_AI', b)

# --------------------------------------------------------------- Magnific · AI Forward Deployed Creative (Enterprise demos and PoCs, LatAm remote)
m = copy.deepcopy(VARIANTS['aivideo'][1])
m['headline'] = ('AI Creative · Generative Image and Video (Higgsfield, Kling, Nano Banana), AI Workflows, '
                 'Proofs of Concept &amp; Client-Ready Creative')
m['loc'] = 'São Paulo, Brazil · Remote across Latin America'
m['sum'] = ('Creative and designer with 13 years in audiovisual content, graphic design and digital products for consumer and tech '
            'brands, now focused on generative AI for image and video. I turn a business need into a working AI solution and get '
            'people to adopt it: on my own initiative I designed the generative AI production workflow (Higgsfield) that the design '
            'and video teams at Canaltech (Magalu Group) now use, so image work that took hours takes about 30 minutes; and I built an '
            'AI skill that rolls out a key visual into 30 ad formats in 11 minutes inside Figma, proven in a screen-recorded scale '
            'test and used on the JOVI Y21 Black Friday campaign, approved with zero change requests. I produce AI video with '
            'Higgsfield, Nano Banana and Kling, including a Black Friday campaign video for Canaltech, and I explain AI to '
            'non-specialists: I taught an AI tools workshop for designers and translate commercial requirements for advertisers, '
            'leadership and engineering. Native Portuguese.')
j = m['jobs'][0]
j[2] = ('Campaign creative, AI image and video, and AI workflows for consumer and tech brands, in the Growth team, working across '
        'Marketing, Sales and Technology.')
j[3] = [
 '<b>AI workflow adopted by other teams:</b> designed the generative AI production workflow (Higgsfield) now used by the design and '
 'video teams: image manipulations that took hours in Photoshop take about 30 minutes, and the video team produces supporting videos '
 'and scenes on its own.',
 '<b>Proof of concept to production:</b> wrote the design team\'s specs, quality rules and review history as an AI skill (Claude Code + '
 'Figma via MCP) that rolls out a key visual into every format (site takeover, Meta, Google Display, Performance Max): 30 pieces in '
 '11 min 9 s, screen-recorded, vs an estimated 5–7.5 h by hand; the JOVI Y21 Black Friday campaign was approved with zero change requests.',
 '<b>AI video:</b> produced a generative AI campaign video for Canaltech\'s Black Friday, featuring Lu do Magalu introducing Canaltech '
 'Ofertas on WhatsApp.',
 '<b>AI product, end to end:</b> ThumbDrop, an AI thumbnail editor for the video team: prototyped, tested with 6 people per round across '
 'two versions, integrated the Gemini and PhotoRoom APIs with cost shown before every action; a thumbnail in 3 minutes in a recorded '
 'production vs a 30-minute average before.',
 '<b>Client needs into creative:</b> translated sponsorship contracts and commercial rules into requirements and creative, aligning '
 'advertisers, leadership and engineering; key visuals and ads for Apple, Samsung, Huawei, Motorola and JOVI.',
 '<b>From brief to delivery, independently:</b> CT em Campo (Canaltech × Netshoes): concept, brand, key visual, 18 assets across 6 '
 'placements, motion for Reels and a landing page, delivered solo in 15 days and adopted as the standard for sponsored campaigns.',
 '<b>Audiovisual content:</b> visual language for YouTube (3.7M), Instagram (500K+) and WhatsApp (400K+) with 50M+ views.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce.']
m['skills'] = [
 ('Generative AI for image and video', 'Higgsfield, Kling 3.0, Nano Banana 2, prompt writing for image and video, AI production '
  'pipelines from concept to animation, QA of AI output, generative AI APIs (Gemini, PhotoRoom)'),
 ('AI workflows and LLMs', 'Claude, Claude Code, Gemini, reusable agent skills, MCP with Figma, turning a team\'s process into an AI workflow'),
 ('Use cases and communication', 'translating client and business needs into creative solutions, structured briefs, storytelling, '
  'teaching AI tools to designers, cross-functional work with Marketing, Sales and Technology'),
 ('Video', 'editing and motion in Premiere Pro and After Effects, short-form video for Reels and social'),
 ('Graphic design and presentation', 'layout, typography, hierarchy, color, art direction, key visuals, brand consistency across '
  'multiple brands, e-commerce creative'),
 ('Tools', 'Higgsfield, Kling, Claude Code, Figma, Premiere Pro, After Effects, Photoshop, Illustrator')]
VARIANTS['magnific'] = ('Erick_Teixeira_CV_AI_Forward_Deployed_Creative', m)

# --------------------------------------------------------------- Uber · Senior Product Designer, Financial Products (São Paulo, hybrid)
u = copy.deepcopy(VARIANTS['b2c_ai'][1])
u['headline'] = ('Senior Product Designer · Mobile-first Commerce &amp; Consumer Products · Motion, Interaction Design, '
                 'Design Systems and AI in the Design Workflow')
u['loc'] = 'São Paulo, Brazil · Hybrid or on-site'
u['sum'] = ('Senior Product Designer with 13 years in design, including consumer e-commerce since 2013, shaping mobile-first '
            'experiences where clarity drives conversion. I simplify complex offers into flows people trust: on a booking product, '
            'a 40+ price list sent as an image became a three-step mobile flow with price and deposit shown upfront and a real '
            'calendar, and bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; p = 0.002). On a sponsorship surface, '
            'the purchase journey went from six steps to three, with the coupon pre-applied. I bring an audiovisual background to '
            'product: motion, transitions and storytelling that make interfaces expressive, alongside design systems, accessibility '
            'and responsive web. I use AI in my workflow with judgement (Claude Code and Figma via MCP, generative AI APIs) and '
            'built a skill and a workflow my teams adopted. I explain design rationale to engineering, sales and leadership in '
            'Portuguese and English.')
canal = u['jobs'][0]
canal[2] = ('Product and visual design in the Growth team of a high-traffic tech portal (3.7M YouTube subscribers, 400K+ WhatsApp '
            'members), working across Marketing, Sales and Technology.')
canal[3] = [
 '<b>CT em Campo, commerce surface (Canaltech × Netshoes):</b> replaced the portal template with a dedicated sponsorship surface: '
 'the purchase journey went from six steps to three, with the coupon pre-applied and a fixed CTA on mobile. Built the brand, a '
 '2-mode design system mapped to CSS, 18 assets across 6 placements, motion for Reels and the coded front-end, solo in 15 days; '
 'adopted as the standard for sponsorship projects.',
 '<b>ThumbDrop, AI-powered product (owner, end to end):</b> framed the problem (every thumbnail queued for the design team), '
 'prototyped and tested with 6 people per round across two versions, redesigned it for non-designers, and integrated the Gemini and '
 'PhotoRoom APIs with cost shown before every action. A published thumbnail in 3 minutes in a recorded production vs a 30-minute average before.',
 '<b>AI in the design workflow:</b> wrote our design team\'s specs, quality rules and review history as an AI skill (Claude Code + '
 'Figma via MCP) working with real components, variables and text styles: 30 pieces in 11 min 9 s, screen-recorded; JOVI Y21 Black '
 'Friday campaign approved with zero change requests. Also designed the generative AI workflow adopted by the design and video teams.',
 '<b>Business requirements into product:</b> translated commercial rules and sponsorship contracts into requirements and interfaces, '
 'aligning advertisers, leadership and engineering.',
 '<b>Canaltech Link Hub:</b> design system, accessible consent dialog (LGPD), every interaction state and first-party click telemetry '
 'in a single 55 KB HTML file, validated by 176 automated Playwright assertions.',
 '<b>Storytelling at scale:</b> visual language for YouTube (3.7M), Instagram (500K+) and WhatsApp (400K+) content with 50M+ views, '
 'with campaigns for Apple, Samsung, Huawei and Motorola.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce design.']
u['skills'] = [
 ('Mobile-first product design', 'end-to-end consumer flows (selection, pricing, booking, checkout-style journeys), simplifying '
  'complex offers, information architecture, UX writing, system states (empty, loading, error), responsive web, accessibility (WCAG)'),
 ('Motion and interaction', 'micro-interactions, transitions and product animation, interactive prototypes, motion and video in '
  'After Effects and Premiere Pro, storytelling through design'),
 ('Figma and design systems', 'components, variants, variables with modes, auto layout, design tokens mapped to CSS, documentation'),
 ('AI in the design workflow', 'Claude, Claude Code and Figma via MCP, reusable agent skills, generative AI APIs (Gemini, PhotoRoom), '
  'judgement and QA of AI output, code-backed prototypes (HTML, CSS, JavaScript), Playwright'),
 ('Product thinking', 'usability testing, qualitative research, success metrics, before-and-after measurement, first-party event '
  'tracking, explaining design rationale to engineering, sales and leadership'),
 ('Tools', 'Figma, After Effects, Premiere Pro, Claude Code, Photoshop, Illustrator, Playwright')]
VARIANTS['uber'] = ('Erick_Teixeira_CV_Senior_Product_Designer_Uber', u)

# --------------------------------------------------------------- TikTok · AI Deployment Strategist, Ads Vertical (ByteDance Brazil)
tk = copy.deepcopy(VARIANTS['magnific'][1])
tk['headline'] = ('AI Creative Technologist · Generative AI Workflows for Advertising (Claude Code, MCP, APIs, Agent Skills), '
                  'Generative Video (Higgsfield, Kling) &amp; Ad Creative at Scale')
tk['loc'] = 'São Paulo, Brazil · Open to remote, hybrid or on-site'
tk['sum'] = ('Designer and builder with 13 years in advertising creative, audiovisual content and digital products, now focused on '
             'deploying generative AI into real ad production. I don\'t just recommend AI, I build it and get teams to adopt it. '
             'At Canaltech (Magalu Group) I turned our design team\'s specs, quality rules and review history into an AI agent skill '
             '(Claude Code + Figma via MCP) that rolls out a key visual into every ad format (Meta, Google Display, Performance Max, '
             'site takeovers): 30 pieces in 11 min 9 s, screen-recorded, vs an estimated 5–7.5 h by hand, and a JOVI Y21 Black '
             'Friday campaign approved by the client with zero change requests. On my own initiative I designed the generative AI '
             'production workflow (Higgsfield) now used by the design and video teams, and I built ThumbDrop, an AI creative tool '
             'integrating the Gemini and PhotoRoom APIs: a thumbnail in 3 minutes vs a 30-minute average before. I produce AI video '
             'with Higgsfield, Kling and Nano Banana, work with advertisers such as Apple, Samsung, Motorola, Netshoes and JOVI, and '
             'translate commercial requirements for advertisers, leadership and engineering.')
j = tk['jobs'][0]
j[2] = ('Ad creative, generative AI workflows and AI tools for a high-traffic tech publisher, in the Growth team, working across '
        'Marketing, Sales (advertisers and sponsorships) and Technology.')
j[3] = [
 '<b>AI deployment, prototype to production:</b> scoped and built an AI agent skill (Claude Code + Figma via MCP) that encodes the '
 'design team\'s specs, brand rules, safe areas and review history, and rolls out a key visual into every ad format inside the real '
 'Figma file with components, variables and text styles. Measured: 30 pieces in 11 min 9 s (screen-recorded) vs an estimated 5–7.5 h by '
 'hand; full site takeover in 27 min; JOVI Y21 Black Friday campaign approved with zero change requests.',
 '<b>Reusable playbook:</b> every review finding becomes a new rule in the skill, so each campaign informs the next '
 'iteration instead of the rules living only in people\'s heads.',
 '<b>Adoption across teams:</b> designed the generative AI production workflow (Higgsfield) now used by the design and video teams: '
 'image manipulations that took hours in Photoshop take about 30 minutes, and the video team produces supporting videos and scenes on its own.',
 '<b>AI creative tool, end to end:</b> ThumbDrop, an AI thumbnail editor: framed the problem, prototyped, ran usability tests with 6 people '
 'per round across two versions and built the front-end with AI tools, integrating the Gemini and PhotoRoom APIs with cost shown before '
 'every call. A published thumbnail in 3 minutes in a recorded production vs a 30-minute average before; six thumbnails live, including a '
 'BYD sponsored editorial.',
 '<b>Generative video for a campaign:</b> produced a generative AI video for Canaltech\'s Black Friday, featuring Lu do Magalu introducing '
 'Canaltech Ofertas on WhatsApp.',
 '<b>Advertiser-facing work:</b> translated sponsorship contracts and commercial rules into requirements and creative, aligning '
 'advertisers, leadership and engineering; ads and key visuals for Apple, Samsung, Huawei, Motorola and JOVI.',
 '<b>Brief to launch, solo:</b> CT em Campo (Canaltech × Netshoes): brand, key visual, 18 assets across 6 placements, motion for Reels '
 'and a coded landing page in 15 days, adopted as the standard for sponsorship projects.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it produce.']
tk['skills'] = [
 ('Building with AI', 'Claude Code, agentic workflows, reusable agent skills, MCP (Model Context Protocol) with Figma, prompt and context '
  'design, generative AI APIs (Gemini, PhotoRoom), automated QA of AI output (Playwright) plus human review'),
 ('Generative video and image', 'Higgsfield, Kling 3.0, Nano Banana 2, prompting for image and video, AI production pipelines from '
  'concept to animation'),
 ('Advertising creative', 'Meta (feed, stories, reels), Google Display, Performance Max, site takeovers, creative variations at scale, '
  'platform specs and safe areas, brand consistency across advertisers'),
 ('Deployment and impact', 'turning a team\'s process into an AI workflow, before-and-after measurement (time, approvals, adoption), '
  'playbooks and rules that improve with each campaign, teaching AI tools to designers'),
 ('Prototyping', 'HTML, CSS, JavaScript, API integration, Figma, usability testing'),
 ('Tools', 'Claude Code, Figma, Higgsfield, Kling, Premiere Pro, After Effects, Photoshop, Illustrator')]
VARIANTS['tiktok'] = ('Erick_Teixeira_CV_AI_Deployment_Strategist_TikTok', tk)

# --------------------------------------------------------------- Deeploy · Product Designer Sênior (grupo educacional, Secretaria e Financeiro, autoatendimento) · PT
from base_cv import PT
dp = copy.deepcopy(PT)
dp['headline'] = ('Product Designer Sênior · Jornadas e fluxos de autoatendimento · Design System, documentação e handoff · '
                  'Decisões com dados')
dp['loc'] = 'São Paulo, SP · Remoto'
dp['sum'] = ('Product Designer Sênior com 13 anos em design e produtos digitais. Trabalho junto de PMs, desenvolvimento e áreas de '
             'negócio desde o início do problema: mapeio a jornada, desenho os fluxos de navegação ponta a ponta e valido com '
             'usuários antes de construir. Meu foco é tirar atrito de jornadas em que a pessoa precisa resolver algo sozinha: no Nega '
             'Nagô, troquei um atendimento manual pelo direct por um fluxo de autoatendimento, o processo caiu de 6 passos com espera '
             'para 3 sem espera e os agendamentos subiram de 16 para 40 por mês (2,5×; IC 95% 1,37–4,78; p = 0,002). Documento as '
             'decisões de design e entrego handoff claro: design system com variantes e tokens, ordem de implementação e conferência '
             'medida entre Figma e código. Antecipo bloqueios técnicos porque também prototipo em código (HTML, CSS e JavaScript). '
             'Há cinco anos no Canaltech (Grupo Magalu), atuo com Marketing, Comercial, Vídeo, Jornalismo e Tecnologia, traduzindo '
             'regras de negócio em requisitos e defendendo as soluções com métricas. Destaque do mês em setembro de 2026.')
cj = dp['jobs'][0]
cj[2] = ('Product design de ponta a ponta no time de Growth, com várias áreas ao mesmo tempo (Marketing, Comercial, Vídeo, '
         'Jornalismo e Tecnologia) e alta demanda de desenvolvimento.')
cj[3] = [
 '<b>ThumbDrop, ferramenta interna para não designers:</b> mapeei a jornada de quem pedia uma thumb à fila do time de design e '
 'desenhei um fluxo guiado em 4 passos para a pessoa resolver sozinha. Testes de usabilidade com 6 pessoas por rodada, em duas '
 'versões: a V1 mostrou que a interface exigia conhecimento de design, e a V2 redesenhou o fluxo para quem não é designer, com '
 'custo visível antes de cada ação e estados de carregamento, falha e nova tentativa. Em uma produção registrada, a thumb ficou '
 'pronta em 3 minutos, contra média de 30 minutos do fluxo antigo.',
 '<b>Documentação e handoff:</b> cada projeto sai com design system documentado (componentes, variantes, variáveis e tokens), '
 'ordem de implementação escrita no próprio arquivo e conferência medida entre Figma e código (Nega Nagô 24/24 medidas, ThumbDrop '
 '15/15, CT em Campo 13/13). No CT em Campo, entreguei ao time de tecnologia um protótipo vivo e interativo em HTML, dentro do '
 'projeto, para apresentar a campanha e usar como referência.',
 '<b>CT em Campo, patrocínio Canaltech × Netshoes:</b> transformei as regras do contrato em requisitos e desenhei a jornada da '
 'página da campanha até a compra, com design system em 2 modos (contraste corrigido de 3,84:1 para 4,55:1, dentro da WCAG), '
 '18 peças em 6 posicionamentos e landing page. Medido na página da campanha: o tempo médio na página subiu 63% (de cerca de '
 '51 s), e quem já chegou decidido concluiu a compra 27% mais rápido (antes, 42 s). Entrega solo em 15 dias, adotada como padrão '
 'para projetos de patrocínio.',
 '<b>Várias áreas, um sistema:</b> traduzi regras comerciais e contratos de patrocínio em requisitos de produto e interfaces, '
 'alinhando prioridade e escopo com anunciantes, lideranças e time técnico. Para o time de jornalismo, desenhei as identidades '
 'do Podcast Canaltech e do CT News, aprovadas e com entrada no ar no início de 2027.',
 '<b>Processo que escala:</b> transformei as specs, as regras de qualidade e o histórico de revisão do time de design em uma skill '
 'de IA (Claude Code + Figma MCP) que desdobra campanhas inteiras no Figma com o design system: 30 peças em 11 min 9 s, medido '
 'e gravado em tela. Concebi o fluxo de IA generativa adotado pelos times de design e de vídeo.',
 '<b>Canaltech Link Hub:</b> design system, consentimento de cookies (LGPD) com diálogo acessível e eventos first-party para ler '
 'o funil depois do lançamento, validado por 176 asserções automatizadas em Playwright.',
 '<b>Reconhecimento:</b> Destaque do mês (setembro de 2026) pelo trabalho com IA que mudou a forma como o meu time e os times '
 'ao redor trabalham.']
pj = dp['jobs'][1]
pj[3] = [
 '<b>Nega Nagô, jornada de agendamento em autoatendimento (2026, no ar em neganago.com):</b> antes, a cliente recebia um catálogo '
 'em imagem pelo direct e cada dúvida era uma ida e volta. Conduzi discovery e testes de usabilidade com 4 perfis em 2 rodadas '
 '(wireframe em cinza e depois protótipo de alta fidelidade), redesenhei a jornada e a arquitetura da informação, com preço e '
 'sinal calculados na hora, linguagem da própria cliente e horários puxados da agenda da dona. Design system documentado '
 '(9 conjuntos, 36 variantes) e front-end publicado.',
 '<b>Resultado medido:</b> o fluxo caiu de 6 passos com espera para 3 sem espera e os agendamentos subiram de 16 para 40 por mês '
 '(2,5×; IC 95% 1,37–4,78; p = 0,002), em análise quantitativa antes e depois do lançamento. Fidelidade entre Figma e código '
 'verificada com Playwright nos dois breakpoints.',
 '<b>Vitrine do Artesanato:</b> landing pages semanais para as campanhas do cliente na RedeTV, convertendo audiência de TV em '
 'tráfego qualificado.']
dp['skills'] = [
 ('Product Design e UX', 'jornadas e fluxos de navegação, fluxos de autoatendimento, arquitetura da informação, product discovery, '
  'pesquisa com usuário (qualitativa e quantitativa), testes de usabilidade, wireframes, prototipação de baixa e alta fidelidade, '
  'UX writing, estados de vazio, carregamento e erro'),
 ('Documentação e handoff', 'documentação de decisões de design, especificação para desenvolvimento, ordem de implementação, design '
  'tokens e mapeamento para CSS, conferência entre Figma e código (Playwright), protótipos navegáveis e em código'),
 ('Design System e UI', 'Figma (componentes, variantes, variáveis com modos, auto layout), consistência visual, design responsivo, '
  'acessibilidade (WCAG), design visual'),
 ('Dados e métricas', 'definição de métrica de sucesso, medição antes e depois, eventos personalizados no GA4, telemetria '
  'first-party, leitura de funil, análise estatística de resultado'),
 ('Colaboração', 'parceria com PMs e desenvolvimento desde o início, várias áreas de negócio ao mesmo tempo, priorização e alinhamento '
  'de escopo, metodologias ágeis (Scrum), design iterativo, workshop de ferramentas de IA para designers'),
 ('Prototipagem em código e IA', 'HTML, CSS, JavaScript, Claude Code, Figma via MCP, APIs de IA generativa (Gemini, PhotoRoom)'),
 ('Ferramentas', 'Figma, Claude Code, Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['deeploy'] = ('Erick_Teixeira_CV_Product_Designer_Senior_Deeploy', dp)

# --------------------------------------------------------------- Compass UOL · UX/UI Product Designer Senior (remoto, discovery, pesquisa, produto transacional) · PT
cp = copy.deepcopy(VARIANTS['deeploy'][1])
cp['headline'] = ('Senior Product Designer · UX/UI · Discovery e pesquisa (qualitativa e quantitativa) · Fluxos, protótipos e '
                  'testes de usabilidade · Design System · IA aplicada')
cp['sum'] = ('Senior Product Designer com 13 anos em design e produtos digitais, atuando de ponta a ponta: discovery, hipóteses, '
             'pesquisa qualitativa e quantitativa, arquitetura da informação, fluxos, wireframes, protótipos de alta fidelidade e '
             'testes de usabilidade. Decido com dados: no Nega Nagô, testei a jornada em 2 rodadas com usuárias (wireframe e alta '
             'fidelidade) antes de construir, e medi o resultado depois do lançamento: o fluxo de agendamento '
             'caiu de 6 passos para 3 e os agendamentos subiram de 16 para 40 por mês (2,5×; IC 95% 1,37–4,78; p = 0,002). Trabalho '
             'junto de PMs, Tecnologia e áreas de negócio, transformando regras e descobertas em requisitos claros e viáveis, com '
             'design system documentado e handoff conferido entre Figma e código. Levo a IA para dentro do processo de design: '
             'Claude Code e Figma via MCP, protótipos em código (HTML, CSS e JavaScript) e uma skill de IA que desdobra campanhas '
             'inteiras no Figma (30 peças em 11 min 9 s). Há cinco anos no Canaltech (Grupo Magalu), no time de Growth. Destaque do '
             'mês em setembro de 2026 pelo trabalho com IA.')
pj = cp['jobs'][1]
pj[3][0] = ('<b>Nega Nagô, produto transacional de agendamento (2026, no ar em neganago.com):</b> no discovery, a dor era um catálogo '
            'em imagem enviado pelo direct, em que cada dúvida virava uma ida e volta. Desenhei um fluxo de '
            'autoatendimento e o testei em pesquisa qualitativa com 4 perfis em 2 rodadas (wireframe em '
            'cinza e depois protótipo de alta fidelidade). Redesenhei a arquitetura da informação e a jornada, com preço e sinal '
            'calculados na hora, linguagem da própria cliente e horários puxados da agenda da dona. Design system documentado '
            '(9 conjuntos, 36 variantes) e front-end publicado.')
cj = cp['jobs'][0]
cj[3] = [cj[3][0],                        # ThumbDrop (pesquisa, V1 -> V2)
 cj[3][2],                                # CT em Campo (jornada de compra, métricas)
 '<b>Métricas e analytics:</b> defino a métrica de sucesso do projeto (no ThumbDrop, o '
 'tempo até a thumb publicada) e instrumento a leitura: eventos '
 'personalizados no GA4, telemetria first-party e análise antes e depois do lançamento.',
 cj[3][1],                                # Documentação e handoff
 cj[3][3],                                # várias áreas
 '<b>IA aplicada ao processo de design:</b> transformei as specs, as regras de qualidade e o histórico de revisão do time de '
 'design em uma skill de IA (Claude Code + Figma MCP) que desdobra campanhas inteiras no Figma com o design system: 30 peças em '
 '11 min 9 s, medido e gravado em tela. Concebi o fluxo de IA generativa adotado pelos times de design e de vídeo, e integrei as '
 'APIs Gemini e PhotoRoom no ThumbDrop.',
 cj[3][6]]                                # Reconhecimento
cp['skills'] = [
 ('Product Design e UX', 'discovery contínuo, formulação de hipóteses, pesquisa qualitativa e quantitativa, testes de usabilidade, '
  'design de interação, arquitetura da informação, jornadas e fluxos de navegação, wireframes, protótipos de baixa e alta '
  'fidelidade, UX writing'),
 ('Design System e UI', 'Figma (componentes, variantes, variáveis com modos, auto layout), design tokens, documentação técnica de '
  'UI, consistência visual, design responsivo, acessibilidade (WCAG)'),
 ('Dados e métricas', 'métrica de sucesso, medição antes e depois, análise estatística de resultado, Google Analytics 4 (eventos '
  'personalizados), telemetria first-party, leitura de funil'),
 ('Produto e colaboração', 'parceria com PMs, Tecnologia e áreas de negócio, tradução de regras de negócio em requisitos, metodologias '
  'ágeis (Scrum), design iterativo, handoff conferido entre Figma e código'),
 ('IA aplicada', 'Claude Code, Figma via MCP, skills reutilizáveis para agentes, APIs de IA generativa (Gemini, PhotoRoom), '
  'Higgsfield, workshop de ferramentas de IA para designers'),
 ('Prototipagem em código', 'HTML, CSS, JavaScript, testes automatizados com Playwright'),
 ('Ferramentas', 'Figma, Claude Code, Higgsfield, Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['compass'] = ('Erick_Teixeira_CV_UXUI_Product_Designer_Senior_Compass', cp)

# --------------------------------------------------------------- Tremendous · Senior Product Designer, Core Product (new-user journeys, remote Americas) · EN
tr = copy.deepcopy(VARIANTS['b2c_ai'][1])
tr['headline'] = ('Senior Product Designer · Self-evident user journeys, product copy and design systems · '
                  'AI prototyping with Claude Code and Figma MCP')
tr['loc'] = 'São Paulo, Brazil · Remote across the Americas'
tr['sum'] = ('Senior Product Designer with 13 years in design and digital products. I own product areas end to end: I scope the '
             'problem, research it, design the flow and the copy, prototype it, test it with users and measure what changed. My '
             'focus is making a journey self-evident for people who did not choose the product and have no time to learn it: on a '
             'booking product, a 40+ price list sent by DM became a three-step self-service flow, and bookings rose from 16 to 40 '
             'per month (2.5×; 95% CI 1.37–4.78; p = 0.002). On an internal tool, testing showed V1 demanded design knowledge, so V2 '
             'was redesigned for non-designers: a published thumbnail in 3 minutes vs a 30-minute average before. I prototype with AI '
             'every day (Claude, Claude Code, Figma via MCP) and bring working, code-backed artifacts to the team. I build design '
             'systems from the ground up and document heavily: Figma files and handoff notes that carry the context, the '
             'constraints and the implementation order, with Figma-to-code fidelity measured. Highlight of the Month at Canaltech '
             '(Magalu Group) in September 2026.')
canal = tr['jobs'][0]
canal[3] = [
 '<b>ThumbDrop, AI-powered internal product (owner, end to end):</b> framed the problem (every thumbnail queued for the design '
 'team) and designed a guided 4-step flow so anyone on the team could get to a finished thumbnail alone. Prototyped V1, tested it '
 'with 6 people, learned it demanded design knowledge, and redesigned V2 for non-designers with Claude Code ⇄ Figma via MCP, tested '
 'again with 6 people. Cost shown before every action, explicit loading, failure and retry states, Gemini and PhotoRoom APIs '
 'integrated. A published thumbnail in 3 minutes in a recorded production vs a 30-minute average before.',
 '<b>Documentation for builders:</b> every project ships with a documented design system (components, variants, variables, tokens), '
 'an implementation order written in the Figma file itself, and a measured Figma-to-code check (24/24, 15/15 and 13/13 measurements '
 'on three products). For CT em Campo, I handed the technology team a live, interactive HTML prototype to present the campaign '
 'and use as reference.',
 '<b>CT em Campo, Canaltech × Netshoes sponsorship:</b> turned contract rules into requirements and designed the campaign page '
 'journey to purchase, with a 2-mode design system (contrast fixed from 3.84:1 to 4.55:1 to meet WCAG), 18 assets across 6 '
 'placements and the landing page, solo in 15 days. Measured on the campaign page: average time on page up 63% (from about 51 s), '
 'and visitors who arrived ready to buy completed the purchase 27% faster (from 42 s). Adopted as the standard for sponsorships.',
 '<b>AI in the design workflow:</b> wrote our design team\'s specs, quality rules and review history as an AI skill (Claude Code + '
 'Figma MCP) that works inside the real Figma file with components, variables and text styles: 30 pieces in 11 min 9 s, '
 'screen-recorded. Proposed the generative AI workflow the design and video teams adopted.',
 '<b>Canaltech Link Hub:</b> design system, accessible consent dialog (LGPD), every interaction state and first-party click '
 'telemetry in a single 55 KB HTML file, validated by 176 automated Playwright assertions.',
 '<b>Recognition:</b> Highlight of the Month (September 2026) for AI work that changed how my team and the teams around it work.']
peti = tr['jobs'][1]
peti[3][0] = ('<b>Nega Nagô, self-service booking product (owner, end to end, live at neganago.com, 2026):</b> framed the problem '
              '(13 categories and 40+ price combinations in an image sent by DM, every question a round trip), ran usability research '
              'with 4 user profiles in 2 rounds (grey wireframe, then high-fidelity prototype) and redesigned the journey from 6 steps '
              'with waiting to 3 without. Wrote all product copy in the customer\'s own vocabulary; live price and deposit, '
              'instant postal-code address lookup and availability pulled from the owner\'s Google Calendar.')
tr['skills'] = [
 ('Product design', 'end-to-end ownership (scope, research, design, measure), new-user and self-service journeys, multi-step flows, '
  'information architecture, interaction design, system states (empty, loading, error, retry), mobile-first and responsive web'),
 ('Content', 'product copy and UX writing in my own designs, written documentation for async teams, bilingual work in Portuguese '
  'and English (my portfolio and CV ship in both)'),
 ('AI prototyping', 'Claude, Claude Code and Figma via MCP: idea to working, code-backed prototype (HTML, CSS, JavaScript, API '
  'integration); reusable agent skills; generative AI APIs (Gemini, PhotoRoom); automated UI checks with Playwright'),
 ('Design systems', 'Figma components, variants, variables with modes, auto layout, design tokens mapped to CSS, documentation, '
  'accessibility (WCAG)'),
 ('Research and measurement', 'usability testing, qualitative research, success metrics, before-and-after measurement with '
  'statistical analysis, GA4 custom events, first-party telemetry'),
 ('Collaboration', 'one designer working with product, engineering and several business teams at once; requirements from business '
  'rules; handoff with implementation order'),
 ('Tools', 'Figma, Claude Code, Claude, Playwright, Photoshop, Illustrator, After Effects')]
VARIANTS['tremendous'] = ('Erick_Teixeira_CV_Senior_Product_Designer_Tremendous', tr)

# --------------------------------------------------------------- AI Designer · generative AI + traditional design for marketing, product and brand · EN
ad = copy.deepcopy(VARIANTS['aivideo'][1])
ad['headline'] = ('AI Designer · Generative AI image and video, brand, marketing and product design · '
                  'Prompting, art direction and production-ready output')
ad['sum'] = ('Designer with 13 years in brand, marketing and digital product design, now working AI-first. I turn ideas into '
             'polished, on-brand work fast: I write and iterate prompts, then art-direct and finish the output in Figma and Adobe '
             'tools until it is production-ready, with a human review of every piece. At Canaltech (Magalu Group) I designed the '
             'generative AI workflow adopted by the design and video teams (image work that took hours now takes about 30 minutes), '
             'built an AI skill that rolls a key visual out into 30 ad formats in 11 minutes inside Figma with our design system, '
             'and scaled two hand-drawn brand identities with AI into patterns, social pieces, site takeovers and a presentation '
             'deck. I also design web and app interfaces and prototype them in HTML and CSS. Named Professional of the Year in '
             'Innovation and Technology at Canaltech (December 2026).')
j = ad['jobs'][0]
j[2] = ('Visual and product design with Marketing, Sales, Video, Journalism and Technology, in the Growth team: paid and organic '
        'media, brand, web and product.')
j[3] = [
 '<b>Recognition:</b> Professional of the Year in Innovation and Technology (December 2026) and Highlight of the Month '
 '(September 2026), for AI work that changed how my team and the teams around it produce.',
 '<b>Generative AI workflow:</b> on my own initiative, tested AI tools and designed the production workflow (Higgsfield) now used '
 'by the design and video teams: image manipulations that took hours in Photoshop take about 30 minutes, and the video team '
 'produces supporting videos and scenes on its own. Made the AI campaign video for Canaltech\'s Black Friday (Lu do Magalu, '
 'animated with Seedance in Higgsfield).',
 '<b>Brand identities scaled with AI:</b> hand-drew the core of Podcast Canaltech and CT News (symbol, logo versions, palette, '
 'typography, rules), then scaled both systems with AI inside Figma: patterns, social pieces, site takeovers and a presentation '
 'deck, every piece reviewed by me against the brand rules. Animated the mobile takeovers in Figma Motion.',
 '<b>Paid and organic media at scale:</b> wrote our team\'s specs, quality rules and review history as an AI skill that rolls a key '
 'visual out into every format (Meta, Google Display, Performance Max, site takeovers) inside the real Figma file: 30 pieces in '
 '11 min 9 s, screen-recorded; the JOVI Black Friday campaign was approved with zero change requests. Ads for Apple, Samsung, '
 'Huawei, Motorola and JOVI.',
 '<b>CT em Campo (Canaltech × Netshoes):</b> concept, brand, key visuals unfolded with AI into the campaign pieces, 18 assets across '
 '6 placements, motion for Reels and a coded landing page, solo in 15 days; contrast fixed from 3.84:1 to 4.55:1 to meet WCAG.',
 '<b>Web and app design:</b> ThumbDrop, an AI thumbnail editor for non-designers (usability tested, Gemini and PhotoRoom APIs, '
 'a thumbnail in 3 minutes vs 30 before); Canaltech Link Hub, an accessible single-file HTML page.']
pp = ad['jobs'][1]
pp[3] = [
 '<b>Nega Nagô:</b> brand, 13 art-directed images (with a written visual contract for colour, light and angle), design system and '
 'website for a braiding studio; bookings rose from 16 to 40 per month.',
 '<b>AI video projects:</b> experimental short film testing a full AI pipeline (concept in Nano Banana 2, animation in Kling 3.0), '
 'AI brand storytelling and logo animation pieces.',
 '<b>Vitrine do Artesanato:</b> weekly campaign creative and landing pages for the client\'s TV campaigns on RedeTV.']
ad['skills'] = [
 ('Generative AI', 'Higgsfield, Nano Banana 2, Kling 3.0, Seedance; prompt writing and iteration for image and video; art '
  'direction and finishing of AI output; testing and adopting new AI tools and workflows; Claude Code and Figma via MCP'),
 ('Design fundamentals', 'layout, typography, color, composition, hierarchy, art direction, brand guidelines and consistency'),
 ('Marketing and brand', 'paid and organic social (Meta feed, stories, reels), Google Display, Performance Max, site takeovers, '
  'key visuals, brand identities, presentation decks'),
 ('Product and web', 'UI/UX, design systems in Figma, usability testing, accessibility (WCAG), HTML, CSS, JavaScript'),
 ('Motion and video', 'Figma Motion, After Effects, Premiere Pro, short-form video, AI video'),
 ('Quality and responsible use', 'human review of every AI output against brand rules, accessibility checks, automated QA with '
  'Playwright'),
 ('Tools', 'Figma, Photoshop, Illustrator, After Effects, Premiere Pro, Higgsfield, Claude Code')]
VARIANTS['aidesigner'] = ('Erick_Teixeira_CV_AI_Designer', ad)

# --------------------------------------------------------------- WeFit · Designer híbrido (UX/serviço + IA + produto + back-end), PT
from base_cv import PT
w = copy.deepcopy(PT)
w['headline'] = ('Senior Product Designer · UX, Design de Serviço e Gestão de Produto com IA · '
                 'Pesquisa, jornadas, protótipos com IA, APIs e back-end')
w['sum'] = ('Product Designer sênior com 13 anos em design e produtos digitais, num perfil híbrido entre negócio, experiência '
            'e tecnologia. Conduzo o produto de ponta a ponta: discovery, pesquisa com usuários, mapeamento de jornada e de '
            'processo, protótipo, priorização do escopo, métrica de sucesso e medição depois do lançamento. Uso IA todos os dias '
            'como ferramenta de trabalho: crio interfaces e protótipos com o Claude Code e o Figma via MCP, escrevi uma skill de IA '
            'que desdobra campanhas inteiras dentro do Figma (30 peças em 11 minutos, aprovadas sem ajuste) e concebi o fluxo de IA '
            'generativa adotado pelos times de design e de vídeo do Canaltech (Grupo Magalu). Converso com engenharia sobre '
            'arquitetura: integrei APIs (Gemini, PhotoRoom, Google Agenda) e entreguei front-ends publicados, testados com '
            'Playwright. Traduzo regras comerciais e contratos em requisitos de produto, alinhando clientes, anunciantes, '
            'lideranças e times de Marketing, Comercial, Vídeo, Jornalismo e Tecnologia. Resultado medido: agendamentos de 16 para '
            '40 por mês em um produto que desenhei e codifiquei. Profissional do Ano em Inovação e Tecnologia 2026 no Canaltech '
            '(Grupo Magalu), pelo trabalho com IA.')
cw = w['jobs'][0]
cw[2] = ('Atuação transversal entre Marketing, Comercial, Vídeo, Jornalismo e Tecnologia, no time de Growth: do problema de '
         'negócio à entrega e à medição.')
cw[3] = [
 '<b>Reconhecimento:</b> Profissional do Ano em Inovação e Tecnologia 2026 (dezembro) e Destaque do mês (setembro de 2026), '
 'pelo trabalho com IA que mudou a forma como o meu time e os times ao redor produzem.',
 '<b>ThumbDrop, produto interno com IA (dono de ponta a ponta):</b> escolhi o problema (toda thumb dependia da fila do time de '
 'design), defini a métrica de sucesso (tempo até a thumb publicada) e o primeiro escopo. Duas versões iterativas, cada uma '
 'validada em testes de usabilidade com 6 pessoas; a V1 mostrou que a interface exigia saber design, e a V2 refez o fluxo para '
 'quem não é designer. Protótipo e front-end feitos com IA, integrando as APIs Gemini e PhotoRoom, com custo em créditos visível '
 'antes de cada chamada e estados de carregamento, falha e nova tentativa. Resultado: thumb pronta em 3 minutos em uma produção '
 'registrada, contra média de 30 minutos antes.',
 '<b>Skill de IA para o processo do time (Claude Code + Figma MCP):</b> mapeei o processo de desdobramento de campanha do time '
 'de design (specs, regras de qualidade e histórico de revisão) e o transformei em uma skill reutilizável que trabalha no arquivo '
 'real do Figma, com componentes, variáveis e estilos. Medido: 30 peças em 11 min 9 s, gravado em tela, contra 5 a 7,5 h '
 'estimadas na mão; campanha de Black Friday da JOVI Y21 aprovada pelo cliente sem nenhum pedido de ajuste. Cada achado de '
 'revisão vira uma regra nova.',
 '<b>IA no fluxo de outros times:</b> concebi por iniciativa própria o fluxo de produção com IA generativa (Higgsfield), hoje '
 'adotado pelos times de design e de vídeo: manipulações que levavam horas no Photoshop passaram a cerca de 30 minutos.',
 '<b>CT em Campo, patrocínio Canaltech × Netshoes:</b> traduzi o contrato de patrocínio em requisitos e redesenhei a jornada de '
 'compra de seis passos para três, com cupom já aplicado e CTA fixo; marca, design system em 2 modos, 18 peças e um protótipo '
 'interativo em HTML entregue ao time de tecnologia. Entrega solo em 15 dias, adotada como padrão para patrocínios. Medido na '
 'página: tempo médio +63% (de cerca de 51 s) e quem chegou decidido comprou 27% mais rápido (antes, 42 s).',
 '<b>Canaltech Link Hub:</b> defini os eventos first-party (clique, inscrição, escolha de consentimento) para ler o funil depois '
 'do lançamento; painel de consentimento acessível (LGPD), sem servidor de aplicação, validado por 176 asserções automatizadas em '
 'Playwright.',
 '<b>Clientes e stakeholders:</b> traduzi regras comerciais e contratos de patrocínio em requisitos e interfaces, alinhando '
 'anunciantes, lideranças e time técnico, em campanhas para Apple, Samsung, Huawei, Motorola e JOVI; criei as identidades Podcast '
 'Canaltech e CT News a pedido do time de jornalismo, escaladas com IA no Figma e aprovadas.']
pw = w['jobs'][1]
pw[3] = [
 '<b>Nega Nagô, produto de agendamento (dono de ponta a ponta, no ar em neganago.com):</b> mapeei o processo real do negócio '
 '(catálogo em imagem no direct, cada dúvida uma conversa de ida e volta) e as cinco restrições da operação, conduzi pesquisa '
 'com 4 perfis em 2 rodadas (wireframe cinza e protótipo de alta fidelidade) e redesenhei a jornada de 6 passos com espera para '
 '3 sem espera. Design system documentado (9 conjuntos, 36 variantes) e front-end publicado; depois do lançamento, a '
 'disponibilidade passou a vir da agenda do Google que a dona já usava (API freeBusy, PHP), sem painel novo para aprender.',
 '<b>Resultado medido:</b> agendamentos de 16 para 40 por mês (2,5×; IC 95% 1,37–4,78; p = 0,002), em análise quantitativa antes '
 'e depois; fidelidade Figma × código verificada com Playwright nos dois breakpoints.',
 '<b>Vitrine do Artesanato:</b> landing pages semanais para as campanhas do cliente na RedeTV.']
w['skills'] = [
 ('IA como ferramenta de trabalho', 'Claude e Claude Code (agentes, skills reutilizáveis), MCP com o Figma e o Higgsfield, Gemini, '
  'design de prompt e de contexto, protótipos e interfaces criados com IA, APIs de IA generativa (Gemini, PhotoRoom), QA do '
  'resultado de IA (checagem automática + revisão humana)'),
 ('UX e pesquisa', 'discovery, pesquisa qualitativa e quantitativa, testes de usabilidade, personas, mapeamento de jornada e de '
  'fluxo, mapeamento de processo e restrições do negócio, arquitetura da informação, UX writing'),
 ('Gestão de produto', 'definição de problema e escopo, priorização, métricas de sucesso, iteração por versões, medição antes e '
  'depois, eventos personalizados no GA4 e telemetria first-party'),
 ('Tecnologia', 'integração de APIs REST (Gemini, PhotoRoom, Google Agenda freeBusy, ViaCEP), HTML, CSS, JavaScript, noções de '
  'PHP, sites estáticos sem servidor de aplicação, testes automatizados com Playwright, handoff para engenharia'),
 ('Design system e UI', 'Figma (componentes, variantes, variáveis com modos, auto layout), tokens e mapeamento para CSS, '
  'documentação, acessibilidade (WCAG)'),
 ('Comunicação', 'apresentações para clientes, anunciantes e lideranças; workshop de ferramentas de IA para designers; colaboração '
  'com Marketing, Comercial, Vídeo, Jornalismo e Tecnologia'),
 ('Ferramentas', 'Figma, Figma Motion, Claude Code, Higgsfield, Playwright, Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['wefit'] = ('Erick_Teixeira_CV_WeFit', w)

# --------------------------------------------------------------- Athena Agentic · User Experience Engineer (EN)
ux = copy.deepcopy(EN)
ux['headline'] = ('User Experience Engineer · Senior Product Designer who ships front-end · '
                  'HTML, CSS, JavaScript, Design Systems, WCAG, AI-assisted coding')
ux['sum'] = ('Senior Product Designer with 13 years in design and digital products who designs and builds the interface himself. '
             'I translate user needs into interaction patterns and ship them as front-end code (HTML, CSS, JavaScript), responsive '
             'and accessible (WCAG), with automated Playwright tests that check the code against the Figma design at every '
             'breakpoint. I code with AI every day (Claude Code, Figma via MCP) and review every line it produces: two products '
             'I designed and built are live, a booking product where bookings rose from 16 to 40 per month and an AI thumbnail '
             'editor that cut a thumbnail from 30 minutes to 3. I build and document design systems (tokens mapped to CSS, '
             'components, states, anatomy, do and don\'t, token-to-code) and run usability tests, iterating on feedback and '
             'analytics. Day to day I work with product, engineering, marketing, sales and editorial teams at Canaltech (Magalu '
             'Group), where I was named Professional of the Year in Innovation and Technology 2026 for my AI work.')
uc = ux['jobs'][0]
uc[2] = ('Product design and front-end in the Growth team, partnering with Technology, Marketing, Sales, Video and Journalism.')
uc[3] = [
 '<b>ThumbDrop, AI thumbnail editor (design + front-end):</b> designed and built the product in HTML, CSS and JavaScript with '
 'AI-assisted coding, integrating the Gemini and PhotoRoom APIs, with explicit loading, failure and retry states and the credit '
 'cost shown before every call. Two iterative versions, each usability-tested with 6 people; V1 testing showed the interface '
 'demanded design knowledge, so V2 rebuilt the flow for non-designers. A thumbnail in 3 minutes in a recorded production vs a '
 '30-minute average before.',
 '<b>Canaltech Link Hub (front-end, accessibility):</b> design system, accessible cookie consent dialog (LGPD) and first-party '
 'telemetry in a single 55 KB HTML file with no build step; every interaction state (hover, press, focus, disabled) designed and '
 'coded; validated by 176 automated Playwright assertions.',
 '<b>AI coding workflow (Claude Code + Figma MCP):</b> wrote our design team\'s specs, quality rules and review history as a '
 'reusable AI skill that builds pieces inside the real Figma file with components, variables and text styles: 30 pieces in 11 '
 'min 9 s, screen-recorded, vs an estimated 5–7.5 h by hand; a Black Friday campaign approved by the client with zero change '
 'requests.',
 '<b>CT em Campo, Canaltech × Netshoes:</b> brand, a 2-mode design system and a live interactive HTML prototype of the landing '
 'page delivered to the technology team; contrast fixed from 3.84:1 to 4.55:1 to meet WCAG; purchase journey cut from six steps '
 'to three. Measured on the campaign page: average time on page up 63% (from about 51 s).',
 '<b>Analytics:</b> defined GA4 custom events and first-party funnel events to read behavior after launch and iterate.',
 '<b>Recognition:</b> Professional of the Year in Innovation and Technology 2026 (December) and Highlight of the Month '
 '(September 2026), for AI work that changed how my team and the teams around it work.']
up = ux['jobs'][1]
up[3] = [
 '<b>Nega Nagô, booking product (design + front-end, live at neganago.com):</b> research with 4 user profiles in 2 rounds (grey '
 'wireframe, then high-fidelity prototype), flow redesigned from 6 steps with waiting to 3 without, and the published front-end '
 'in HTML, CSS and JavaScript (availability from Google Calendar freeBusy via PHP, address lookup by postcode API). Bookings rose '
 'from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; p = 0.002).',
 '<b>Design system and UX documentation:</b> 9 component sets and 36 variants with tokens mapped to CSS, plus six documentation '
 'pages in the production Figma file (map, states, anatomy, do and don\'t, token to code); Figma-to-code fidelity verified with '
 'Playwright at both breakpoints (24/24 measurements).',
 '<b>Vitrine do Artesanato:</b> weekly landing pages for the client\'s TV campaigns on RedeTV.']
ux['skills'] = [
 ('Front-end', 'HTML, CSS, JavaScript (vanilla), responsive layout, design tokens as CSS custom properties, REST API integration, '
  'static sites with no build step, automated UI testing with Playwright'),
 ('AI for coding', 'Claude Code (daily, agentic coding and reusable skills), MCP with Figma, Gemini API; reviewing and testing '
  'AI-written code before it ships'),
 ('UX and interaction design', 'user research, usability testing, interaction patterns and states (loading, empty, error, '
  'retry), information architecture, user flows, UX writing, iteration from analytics (GA4 events)'),
 ('Design systems and accessibility', 'Figma components, variants, variables with modes, auto layout; documentation (states, '
  'anatomy, do and don\'t, token to code); WCAG contrast and focus states'),
 ('Visual design', 'layout, typography, color, brand identity and guidelines, motion'),
 ('Collaboration', 'cross-functional work with product, engineering, marketing, sales and editorial; developer handoff; '
  'Git and GitHub through Claude Code'),
 ('Tools', 'Figma, Claude Code, Playwright, Git, Photoshop, Illustrator, After Effects')]
VARIANTS['athena'] = ('Erick_Teixeira_CV_UX_Engineer_Athena', ux)

# --------------------------------------------------------------- Concentrix · Senior Digital Designer (web, landing pages, campaigns, brand on web)
cx = copy.deepcopy(EN)
cx['headline'] = ('Senior Digital Designer · Websites, Landing Pages &amp; Campaign Experiences · '
                  'Brand on the Web, Figma Component Libraries, CRO, AI Workflows')
cx['sum'] = ('Senior digital designer with 13 years in web, campaign and marketing design, on the Growth team at Canaltech '
             '(Magalu Group), working daily with Marketing, Sales, Video, Journalism and a technology team. I own web work end to '
             'end: audit what blocks the visitor, build each page around one goal, design it on brand, hand it off built to spec '
             'and measure the result. My booking flow for neganago.com cut the journey from 6 steps to 3 and took bookings from 16 '
             'to 40 per month (2.5×; p = 0.002); a sponsored campaign page I designed raised average time on page by 63%. I build '
             'Figma component libraries with variables, modes, tokens and documentation that marketing and engineering can rely on, '
             'and I have turned brand guidelines into full rollouts across web, social, site takeovers and decks. I champion AI in '
             'the workflow: I built an AI skill in Claude Code that rolls a campaign out inside Figma via MCP (30 pieces in 11 '
             'minutes, approved with zero change requests), and designed the generative AI workflow now used by the design and '
             'video teams. Named Professional of the Year in Innovation and Technology 2026 at Canaltech (Magalu Group) for this work.')
cc = cx['jobs'][0]
cc[2] = ('Growth team. Campaign experiences, sponsored landing pages and brand rollouts for advertisers, plus internal products, '
         'from brief to live page.')
cc[3] = [
 '<b>CT em Campo, sponsored campaign page (Canaltech × Netshoes):</b> audited the reader\'s path and removed everything that led '
 'away from the goal (network ads, recommendations, competing brands), cutting the journey from six steps to three: single column, '
 'sticky CTA, pre-applied coupon and live countdown. Brand, 2-mode design system, 18 assets across 6 placements and a live HTML '
 'prototype handed to the technology team; delivered solo in 15 days and adopted as the standard for sponsorship projects. '
 'Measured: average time on page up 63% (from about 51 s), and visitors who arrived ready to buy completed the purchase 27% faster.',
 '<b>Campaign rollout system for the whole team (Claude Code + Figma MCP):</b> turned the design team\'s specs, brand and quality '
 'rules and review history into a reusable AI skill that rolls a key visual out into every format (site takeover, Meta, Google '
 'Display, Performance Max) inside Figma with real components, variables and text styles. 30 pieces in 11 min 9 s vs an '
 'estimated 5–7.5 h by hand; JOVI Black Friday site takeover in 27 min, approved by the client with zero change requests. The '
 '426×100 mobile takeover from that campaign became a Canaltech standard.',
 '<b>Brand guidelines brought to life:</b> created the Podcast Canaltech and CT News identities (requested by the journalism team) '
 'and rolled them out consistently across patterns, social pieces, site takeovers and presentation decks, scaled with AI in Figma '
 'and reviewed piece by piece; animated web takeovers in Figma Motion. Both approved, launching in early 2027.',
 '<b>AI champion:</b> designed, on my own initiative, the generative AI production workflow (Higgsfield) now adopted by the '
 'design and video teams; image work that took hours in Photoshop takes about 30 minutes. Taught an AI tools workshop for designers.',
 '<b>Canaltech Link Hub:</b> owned web page with a clear hierarchy across eight destinations, accessible LGPD consent and '
 'first-party click events, a single 55 KB HTML file validated by 176 automated tests.',
 '<b>Campaigns and content:</b> campaign creative for Apple, Samsung, Huawei, Motorola and JOVI across YouTube (3.7M), Instagram '
 '(500K+) and WhatsApp (400K+); content I directed has passed 50 million views.',
 '<b>Recognition:</b> Professional of the Year in Innovation and Technology 2026 (December) and Highlight of the Month '
 '(September 2026).']
cp = cx['jobs'][1]
cp[3] = [
 '<b>Nega Nagô, website and booking flow (live at neganago.com):</b> audited the client\'s sales path (an image price list sent in '
 'DMs, every question a round trip) and replaced it with a site built around one goal, a confirmed booking: clear service and '
 'price discovery, the deposit shown upfront, only free days from the owner\'s Google Calendar. Research with 4 user profiles in 2 '
 'rounds, brand-led design system (9 sets, 36 variants) documented in Figma (map, states, anatomy, do and don\'t, token to code) '
 'and the published front-end. Bookings rose from 16 to 40 per month (2.5×; 95% CI 1.37–4.78; p = 0.002).',
 '<b>Vitrine do Artesanato:</b> weekly landing pages for the client\'s TV campaigns on RedeTV, turning TV audience into qualified traffic.',
 '<b>Portfolio site (erickteixeira.art):</b> designed and built bilingual (EN/PT), with GA4 custom events for contact, CV download, '
 'video play and scroll depth.']
cx['skills'] = [
 ('Web and campaign design', 'websites, landing pages built around one goal (leads, sign-ups, purchases), campaign experiences, '
  'site takeovers, Meta, Google Display and Performance Max assets, content hierarchy, navigation, responsive design'),
 ('Conversion and analytics', 'page audits, conversion paths, friction reduction, before-and-after impact measurement, Google '
  'Analytics 4 custom events, first-party click tracking'),
 ('Figma and component libraries', 'Figma (components, variants, variables with modes, auto layout, text styles), design tokens '
  'mapped to CSS, page sections and templates, usage documentation, developer handoff'),
 ('Brand', 'visual identity, brand guidelines and rollout across web, social, takeovers and decks, typography, colour, layout'),
 ('AI in design', 'Claude Code, reusable AI skills, Figma via MCP, Higgsfield (image and video), Figma Motion; QA of AI output '
  'against brand rules; teaching AI tools to designers'),
 ('Front-end and accessibility', 'HTML, CSS, JavaScript, WCAG (contrast, focus states), page weight and image optimization '
  '(WebP), automated testing with Playwright'),
 ('Tools', 'Figma, Figma Motion, Claude Code, Higgsfield, Photoshop, Illustrator, After Effects, Premiere Pro')]
VARIANTS['concentrix'] = ('Erick_Teixeira_CV_Senior_Digital_Designer_Concentrix', cx)

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    for key in sys.argv[1:] or VARIANTS:
        name, data = VARIANTS[key]
        open(os.path.join('out', name + '.html'), 'w').write(build(data))
        print('out/' + name + '.html')
