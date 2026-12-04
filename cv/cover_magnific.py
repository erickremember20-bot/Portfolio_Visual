"""Cover letter · Magnific · AI Forward Deployed Creative. Facts only, same as the CV."""
CSS = """@page{size:A4;margin:22mm 22mm 20mm}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Liberation Sans',Arial,Helvetica,sans-serif;color:#222;font-size:10.5pt;line-height:1.5}
h1{font-size:21pt;font-weight:700;letter-spacing:-.01em}
.hl{font-weight:700;font-size:11pt;margin-top:4px}
.meta{color:#555;margin-top:4px;font-size:9.6pt}
hr{border:0;border-top:1.3px solid #222;margin:14px 0 18px}
p{margin:0 0 11px}ul{padding-left:16px;margin:0 0 11px}li{margin:4px 0}"""
BODY = """
<p>Dear Magnific hiring team,</p>
<p>I'm applying for the AI Forward Deployed Creative role because it describes the part of my work I enjoy most: taking a
real business need, building a generative AI solution for it, and showing people it works until they adopt it.</p>
<p>At Canaltech (Magalu Group) I've done this from inside the client side:</p>
<ul>
<li><b>A workflow other teams adopted.</b> On my own initiative I designed a generative AI production workflow with Higgsfield.
The design and video teams now use it: image work that took hours in Photoshop takes about 30 minutes, and the video team
produces supporting videos and scenes on its own.</li>
<li><b>A proof of concept with a measured result.</b> I turned our design team's specs and review history into an AI skill that
rolls out a key visual into every ad format inside Figma. The screen-recorded test produced 30 pieces in 11 minutes, and the
JOVI Y21 Black Friday campaign made this way was approved with zero change requests.</li>
<li><b>AI video for a real campaign.</b> I produced the generative AI video for Canaltech's Black Friday, and I build AI video
pipelines with Nano Banana and Kling, from concept to animation.</li>
</ul>
<p>Before AI, I spent 13 years in audiovisual content, graphic design and e-commerce creative, for brands like Apple, Samsung,
Motorola and Netshoes, with content that has passed 50 million views. That's what lets me judge AI output as a creative, not just
generate it, and present it to a client in their own language. I also translate sponsorship contracts and commercial rules into
creative for advertisers, leadership and engineering, and I taught an AI tools workshop for designers, so explaining AI to
non-specialists is part of my routine.</p>
<p>I learn new tools fast and like to prove a use case with something working rather than a slide. Native Portuguese speaker,
based in São Paulo. My portfolio, with the case studies above and their processes, is at <b>erickteixeira.art</b>.</p>
<p>I'd love to show you what I could build for Magnific's Enterprise clients.</p>
<p>Best regards,<br><b>Erick Teixeira</b></p>"""
html = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Erick Teixeira — Cover Letter</title><style>%s</style></head><body>'
        '<h1>Erick Teixeira</h1><div class="hl">AI Creative · Generative Image and Video, AI Workflows</div>'
        '<div class="meta">São Paulo, Brazil · oerickteixeira@gmail.com · erickteixeira.art · linkedin.com/in/erick-teixeira-031b3a213</div><hr>'
        '%s</body></html>') % (CSS, BODY)
open('out/Erick_Teixeira_Cover_Letter_Magnific.html', 'w').write(html)
print('out/Erick_Teixeira_Cover_Letter_Magnific.html')
