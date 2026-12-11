#!/usr/bin/env python3
"""سازنده‌ی نسخه‌ی HTML کتاب «آموزش؛ حق یا امتیاز؟» از فایل‌های فصل در مخزن."""
import re, json, html, sys, markdown

BOOK = '/home/claude/china-edu-justice-revision/book/'
GR = '/tmp/fan/graphs/'
OUT = '/home/claude/china-edu-justice-revision/html/index.html'

CHAPS = [  # کلید، فایل، برچسب، گروه رنگ
    ('intro', 'china-edu-intro-draft-v01.md', 'مقدمه', 'f'),
    ('ch01', 'china-edu-ch01-draft-v01.md', 'فصل ۱', 'f'),
    ('ch02', 'china-edu-ch02-draft-v01.md', 'فصل ۲', 'i'),
    ('ch03', 'china-edu-ch03-draft-v01.md', 'فصل ۳', 'i'),
    ('ch04', 'china-edu-ch04-draft-v01.md', 'فصل ۴', 'c'),
    ('ch05', 'china-edu-ch05-draft-v01.md', 'فصل ۵', 'c'),
    ('ch06', 'china-edu-ch06-draft-v01.md', 'فصل ۶', 'p'),
    ('ch07', 'china-edu-ch07-draft-v01.md', 'فصل ۷', 'p'),
    ('conc', 'china-edu-conclusion-draft-v01.md', 'نتیجه‌گیری', 'p'),
]
GROUPS = {'f': 'چارچوب', 'i': 'ایران', 'c': 'چین', 'p': 'انتقال و برنامه'}
WORK = ('یادداشت', 'ادعاهای نیازمند', 'گذر سریع', 'راستی‌آزمایی')
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
fa = lambda s: str(s).translate(FA)

md = markdown.Markdown(extensions=['tables', 'sane_lists'])
def mdh(s):
    md.reset(); return md.convert(s)

def autolink(s):
    return re.sub(r'(https?://[^\s<>()،؛]+[^\s<>()،؛.,])', r'<a href="\1" target="_blank" rel="noopener">\1</a>', s)

def clean(text):
    text = text.replace('🟡', '').replace('✅', '')
    text = re.sub(r'`Evidence Pending`\.?\s*', '', text)
    text = re.sub(r'^\*\*وضعیت:\*\*.*$', '', text, flags=re.M)
    text = re.sub(r'[ \t]+([،.؛])', r'\1', text)
    return text

pages, chapters = [], []
for key, fn, lab, grp in CHAPS:
    raw = open(BOOK + fn, encoding='utf-8').read()
    head, _, rest = raw.partition('\n## منابع و پانویس‌ها')
    notes = {}
    for m in re.finditer(r'^\[\^(\d+)\]:\s*(.*)$', rest, flags=re.M):
        notes[m.group(1)] = m.group(2)
    lines = head.split('\n')
    title = lines[0].lstrip('# ').strip()
    ctitle = title.split('—', 1)[-1].strip() if '—' in title else title
    body = '\n'.join(lines[1:])
    secs = re.split(r'^## ', body, flags=re.M)
    pre = secs[0].strip()
    sec_list = []
    for s in secs[1:]:
        h, _, b = s.partition('\n')
        h = h.strip()
        if any(w in h for w in WORK):
            continue
        b = re.sub(r'\n---\s*$', '', b.strip())
        sec_list.append((h, b))
    if pre:
        sec_list.insert(0, ('درآمد', pre))
    ci = len(chapters)
    chapters.append({'key': key, 'label': lab, 'title': ctitle, 'group': grp, 'first': len(pages), 'secs': []})
    for si, (h, b) in enumerate(sec_list):
        b = clean(b)
        refs = []
        def rep(m):
            n = m.group(1)
            if n not in refs: refs.append(n)
            return '<sup class="fr"><a href="#" data-n="%s" aria-label="پانویس %s">%s</a></sup>' % (n, fa(n), fa(n))
        b = re.sub(r'\[\^(\d+)\]', rep, b)
        bh = mdh(b)
        bh = re.sub(r'(<p>|<li>)\s*', r'\1', bh)
        bh = bh.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')
        fn_html = ''.join('<li id="fn-%s-%s" value="%s"><span class="fnn">%s</span> %s</li>' % (
            len(pages), n, n, fa(n), autolink(mdh(clean(notes.get(n, 'پانویس یافت نشد.')))[3:-4])) for n in refs)
        pid = '%s-%d' % (key, si + 1)
        pages.append({'id': pid, 'ch': ci, 'h': h, 'html': bh, 'fn': fn_html, 'nfn': len(refs)})
        chapters[-1]['secs'].append({'h': h, 'i': len(pages) - 1})
    chapters[-1]['nfn'] = len(notes)

print(len(pages), 'pages')

# ---------- نمودارها: هر کدام به صفحه‌ای که بحثش را دارد می‌چسبد ----------
GRAPHS = [
    ('g-dipl', 'ch03', '۲. پیش از کنکور', 'جوانان ۱۸ تا ۲۴ ساله‌ی بی‌دیپلم، ۱۴۰۲', 'نسبت بی‌دیپلم‌ها در کل کشور، در دو سر توزیع درآمد و در سیستان و بلوچستان.'),
    ('g-pirls', 'ch03', '۲. پیش از کنکور', 'پرلز ۲۰۲۱: نمره‌ی خواندن به تفکیک پایگاه خانه', 'هر حباب یک گروه پایگاه اقتصادی و اجتماعی خانه است؛ اندازه‌ی حباب سهم آن گروه از دانش‌آموزان است.'),
    ('g-gpa', 'ch03', '۳. مدرسه‌های برخوردار و عادی', 'معدل امتحان نهایی دوازدهم به تفکیک نوع مدرسه', 'هر خط یک نوع مدرسه است: نقطه‌ی کم‌رنگ خرداد ۱۴۰۳ و نقطه‌ی پررنگ خرداد ۱۴۰۵.'),
    ('g-score', 'ch06', '۳. جدول سنجش', 'نمره‌ی هر ابزار چینی برای انتقال به ایران', 'هر نوار جمع نمره‌ی چهار معیار ۲ تا ۵ است (هر معیار ۱، ۳ یا ۵). خط ۱۲ مرز «بومی‌سازی اساسی» است؛ گروه نهایی را قاعده‌های گام ۱ و ۲ هم تعیین می‌کنند.'),
    ('g-order', 'ch07', '۱. روش', 'ترتیب ابزارها: چه چیزی پیش‌نیاز چیست؟', 'هر پیکان یعنی ابزار مقصد پس از ابزار مبدأ، یا هم‌زمان با آن، می‌آید؛ رنگ هر جعبه افق آن را نشان می‌دهد.'),
    ('g-sarane', 'ch07', '۲. پایه', 'اعتبار سرانه‌ی آموزشی مدرسه‌های دولتی، ۱۴۰۲ تا ۱۴۰۵', 'ارقام اسمی، هزار میلیارد تومان، به گفته‌ی سخنگوی وزارت. رقم ۱۴۰۲ و ۱۴۰۵ در گزارش‌های دیگر کمی فرق دارد (پانویس ۲).'),
    ('g-cost', 'ch07', '۳. افق اول', 'سه ابزار، سه سناریو: هزینه‌ی سالانه به همت', 'برآورد سناریویی نویسنده با فرض‌های صریح، نه داده؛ ارقام اسمی ۱۴۰۵.'),
]
for g in GRAPHS:
    gid, ck, hpre, t, cap = g
    hit = [p for p in pages if chapters[p['ch']]['key'] == ck and p['h'].startswith(hpre)]
    assert hit, g
    p = hit[0]
    block = '<figure class="gf rv" id="%s"><figcaption><b>%s</b><span>%s</span></figcaption><div class="gbox" data-g="%s"></div></figure>' % (gid, t, cap, gid)
    i = p['html'].find('</p>')
    p['html'] = p['html'][:i + 4] + block + p['html'][i + 4:] if i >= 0 else block + p['html']
    g_page = pages.index(p)
    g += (g_page,)
GRAPHS = [g + (pages.index([p for p in pages if 'id="%s"' % g[0] in p['html']][0]),) for g in GRAPHS]

css = open(GR + 'azgraphs.css', encoding='utf-8').read()
js = open(GR + 'azgraphs.js', encoding='utf-8').read() + '\n' + open(GR + 'azhero.js', encoding='utf-8').read().replace('lb.textContent=n.label', 'lb.textContent=n.short||n.label').replace('R=24*Math.sqrt(n+.5)*1.1','R=46*Math.sqrt(n+.5)*1.1').replace('r=24*Math.sqrt(j+.5)*1.1','r=46*Math.sqrt(j+.5)*1.1')
data = {'pages': [{k: p[k] for k in ('id', 'ch', 'h', 'nfn')} for p in pages],
        'chapters': [{k: c[k] for k in ('key', 'label', 'title', 'group', 'first', 'nfn')} | {'secs': c['secs']} for c in chapters],
        'graphs': [{'id': g[0], 't': g[3], 'cap': g[4], 'p': g[5]} for g in GRAPHS],
        'groups': GROUPS}

page_html = []
for i, p in enumerate(pages):
    c = chapters[p['ch']]
    first = (i == c['first'])
    hero = ''
    if first:
        hero = ('<header class="chhero g-%s"><div class="bub" aria-hidden="true"><i></i><i></i><i></i><i></i></div>'
                '<span class="ghost" aria-hidden="true">%s</span><p class="eyebrow">%s · %s</p><h1>%s</h1>'
                '<ul class="stats"><li><b>%s</b>بخش</li><li><b>%s</b>پانویس</li></ul>'
                '<p class="scrollcue" aria-hidden="true">به پایین بلغزید</p></header>') % (
            c['group'], fa(c['label'].split()[-1]) if c['label'].startswith('فصل') else '✦', c['label'], GROUPS[c['group']],
            html.escape(c['title']), fa(len(c['secs'])), fa(c['nfn']))
    sect = '' if first and p['h'] == 'درآمد' else '<h2 class="sh rv">%s</h2>' % html.escape(p['h'])
    fnb = ('<details class="src"><summary><span>منابع و پانویس‌های این بخش</span><em>%s</em></summary><ol>%s</ol></details>' % (fa(p['nfn']), p['fn'])) if p['nfn'] else ''
    page_html.append('<section class="page g-%s" id="p%d" data-i="%d" aria-hidden="true" tabindex="-1"><div class="bgb" aria-hidden="true"><i></i><i></i><i></i></div>%s<article class="art">%s<div class="prose">%s</div>%s</article><nav class="pnav" aria-label="بخش قبلی و بعدی"></nav></section>' % (
        c['group'], i + 2, i + 2, hero, sect, p['html'], fnb))

tpl = open('/home/claude/china-edu-justice-revision/html/template.html', encoding='utf-8').read()
out = (tpl.replace('/*AZCSS*/', css).replace('/*AZJS*/', js)
       .replace('<!--PAGES-->', '\n'.join(page_html))
       .replace('/*DATA*/', 'var BOOK=' + json.dumps(data, ensure_ascii=False) + ';'))
open(OUT, 'w', encoding='utf-8').write(out)
print('written', len(out))
