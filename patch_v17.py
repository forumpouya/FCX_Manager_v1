#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V17: live commentary, right column and full time report pass.

NOTE: this patch has already been applied to FCX_Manager.html. It documents the
change set; running it again fails on purpose because every anchor is consumed.

Implements the design brief:
  * the live commentary only shows the last three lines, the rest scrolls
  * the dugout has the same width as the intelligence panel and sticks right
    below it
  * the full time report keeps both crests and the score in a fixed header
    while the match statistics scroll underneath
"""
import io
import os

HTML = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'FCX_Manager.html')

with io.open(HTML, encoding='utf-8') as fh:
    html = fh.read()

orig_len = len(html)
changes = []


def sub(old, new, label, count=1):
    """Replace `old` exactly `count` times, asserting the anchor is unique."""
    global html
    n = html.count(old)
    if n != count:
        raise SystemExit('ANCHOR FAIL [%s]: expected %d occurrence(s), found %d' % (label, count, n))
    html = html.replace(old, new)
    changes.append(label)

sub(u"""#matchOverlay .sideColumn .matchInsights .commentary{height:auto;flex:1 1 auto;min-height:110px}""",
    u"""#matchOverlay .sideColumn .matchInsights .commentary{height:160px;flex:0 0 auto;min-height:0;overflow-y:auto}""",
    u"""shrink the live commentary to three lines""")

sub(u""".matchStage>.sideColumn{grid-column:1;grid-row:1;display:grid;grid-template-rows:minmax(0,1fr) minmax(0,1fr);gap:14px;min-width:0;align-content:stretch}""",
    u""".matchStage>.sideColumn{grid-column:1;grid-row:1;display:grid;grid-template-rows:auto minmax(0,1fr);gap:12px;min-width:0;align-content:start}""",
    u"""the dugout sticks right below the intelligence panel""")

sub(u"""#matchOverlay .sideColumn .matchInsights{padding:14px 16px!important;max-width:none;margin:0;border-radius:14px!important;display:flex;flex-direction:column}""",
    u"""#matchOverlay .sideColumn .matchInsights{padding:12px!important;max-width:none;margin:0;border-radius:14px!important;display:flex;flex-direction:column}""",
    u"""match the width of the two right hand panels""")

sub(u"""  <header class="fullTimeHeader"><div><span class="eyebrow">FULL TIME / MATCH REPORT</span><h2 id="fullTimeTitle" tabindex="-1">سوت پایان مسابقه</h2><p id="fullTimeDescription">مسابقه تمام شد؛ نتیجه و آمار بازی ثبت شدند.</p></div><span id="fullTimeOutcome" class="fullTimeOutcome"></span></header>
""",
    u"""  <header class="fullTimeHeader"><div class="fullTimeHeadRow"><div><span class="eyebrow">FULL TIME / MATCH REPORT</span><h2 id="fullTimeTitle" tabindex="-1">سوت پایان مسابقه</h2><p id="fullTimeDescription">مسابقه تمام شد؛ نتیجه و آمار بازی ثبت شدند.</p></div><span id="fullTimeOutcome" class="fullTimeOutcome"></span></div><div class="ftHero" id="fullTimeHero" aria-label="نتیجه نهایی"></div></header>
""",
    u"""full time header with a fixed score hero""")

sub(u"""  <div class="ftHero" aria-label="نتیجه نهایی">
    <div class="ftTm">${crestSVG(h,118)}<b>${h.name}</b><span class="muted">میزبان</span></div>
    <div class="ftSc"><bdi>${fa(fx.hg)} : ${fa(fx.ag)}</bdi><small>FULL TIME</small></div>
    <div class="ftTm">${crestSVG(a,118)}<b>${a.name}</b><span class="muted">میهمان</span></div>
  </div>
""",
    u"""""",
    u"""the hero leaves the scrolling report body""")

sub(u""" box.innerHTML=`
  <h3 style="margin-bottom:6px">📊 گزارش کامل مسابقه ـ ${resTxt}</h3>""",
    u""" $('fullTimeHero').innerHTML=`
    <div class="ftTm">${crestSVG(h,74)}<b>${h.name}</b><span class="muted">میزبان</span></div>
    <div class="ftSc"><bdi>${fa(fx.hg)} : ${fa(fx.ag)}</bdi><small>FULL TIME</small></div>
    <div class="ftTm">${crestSVG(a,74)}<b>${a.name}</b><span class="muted">میهمان</span></div>`;
 box.innerHTML=`
  <h3 style="margin-bottom:6px">📊 گزارش کامل مسابقه ـ ${resTxt}</h3>""",
    u"""write the hero into the fixed header""")

sub(u""".fullTimeHeader{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:22px 26px;border-bottom:1px solid #afc9d520;flex-shrink:0;background:linear-gradient(120deg,#172f35,#11202d)}
""",
    u""".fullTimeHeader{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:22px 26px;border-bottom:1px solid #afc9d520;flex-shrink:0;background:linear-gradient(120deg,#172f35,#11202d)}
""",
    u"""full time header css""")

with io.open(HTML, 'w', encoding='utf-8') as fh:
    fh.write(html)

print('applied %d change groups (%d -> %d bytes)' % (len(changes), orig_len, len(html)))
for c in changes:
    print('  -', c)
