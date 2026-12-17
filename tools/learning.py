"""Build the student site from a fresh staged copy. Run before hashing shared assets."""
from pathlib import Path
from html import escape, unescape
import sys, re, json, hashlib
root=Path(sys.argv[1])
pages={p.stem:p.read_text() for p in root.glob('*.html') if '<main id="main">' in p.read_text()}
def clean(s): return ' '.join(unescape(re.sub('<[^>]+>','',s)).split())
def title(s): return clean(re.search(r'<h1\b[^>]*>(.*?)</h1>',s,re.S)[1])
def replace(s,a,b):
    if a not in s: raise ValueError('Missing source marker '+a[:60])
    return s.replace(a,b,1)
def link(k,label):
    key,_,anchor=k.partition('#')
    assert key in pages,key
    return f'<a href="{key}.html'+('#'+anchor if anchor else '')+'">'+escape(label)+'</a>'
def row(items):
    return '<div class="lp-links">'+''.join(link(*i) for i in items)+'</div>'
def cards(items):
    return '<div class="fp-paths">'+''.join(f'<a href="{dest}.html"><strong>{heading}</strong><span>{desc}</span><small>{cta} →</small></a>' for dest,heading,desc,cta in items)+'</div>'
course='prerequisites'
bank='cfa-level-1-practice-questions'
calc='blog-ba-ii-plus-calculator-guide'
levels=['I','II','III']
nav=[('cfa-program','CFA Program'),(course,'Courses'),(bank,'Practice'),('blog','Resources'),('cfa-tutor','Tutoring')]
search_icon='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6"/></svg>'
header='<nav aria-label="Main" id="mainnav">'+''.join(link(*i) for i in nav)+'<a class="lp-mobile" href="prerequisites.html#dashboard">My learning</a></nav><a class="lp-search" aria-label="Search resources" href="blog.html#search">'+search_icon+'</a><a class="lp-start" href="prerequisites.html#dashboard">My learning</a>'
access='The first three lessons in each course are open. Sign in with Google for the rest, free of charge. Scores and progress stay in this browser, even when signed in.'
lessons={}
for name,subject in [('financial-statement-analysis','Financial statement analysis'),('economics','Economics')]:
    key='course-'+name
    s=pages[key]
    items=re.findall(r'<li data-s="(prereq-[^"]+)"[^>]*><span class="cn">(\d+)</span>',s)
    for i,(slug,num) in enumerate(items,1):
        lessons[slug]=(subject,i,len(items))
        s=s.replace(f'<span class="cn">{num}</span>',f'<span class="cn">{i}</span>')
        p=pages[slug]
        label=f'{subject} · Lesson {i} of {len(items)}'
        p=p.replace('<div class="ameta">',f'<p class="lp-eyebrow">{label}</p><div class="ameta">',1)
        p=p.replace(f'Lesson {num} of 50:',f'{label} · Overall {num} of 50 ·')
        pages[slug]=p
    pages[key]=s.replace('<div class="cprog"',f'<p class="lp-note">{access} Full CFA video courses are planned for 2027.</p><div class="cprog"',1)
assert len(lessons)>=50
s=pages[course].replace('Prerequisites courses</h1>','Free foundation courses</h1>')
pages[course]=replace(s,'<div class="ccards">',f'''<section id="dashboard" class="lp-panel" aria-labelledby="lp-dash-h"><h2 id="lp-dash-h">My learning</h2>
<p class="lp-note">{access}</p><div id="lp-history"></div>
{row([('course-financial-statement-analysis','Accounting syllabus'),('course-economics','Economics syllabus'),(bank,'Level I practice'),('cfa-course','2027 video course plans')])}</section>
<div class="ccards">''')
pages['privacy']=pages['privacy'].replace('Quiz scores and course progress are stored only in your own browser (local storage). They are never sent to us, and you can erase them from the course page.', 'Your scores, recent lessons and course progress are stored locally in this browser. Reset progress on the courses page to clear your course history. Each practice set and formula sheet has its own reset control. Signing in does not sync scores across devices.')
for n in range(1,4):
    k=f'cfa-level-{n}-course'
    pages[k]=pages[k].replace('<div class="aby">','<p class="lp-note">Video lessons are planned for 2027. '+link(f'cfa-level-{n}-all','Explore the free material available now')+'.</p><div class="aby">',1)
def check(question,answers,right,reason):
    buttons=''.join(f'<button type="button" aria-pressed="false" data-answer="{i}">{escape(a)}</button>' for i,a in enumerate(answers))
    return f'<fieldset class="lp-check" data-right="{right}"><legend>{question}</legend><div>{buttons}</div><p role="status"></p><noscript>{escape(answers[right])}. {reason}</noscript><template>{reason}</template></fieldset>'
s=pages['index']
s=s.replace('Learn the CFA Program by understanding the ideas behind every formula.','Explore CFA concepts with visual explanations, worked examples and practice questions.')
s=s.replace('>See the courses</a>', '>Start learning for free</a>').replace('href="#method">How the method works ↓','href="#levels">Explore CFA levels')
path=re.search('<section class="ap-path">.*?</section>',s,re.S)[0]
s=s.replace(path,'')
s=s.replace('Higher coupons, reinvested','The same coupons earn more').replace('at 6%, claw the loss back.','when reinvested at 6%.')
s=s.replace('The two cancel after 4.55 years.','Near year 4.55, they nearly offset.').replace('That is the duration.','This horizon is the duration.')
s=s.replace('the higher coupon income reinvested at 6% wins the loss back; the two effects cancel after 4.55 years, which is the duration.', 'the same coupons earn more when reinvested at 6%. For a small parallel yield change the effects approximately offset near the Macaulay duration of 4.55 years.')
s=s.replace('Every level: price change ≈ −duration × Δy.','ΔP/P ≈ −modified duration × Δy.').replace('Level III: hold for the duration to immunise.','Level III: match duration to the horizon.')
s=s.replace('Instead of memorising the formula, understand these three building blocks and reconstruct it yourself.','For a small parallel shift in yields, the price and reinvestment effects approximately offset at this horizon.')
demo=check('If market yields rise, what happens to the price of an existing fixed-rate bond, all else equal?', ['It rises','It falls','It stays the same'],1,'The payments stay fixed. Discounting them at a higher yield lowers their value today. Reinvesting the coupons at that higher rate earns more over time.')
s=replace(s,'</div></div></div></section>\n\n\n<section class="lib"', '''</div></div><div class="lp-demo"><p class="lp-eyebrow">Check your intuition</p>'''+demo+'''</div></div></section>'''+path.replace('class="ap-path"','class="ap-path" id="levels"')+'''
<section class="lp-band"><div class="ap-inner"><p class="lp-eyebrow">Free courses</p><h2>Start with the foundations.</h2>'''+cards([
('course-financial-statement-analysis','Financial statement analysis','26 lessons · 7 hours','Start learning'),
('course-economics','Economics','24 lessons · 6 hours','Start learning')])+'''
<p class="lp-note">Start with three free lessons per course. Sign in for free access to the rest.</p></div></section><section class="lib"''')
s=re.sub(r'<section class="lib".*?</section>', '', s, count=1, flags=re.S)
method=re.search(r'<section class="ap-philosophy".*?</section>',s,re.S)[0]
pages['about']=replace(pages['about'],'</main>',method.replace('class="ap-inner"','class="wrap"')+'</main>')
s=s.replace(method,'')
s=replace(s,'<div class="fps-explain"><h3>From a formula to an idea.</h3>',
          '<div class="fps-explain"><details><summary>How to calculate Macaulay duration</summary>')
s=replace(s,'<div class="lp-demo">','</details><div class="lp-demo">')
s=replace(s,'</main>','''<section class="lp-band home-bio"><div class="ap-inner"><p class="lp-eyebrow">Your instructor</p><h2>Gowtham Kumar</h2>
<p class="lp-intro">I work in fixed income indexing in Frankfurt. I previously worked at Deutsche Börse and hold a master’s in quantitative finance from Frankfurt School of Finance &amp; Management.</p>'''+link('about','More about me →')+'</div></section></main>')
before,footer=s.split('<footer class="foot">',1)
for dest in ('course-financial-statement-analysis','course-economics','cfa-dates-fees','cfa-pass-rates','cfa-by-country','blog-study-plan','free-resources','continued-learning','privacy'):
    footer=re.sub(r'<a href="'+dest+r'\.html(?:#[^"]*)?">[^<]*</a>', '',footer,count=1)
s=before+'<footer class="foot">'+footer
s=replace(s,'</head>','''<style>
#method.auto .fps-in{max-width:62rem}
@media(max-width:600px){.ap-preview footer.foot .fcols{grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}}
#method.auto .fps-pin{padding-block:2rem}
#method .fps-explain{padding-bottom:2rem}
#method summary{cursor:pointer;color:var(--lp-deep);font-weight:600;padding-block:.75rem}
#method .lp-demo{margin-top:.75rem;padding-top:1rem}
.ap-preview .lp-band{padding-block:clamp(2rem,4vw,3.5rem)}
.ap-preview .lp-band .fp-paths{grid-template-columns:repeat(2,minmax(0,1fr))}
.ap-preview .lp-band .fp-paths a{min-height:0}
.ap-preview .home-bio{background:#f5f5f7}
.ap-preview .home-bio .lp-intro{margin:0 0 1rem}
.ap-preview footer.foot .flogo{padding-top:1.75rem}
.ap-preview footer.foot .fcols{padding-block:1.35rem}
.ap-preview footer.foot .fbar{padding-block:1rem}
@media(max-width:700px){.ap-preview .lp-band .fp-paths{grid-template-columns:1fr}}
</style></head>''')
pages['index']=s

topics = re.findall('<td><a href="([^"]+)">([^<]+)</a></td><td>([^<]+)',pages[bank])
assert len(topics)==10
practice='<div class="lp-topics">'+''.join(f'<a href="{url}"><strong>{t}</strong><span>{weight} →</span></a>' for url,t,weight in topics)+'</div>'
case2='''<details class="lp-case" id="worked"><summary>Try a valuation item set</summary>
<p>A company just paid a dividend of $2.00 per share. Dividends are expected to grow by 4% a year indefinitely. The required equity return is 9% and the share trades at $40.</p>'''
for q,options,correct,why in [
    ('What is the next annual dividend?',['$1.92','$2.00','$2.08'],2,'Grow the dividend just paid by one year. $2.00 × 1.04 = $2.08.'),
    ('What is the model value per share?',['$40.00','$41.60','$52.00'],1,'Divide the next dividend by the return less growth. $2.08 ÷ (0.09 − 0.04) = $41.60.'),
    ('How far is model value above the market price, relative to price?',['4%','5%','9%'],0,'The difference is $1.60. Divide by $40 to obtain 4%.'),
    ('If the required return rises to 10% and growth is unchanged, what is the new model value?',['$34.67','$40.00','$41.60'],0,'The denominator rises to 6%. $2.08 ÷ 0.06 ≈ $34.67. The dividend forecast is unchanged.')]:
    case2+=check(q,options,correct,why)
case2+='</details>'
case3='''<details class="lp-case" id="worked"><summary>Write a portfolio recommendation</summary>
<p>A foundation must pay a €2 million grant in six months. It holds €500,000 in cash and €4 million in listed shares. No other cash flows are expected. Ignore taxes, interest and trading costs.</p>
<label for="lp-response">Recommend a way to fund the grant and justify your decision. Give the amount and one risk you would reduce.</label>
<textarea id="lp-response" rows="4" placeholder="Write your recommendation here"></textarea>
<p class="lp-note">Your draft stays on this page. It is not saved or sent.</p>
<details><summary>Compare with a model response</summary>
<p>Sell €1.5 million of shares now and hold the proceeds with the existing cash for the grant. This covers the full €2 million without relying on equity prices at the payment date.</p>
<p>Self-mark one point for each element. This is a practice rubric, not official CFA grading.</p>
<label><input type="checkbox"> Calculated the €1.5 million shortfall</label>
<label><input type="checkbox"> Specified a transaction and timing</label>
<label><input type="checkbox"> Linked the action to the risk of a market decline</label>
<output aria-live="polite">0 of 3 points</output></details></details>'''
intros=['Build a foundation across ten subjects. Start with the exam format, then practise one topic at a time.',
        'Learn to turn case information into a valuation. Work through a four-question item set and review the reasoning.',
        'Connect a client’s goals to a portfolio decision. Practise writing a concise recommendation and mark your response.']
plan=['Learn the core concepts, then alternate topic sets with formula recall. Reserve the final weeks for timed mocks and error review.',
      'Read a case, identify the inputs and solve each part before checking the solution. Revisit the weakest model in your next session.',
      'Choose a pathway, practise command words and write short answers under time pressure. Compare each response with a marking rubric.']
for n,roman in enumerate(levels,1):
    slug=f'cfa-level-{n}'
    p=slug+'-all'
    s=pages[p]
    s=re.sub('<p class="lead">.*?</p>',f'<p class="lead">{intros[n-1]}</p>',s,count=1)
    s=re.sub('<h2>Practice and tools</h2>.*?</ul>','',s,flags=re.S)
    section='<h2>Choose your next step</h2>'+row([('cfa-dates-fees','Exam dates and fees'),(slug+'#curriculum','Curriculum and weights'),('cfa-pass-rates','Pass rates'),(slug+'-course','2027 course plans')])
    section+='<h2>Plan your study</h2><p>'+plan[n-1]+'</p>'+row([('blog-study-plan','Build a weekly plan'),('blog-mock-exams','Use mock exams'),('cfa-result-analyser','Review an exam result')])
    if n==1:
        section+='<h2>Practice by topic</h2><p>2027 exam weights · 10 questions per topic, with worked answers</p>'+practice+row([(bank,'All 100 questions'),(course,'Review the foundations'),(calc,'Calculator guide')])
    else:
        section+='<h2>Practice</h2>'+(case2 if n==2 else case3)
    section+='<h2>Revision</h2>'+row([('blog-'+slug+'-formula-sheet','Formula quiz'),('blog-ethics','Ethics review'),('blog-level-3-pathways','Compare pathways') if n==3 else ('blog-hardest-cfa-topics','Difficult topics')])
    pages[p]=replace(s,'<h2>Browse by topic</h2>',section+'<h2>Further reading</h2>')
    count=[0]
    def heading(m):
        count[0]+=1
        return '<h2 id="curriculum">' if count[0]==2 else m[0]
    pages[slug]=re.sub('<h2>',heading,pages[slug])
pages['cfa-program']=pages['cfa-program'].replace('<div class="aby">',row([(f'cfa-level-{n}-all','Level '+r) for n,r in enumerate(levels,1)])+'<div class="aby">',1)
p='cfa-tutor'
s=pages[p].replace('1-to-1 retake session: a CFA Level I and II tutor after a failed exam','CFA Level I and II retake tutoring')
s=replace(s,'<div class="aby">','''<div class="lp-book"><strong>€25 · 30 minutes · Video call</strong><p>Weekend appointments in your local time. No payment now. Expect an email within 48 hours to confirm your time and arrange payment.</p><a href="#book">Request a session →</a></div><div class="aby">''')
s=s.replace('>Send my request<','>Request a session<')
a,b=s.split('<h2>Questions people ask</h2>',1)
def faqs(m):
    return ''.join(f'<details class="lp-case"><summary>{q}</summary>{a}</details>' for q,a in re.findall(r'<h3>(.*?)</h3>(.*?)(?=<h3>|$)',m[1],re.S))
b=re.sub(r'<div class="jc jc3">(<h3>.*?)</div>',faqs,b,count=1,flags=re.S)
pages[p]=a+'<h2>Questions people ask</h2>'+b
# Preserve the existing single-page quiz state and calculator when jumping between topics.
def jumps(s,k):
    targets=[]
    def label(m):
        name=clean(m[2])
        idmatch=re.search(r'id="([^"]+)"',m[1])
        anchor=idmatch[1] if idmatch else 'topic-'+str(len(targets)+1)
        targets.append((anchor,name))
        return m[0] if idmatch else f'<h2 id="{anchor}"{m[1]}>{m[2]}</h2>'
    before,body=s.split('<div class="body">',1)
    body=re.sub(r'<h2([^>]*)>(.*?)</h2>',label,body,flags=re.S)
    choices=''.join(f'<option value="{x}">{escape(t)}</option>' for x,t in targets)
    jump='<div class="lp-jump"><label for="lp-select">Jump to</label><select id="lp-select"><option value="">Choose a section</option>'+choices+'</select></div>'
    return before+'<div class="body">'+jump+body
for k in list(pages):
    if k==calc or k.endswith('-formula-sheet') or k in ['cfa-level-1','cfa-level-2','cfa-level-3','cfa-dates-fees','cfa-pass-rates']:
        pages[k]=jumps(pages[k],k)
# Classify short flat tables. Complex comparison tables remain semantic, locally scrollable tables.
def table(m):
    s=m[0]
    headings=re.findall(r'<th\b[^>]*>(.*?)</th>',s,re.S)
    if not 2<=len(headings)<=5 or re.search('colspan|rowspan|<input|<button',s): return s
    labels=[clean(h) for h in headings]
    formula=labels[0].lower().startswith('formula')
    if not formula and len(labels)>2 and len(re.findall('<tr',s))>25: return s
    def mark(tr):
        pos=iter(labels)
        def attr(td):
            label=escape(next(pos,''),quote=True)
            return f'<td data-field="{label}"'+td[1]+'>'
        return re.sub(r'<td\b([^>]*)>',attr,tr[0])
    s=re.sub(r'<tr\b.*?</tr>',mark,s,flags=re.S)
    s=s.replace('<tr><th','<tr class="lp-colheads"><th')
    return s.replace('<table','<table data-layout="'+('formula' if formula else 'records')+'"',1)
for k,s in pages.items():
    pages[k]=re.sub(r'<table\b[^>]*>.*?</table>',table,s,flags=re.S)


pages['blog']=pages['blog'].replace('CFA guide library','CFA resource library').replace('› Blog','› Resources')
pages['blog']=re.sub('<title>.*?</title>','<title>CFA resource library | Guides, practice and tools | First Principles</title>',pages['blog'])
pages['blog']=pages['blog'].replace('Find answers about the CFA Program, from registration to exam day and beyond.','Search lessons, guides, practice questions and tools for all three levels.')

# Search metadata comes from the staged HTML, excluding navigation, related articles and personal data.
subjects=[clean(t).capitalize() for _,t,_ in topics]
practice_keys={url[:-5]:clean(t).capitalize() for url,t,_ in topics}
def classify(k,s):
    t=title(s)
    types='Study guide'
    sub=[]
    key=''
    level=re.search(r'level-([123])(?:-|$)',k)
    tags=[int(level[1])] if level else [1,2,3]
    if k in lessons or k in (course,'course-economics','course-financial-statement-analysis','course-test'):
        tags=[0]
        types='Lesson' if k in lessons else 'Course'
        sub=[lessons[k][0]] if k in lessons else [subjects[2]] if k=='course-economics' else [subjects[3]] if k.startswith('course-financial') else [subjects[2],subjects[3]]
        key='foundation accounting' if subjects[3] in sub else 'foundation'
    elif k in practice_keys or k==bank:
        types='Practice'
        sub=[practice_keys[k]] if k in practice_keys else subjects
        key='practice questions question bank exercises quiz mock'
    elif k.endswith('-formula-sheet'):
        types='Formula sheet'
        sub=subjects[1:] if level[1]!="3" else [subjects[i] for i in [5,6,7,9]]
        key='formula sheet revision quiz fixed income duration bonds'
    elif k in [calc,'cfa-result-analyser','free-resources','blog-cfa-calculator-settings']:
        types='Tool'
        key='calculator BA II Plus' if 'calculator' in k else 'study planner excel' if k=='free-resources' else 'results analyzer retake'
    elif k.endswith('-course'):
        types='Course'
        key='2027 video course plans'
    elif k.startswith('learning-') or k=='continued-learning':
        types='Research'
    elif k in ['about','privacy','index','cfa-tutor','blog','most-searched']:
        types='Site information'
    elif k.startswith('cfa-in-') or re.search('job|salary|roi|worth|prestigious|vs-|engineers|country',k):
        types='Careers and costs'
    if k=='cfa-tutor': tags=[1,2]
    if k=='blog-level-3-pathways': sub=['Portfolio management']
    if k=='blog-cfa-study-order':tags=[1]
    if k in ['blog-study-plan','blog-mock-exams','blog-ethics','blog-cfa-self-study','blog-hardest-cfa-topics',calc,'cfa-dates-fees','cfa-pass-rates','cfa-result-analyser']:
        key+=' shared'

    if k=='blog-ethics':sub=[subjects[0]]
    if k=='index':
        t='Macaulay duration · Interactive bond example'
        sub=['Fixed income']
        key='duration bond reinvestment interest rates shared'
    if 'bond' in k or k.endswith('-fixed-income'):
        sub=list(dict.fromkeys(sub+['Fixed income']))
        key+=' bonds'
    if k in ['blog-level-2-item-sets','blog-level-3-constructed-response'] or k.endswith('-all'):
        key+=' practice questions'
    if k in ['cfa-level-1','cfa-level-2']: sub=subjects
    headings=' '.join(clean(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>',s.split('<main id="main">')[1].split('</main>')[0],re.S))
    return dict(name=t,level=tags,subject=sub,kind=types,keywords=key+' '+headings[:450],url=k+'.html'+('#method' if k=='index' else ''))
catalog={k:classify(k,pages[k]) for k in sorted(pages)}
catalog[bank]['name']='Level I practice questions · All 100 questions'
for n,name in [(2,'Level II practice questions · Valuation item set'),(3,'Level III practice · Written response and self-marking rubric')]:
    catalog[f'worked-{n}']=dict(name=name,level=[n],subject=['Equity investments' if n==2 else 'Portfolio management'],kind='Practice',keywords='practice questions case study',url=f'cfa-level-{n}-all.html#worked')
def data(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def select(key,label,values):
    return f'<label>{label}<select name="{key}"><option value="">All {label.lower().split()[-1]}s</option>'+''.join(f'<option value="{escape(str(v))}">{escape(t)}</option>' for v,t in values)+'</select></label>'
controls='''<div class="lp-explorer" id="search" hidden><label class="lp-query">Search the library<input type="search" name="q" placeholder="Try fixed income, duration or Level 1" autocomplete="off"></label>
<div class="lp-filters">'''+select('level','Level',enumerate(['Foundations','Level I','Level II','Level III']))+select('subject','Subject',[(s,s) for s in subjects])+select('kind','Resource type',[(s,s) for s in sorted({v['kind'] for v in catalog.values()})])+'''<button type="button" class="lp-clear">Clear</button></div><p role="status"></p><div class="fp-list"></div><button class="lp-more" type="button" hidden>Show more</button></div>'''
s=pages['blog']
s=re.sub('<div class="fp-find".*?</div><p role="status"></p>','',s,flags=re.S)
s=replace(s,'<div class="fp-directory">','<div class="fp-directory">'+controls+'<div id="lp-default">')
s=replace(s,'</main>','</div></main>')
s=replace(s,'<h2>Browse by topic</h2>','<h2>Study by level</h2>'+row([(f'cfa-level-{n}-all','Level '+r) for n,r in enumerate(levels,1)])+row([(course,'Foundation courses'),(bank,'Practice questions'),('cfa-by-country','Country guides'),('continued-learning','Research briefs'),('free-resources','Free tools')])+'<h2>Guides by topic</h2>')
pages['blog']=s.replace('</main>','</main><script type="application/json" id="lp-data">'+data(list(catalog.values()))+'</script>')
modules = {}
for k in ('course-economics','course-financial-statement-analysis'):
    for mod in re.findall(r'<details class="cmod".*?</details>',pages[k],re.S):
        name=clean(re.search('<h3>(.*?)</h3>',mod,re.S)[1])
        modules[('Economics · ' if k=='course-economics' else 'Accounting · ')+name]=re.findall(r'data-s="([^"]+)"',mod)
assert sum(map(len,modules.values()))==len(lessons)
info={slug:[title(pages[slug]),*meta] for slug,meta in lessons.items()}
practice_info={p[len(bank)+1:]:[sub,[int(c) for c in re.findall(r'<li[^>]* data-c="(\d)"',pages[p])]] for p,sub in practice_keys.items()}
assert all(len(a)==10 for _,a in practice_info.values()),practice_info
pages[course]=pages[course].replace('</main>','</main><script type="application/json" id="lp-course">'+data([info,practice_info,modules])+'</script>')
# Keep the original URL, add a breadcrumb where the source has none, hash new assets.
# Store recent lesson identifiers with the existing local progress so reset clears both.
js=root/'course.js'
js.write_text(replace(js.read_text(),'d0.last = slug; save(d0);',"""d0.last = slug;
    d0.recent = [slug].concat((d0.recent || []).filter(function (id) {return id !== slug;})).slice(0,3);
    save(d0);"""))
def asset(p): return p+'?v='+hashlib.sha256((root/p).read_bytes()).hexdigest()[:12]
for k,s in pages.items():
    if '<header class="top">' not in s: continue
    s=re.sub('<nav aria-label="Main" id="mainnav">.*?</nav>',header,s,count=1,flags=re.S)
    s=s.replace('>All blog posts<','>Resource library<').replace('>All courses<','>Foundation courses<').replace('<p class="fh">Blog</p>','<p class="fh">Resources</p>')
    s=s.replace('href="blog.html">Blog</a>','href="blog.html">Resources</a>')
    s=re.sub(r'<script defer src="guide-directory.js[^"]*"></script>','',s)
    s=re.sub(r'<link rel="stylesheet" href="guide-directory.css[^"]*">','',s)
    css=[asset('learning.css')]
    if 'fp-directory' in s or k=='index':css.insert(0,asset('guide-directory.css'))
    s=replace(s,'</head>',''.join(f'<link rel="stylesheet" href="{url}">' for url in css)+'</head>')
    s=replace(s,'</body>',f'<script defer src="{asset("learning.js")}"></script></body>')
    if 'application/ld+json' not in s:
        schema={'@context':'https://schema.org','@type':'CollectionPage' if 'fp-directory' in s else 'WebPage','name':title(s),'url':'https://firstprinciples.courses/'+k+'.html'}
        s=s.replace('</head>','<script type="application/ld+json">'+data(schema)+'</script></head>')
    if 'fp-find' in s:
        s=s.replace('<h2>Further reading</h2>','<h2>Further reading</h2><p class="lp-note">Filter this collection or <a href="blog.html#search">search all resources</a>.</p>')
    s=s.replace('course.js?v=20',asset('course.js'))
    assert 'id="mainnav"' in s and len(re.findall(r'<h1\b',s))==1,k
    assert s.count('id="mainnav"')==1 and s.count('src="learning.js?')==1,k
    (root/(k+'.html')).write_text(s)
print('Learning pages:',len(pages),'Resources:',len(catalog))

