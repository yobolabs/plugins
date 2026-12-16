"""Deck language. English is built in; this module turns the built page into another language.

brand.json: "lang": "id" gives an Indonesian deck (fixed labels, day and month names, date order). Without "lang",
or with "en", nothing changes. The text you write in audit.json, plan.json and brand.json is never touched: write
that in the deck's language yourself.

Every fixed English string must be found in the page, or the build stops (a string of a section the deck left out,
SECTION_OF, is checked only when that section is built). That way a design change cannot leave a half-translated
deck unnoticed. To add a language: add its table to TABLES.
"""
import re, sys

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
HARI = {"Mon": "Sen", "Tue": "Sel", "Wed": "Rab", "Thu": "Kam", "Fri": "Jum", "Sat": "Sab", "Sun": "Min"}

# exact string in the English page -> Indonesian
ID_PAIRS = [
 ('<html lang="en">', '<html lang="id">'),
 ('content:" the plan"', 'content:""'), ('content:"Fix: "', 'content:"Solusi: "'),
 (": audit and ", ": audit dan rencana "), (" plan</title>", "</title>"),
 ("Prepared for ", "Disiapkan untuk "), (" by Yobo</p>", " oleh Yobo</p>"),
 ("Welcome to Yobo.", "Selamat datang di Yobo."),
 ("</b> targets met", "</b> target tercapai"),
 ('<p class="kick">Diagnostic</p>', '<p class="kick">Diagnosis</p>'),
 ('<p class="kick">The plan</p>', '<p class="kick">Rencananya</p>'),
 ('<p class="kick">Your week with Yobo</p>', '<p class="kick">Seminggu bersama Yobo</p>'),
 ('One week, start to finish. <span class="g">Monday starts with a review.</span>', 'Satu minggu, dari awal sampai akhir. <span class="g">Senin dimulai dengan evaluasi.</span>'),
 ("<b>Weekly review</b><span>Last week&#39;s numbers and this week&#39;s posts, in one message</span>", "<b>Evaluasi mingguan</b><span>Angka minggu lalu dan draf post minggu ini, dalam satu pesan</span>"),
 ("</i>You approve</span>", "</i>Kamu yang setujui</span>"),
 ("<b>Next week drafted</b>", "<b>Draf minggu depan siap</b>"), (" posts ready for Monday</span>", " draf post siap untuk Senin</span>"),
 ("</i>Day off</span>", "</i>Libur</span>"),
 ("<b>No post today</b><span>The feed rests</span>", "<b>Tidak ada post</b><span>Feed istirahat</span>"),
 ("</i>What the Monday review shows</p>", "</i>Isi evaluasi hari Senin</p>"),
 ('Your feed today, <span class="g">and after the makeover.</span>', 'Feed kamu hari ini, <span class="g">dan setelah dirapikan.</span>'),
 ("<span>Problem</span><span>Fix</span><span>How we track it</span>", "<span>Masalah</span><span>Solusi</span><span>Cara memantaunya</span>"),
 ('class="on">Makeover</button>', 'class="on">Sesudah</button>'), ('<button data-ba="0">Today</button>', '<button data-ba="0">Hari ini</button>'),
 ("<figcaption>Today</figcaption>", "<figcaption>Hari ini</figcaption>"), ('<figcaption class="g">Makeover</figcaption>', '<figcaption class="g">Sesudah dirapikan</figcaption>'),
 ("<small>posts</small>", "<small>postingan</small>"), ("<small>followers</small>", "<small>pengikut</small>"), ("<small>following</small>", "<small>mengikuti</small>"),
 ('<span class="ig-b ig-pr">Follow</span>', '<span class="ig-b ig-pr">Ikuti</span>'), ('<span class="ig-b">Message</span>', '<span class="ig-b">Kirim pesan</span>'),
 ("<span>... more</span>", "<span>... selengkapnya</span>"),
 ('aria-label="Instagram profile @', 'aria-label="Profil Instagram @'),
 ("<h2>Posts made with Yobo.</h2>", "<h2>Post yang dibuat bersama Yobo.</h2>"),
 ("Sample posts we made for brands across the US and beyond. Tap any post to see it full size.", "Contoh post yang kami buat untuk berbagai brand. Ketuk gambar untuk melihat ukuran penuh."),
 ('data-f="All">All</button>', 'data-f="All">Semua</button>'), (">Food &amp; drink</button>", ">Makanan &amp; minuman</button>"),
 ('wellness">Beauty &amp; wellness</button>', 'wellness">Kecantikan &amp; kesehatan</button>'), ('lifestyle">Retail &amp; lifestyle</button>', 'lifestyle">Retail &amp; gaya hidup</button>'),
 ('<h2>Reels and video ads <span class="g">made with Yobo.</span></h2>', '<h2>Reels dan iklan video <span class="g">yang dibuat bersama Yobo.</span></h2>'),
 ("Sample videos we made for brands across the US and beyond. Tap to play.", "Contoh video yang kami buat untuk berbagai brand. Ketuk untuk memutar."),
 ("<b class=ad>Ad</b>", "<b class=ad>Iklan</b>"),
 ('title="Meet Yobo"', 'title="Kenalan dengan Yobo"'),
 ('aria-label="Close"', 'aria-label="Tutup"'), ('title="Like"', 'title="Suka"'),
 ("<span>Would you post this?</span>", "<span>Mau posting yang ini?</span>"),
 ('<i class="ph-bold ph-thumbs-up"></i>Like</button>', '<i class="ph-bold ph-thumbs-up"></i>Suka</button>'),
 ('<i class="ph-bold ph-thumbs-down"></i>Dislike</button>', '<i class="ph-bold ph-thumbs-down"></i>Kurang suka</button>'),
 ('aria-label="Previous image"', 'aria-label="Gambar sebelumnya"'), ('aria-label="Next image"', 'aria-label="Gambar berikutnya"'),
 ('aria-label="Previous"', 'aria-label="Sebelumnya"'), ('aria-label="Next"', 'aria-label="Berikutnya"'),
 ("&#x26F6; Full screen", "&#x26F6; Layar penuh"),
 ("('You liked '+u+', disliked '+d)", "('Kamu suka '+u+', kurang suka '+d)"),
 ("(c[0]||'Ready to post')", "(c[0]||'Siap diposting')"), ("'Reference reel'", "'Reel referensi'"), ("'<b>Reel style</b>'", "'<b>Gaya Reel</b>'"),
]

# English strings that live in a section the deck builds only when its data exists: checked only when that
# section is in the page (deck.py builds diagnostic only when audit.json has one).
SECTION_OF = {'<p class="kick">Diagnostic</p>': 'data-id="diagnostic"'}

TABLES = {"id": {"months": BULAN, "days": HARI, "pairs": ID_PAIRS, "of": "dari", "to": "sampai", "example_week": "Contoh minggu"}}


def install(deck):
    """Wrap deck.Deck.html and deck.Deck.captions so a run with brand.json "lang" builds in that language."""
    if getattr(deck.Deck, "_i18n", False):
        return
    _html, _caps, _en = deck.Deck.html, deck.Deck.captions, deck.MONTHS

    def table(self):
        lang = (self.B.get("lang") or "en").lower()
        if lang in ("en", ""):
            return None
        if lang not in TABLES:
            sys.exit(f'brand.json lang "{lang}" is not supported yet (have: en, {", ".join(TABLES)}). Add a table in i18n.py.')
        return TABLES[lang]

    def captions(self):
        T = table(self)
        if not T:
            return _caps(self)
        deck.MONTHS = T["months"]
        try:
            cap = _caps(self)
        finally:
            deck.MONTHS = _en
        for v in cap.values():                      # "22 Desember", not "Desember 22"
            m = re.fullmatch(r"(\w+) (\d{1,2})", v[0] or "")
            if m and m.group(1) in T["months"]:
                v[0] = f"{m.group(2)} {m.group(1)}"
        return cap

    def html(self):
        T = table(self)
        if not T:
            return _html(self)
        deck.MONTHS = T["months"]
        try:
            h, n = _html(self)
        finally:
            deck.MONTHS = _en
        miss = [a for a, _ in T["pairs"] if a not in h and SECTION_OF.get(a, "") in h]
        for a, b in T["pairs"]:
            h = h.replace(a, b)
        for en, loc in T["days"].items():
            h = h.replace(f'<span class="dh">{en}</span>', f'<span class="dh">{loc}</span>').replace(f'<span class="w-dn">{en} <b>', f'<span class="w-dn">{loc} <b>')
        mon = "|".join(m[:3] for m in T["months"])
        h = re.sub(rf'<span class="dn">({mon}) (\d{{1,2}})</span>', r'<span class="dn">\2 \1</span>', h)
        h = re.sub(r'alt="([^"]+?) (?:page )?of ([^"]+)"', r'alt="\1 \2"', h)
        h = re.sub(r"<b>(\d+) of (\d+)</b>", rf"<b>\1 {T['of']} \2</b>", h)
        h = re.sub(rf"Example week: ({mon}) (\d{{1,2}}) to (?:({mon}) )?(\d{{1,2}})",
                   lambda m: f"{T['example_week']}: {m.group(2)} {m.group(1)} {T['to']} {m.group(4)}" + (f" {m.group(3)}" if m.group(3) else ""), h)
        if miss:
            sys.exit("language patch: these English strings were not found in the page (design changed?):\n  " + "\n  ".join(miss))
        return h, n

    deck.Deck.captions, deck.Deck.html, deck.Deck._i18n = captions, html, True
