#!/usr/bin/env python3
"""One-page document checklist PDF for each solution page: mortgages/<slug>/checklist.pdf"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from pages import PAGES
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GREEN, GOLD, INK, MUTED, LINE, PAPER = (HexColor(x) for x in ('#002c1f', '#c2a15b', '#002c1f', '#55645b', '#ddd5c2', '#f4efe3'))

def clean(t):
    return t.replace('’', "'").replace('–', '-').replace('·', '-')

for p in PAGES:
    path = os.path.join(ROOT, 'mortgages', p['slug'], 'checklist.pdf')
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle(f"Document checklist - {clean(p['card'])} | Lenty")
    c.setAuthor('Lenty Mortgage Consultant L.L.C.')
    W, H = A4
    c.setFillColor(GREEN); c.rect(0, H - 150, W, 150, stroke=0, fill=1)
    c.setFillColor(HexColor('#efe3c7')); c.setFont('Times-Roman', 30); c.drawString(48, H - 70, 'Lenty')
    c.setFont('Helvetica', 10); c.setFillColor(GOLD); c.drawString(48, H - 100, 'DOCUMENT CHECKLIST')
    c.setFillColor(HexColor('#efe3c7')); c.setFont('Times-Roman', 20); c.drawString(48, H - 126, clean(p['h1']))
    y = H - 200
    c.setFillColor(MUTED); c.setFont('Helvetica', 10.5)
    c.drawString(48, y, 'Tick each document as you collect it. Your advisor will confirm which ones your bank needs.')
    y -= 40
    for label, items in p['tabs']:
        c.setFillColor(GOLD); c.setFont('Helvetica-Bold', 10); c.drawString(48, y, clean(label).upper())
        y -= 10; c.setStrokeColor(GREEN); c.setLineWidth(1); c.line(48, y, W - 48, y); y -= 30
        for t, s in items:
            c.setStrokeColor(GOLD); c.setLineWidth(1.2); c.circle(60, y + 4, 8, stroke=1, fill=0)
            c.setFillColor(INK); c.setFont('Helvetica', 12.5); c.drawString(84, y, clean(t))
            c.setFillColor(MUTED); c.setFont('Helvetica', 10.5); c.drawRightString(W - 48, y, clean(s))
            y -= 14; c.setStrokeColor(LINE); c.setLineWidth(.6); c.line(84, y, W - 48, y); y -= 26
        y -= 18
    c.setFillColor(PAPER); c.roundRect(48, 60, W - 96, 96, 12, stroke=0, fill=1)
    c.setFillColor(INK); c.setFont('Times-Roman', 16); c.drawString(72, 120, 'Questions about a document?')
    c.setFillColor(MUTED); c.setFont('Helvetica', 10.5)
    c.drawString(72, 98, 'Call or WhatsApp +971 54 244 9656  -  support@lenty.com  -  lenty.com')
    c.drawString(72, 80, 'Lenty Mortgage Consultant L.L.C., Tameem House, Office 2803, Barsha Heights, Dubai')
    c.showPage(); c.save()
    print(path)
