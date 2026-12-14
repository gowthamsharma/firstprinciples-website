/* Page-specific enhancements. All links and guides remain available without a search query. */
(() => {
  'use strict';
  const one = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const el = (tag, text) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    return node;
  };
  const read = key => {
    try { return JSON.parse(localStorage.getItem(key)) || {}; } catch (_) { return {}; }
  };
  const burger = one('.burger'), nav = one('#mainnav');
  if (burger && nav) {
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && nav.classList.contains('open')) {
        e.stopPropagation();
        burger.click();
        burger.focus();
      }
    }, true);
    nav.addEventListener('focusout', e => {
      if(e.relatedTarget && !nav.contains(e.relatedTarget) && e.relatedTarget!==burger && nav.classList.contains('open'))burger.click();
    });
    document.addEventListener('click', e => {
      if (nav.classList.contains('open') && !nav.contains(e.target) && !burger.contains(e.target)) burger.click();
    });
    const resume = one('.lp-start');
    if (resume && !read('fp-course-v1').last) resume.textContent='Start learning';
  }
  all('.lp-check').forEach(box => {
    const buttons = all('button',box);
    buttons.forEach(b => b.onclick = () => {
      const ok = b.dataset.answer === box.dataset.right;
      buttons.forEach(a => a.setAttribute('aria-pressed',String(a===b)));
      box.dataset.state = ok ? 'correct' : 'review';
      one('[role=status]',box).textContent = (ok ? 'Correct. ' : 'Try again. ') + one('template',box).content.textContent;
    });
  });
  const task = one('#worked');
  if (task) {
    if (location.hash === '#worked') {task.open = true; task.scrollIntoView();}
    const boxes = all('[type=checkbox]',task);
    boxes.forEach(b => b.onchange = () => {
      one('output',task).textContent = boxes.filter(a => a.checked).length+' of 3 points';
    });
  }
  const jump = one('#lp-select');
  if (jump) {
    const chapters=[];
    function openTarget(dest){
      const section=dest && dest.closest('.lp-chapter');
      if(section)section.open=true;
    }
    const controls=one('.fs-tools');
    if(controls){
      // Keep the quiz tools outside the chapters. Moving the original nodes retains listeners and scores.
      let section;
      for(const node of Array.from(controls.parentNode.children)){
        if(node.tagName==='H2' && (node.compareDocumentPosition(controls)&Node.DOCUMENT_POSITION_PRECEDING)){
          section=el('details');
          section.className='lp-chapter';
          section.open=false;
          chapters.push(section);
          node.before(section);
          const summary=el('summary');
          summary.appendChild(node);
          section.appendChild(summary);
        }else if(section)section.appendChild(node);
      }
      const showHash=()=>openTarget(document.getElementById(location.hash.slice(1)));
      const expand=el('button','Expand all topics');
      expand.type='button';
      expand.className='lp-expand';
      controls.after(expand);
      function syncExpand(){
        expand.textContent=chapters.every(c=>c.open)?'Collapse all topics':'Expand all topics';
      }
      chapters.forEach(c=>c.addEventListener('toggle',syncExpand));
      expand.onclick=()=>{
        const open=chapters.some(c=>!c.open);
        chapters.forEach(c=>c.open=open);
        syncExpand();
      };
      showHash();
      addEventListener('hashchange',showHash);
      let beforePrint=[];
      addEventListener('beforeprint',()=>{beforePrint=chapters.map(c=>c.open);chapters.forEach(c=>c.open=true);});
      addEventListener('afterprint',()=>chapters.forEach((c,i)=>c.open=beforePrint[i]));
    }
    jump.onchange=() => {
      const dest = document.getElementById(jump.value);
      if (!dest) return;
      openTarget(dest);
      dest.tabIndex=-1;
      location.hash=dest.id;
      dest.focus({preventScroll:true});
      jump.selectedIndex=0;
    };
    all('table[data-layout=formula] tbody td').forEach(cell => {
      const update = () => {
        if (cell.classList.contains('fs-hide')) {
          cell.tabIndex=0;
          cell.setAttribute('aria-label','Recall the answer, then press Enter to reveal');
        } else {
          cell.removeAttribute('tabindex');
          cell.removeAttribute('aria-label');
        }
      };
      new MutationObserver(update).observe(cell,{attributes:true,attributeFilter:['class']});
      update();
      cell.addEventListener('keydown',e => {
        if (e.target===cell && (e.key==='Enter'||e.key===' ')) { e.preventDefault(); cell.click(); }
      });
    });
  }
  // Display a cue only if there really is a horizontal scroll area.
  const regions=all('.tablewrap,.pq-t,.katex-display,.fm,table[data-layout=formula] td:first-child').filter(n=>!n.closest('.fs-hide'));
  const measure=node=>{
    const over=node.clientWidth>0 && node.scrollWidth>node.clientWidth+6 &&
      /auto|scroll/.test(getComputedStyle(node).overflowX);
    if (over && !node.classList.contains('lp-scroll')) {
      node.classList.add('lp-scroll');
      node.tabIndex=0;
      node.setAttribute('title','Scroll sideways to read all columns');
      const cue=el('span','Scroll sideways →');
      cue.className='lp-cue';
      if (node.tagName==='TD') node.insertBefore(cue,node.firstChild); else node.parentNode.insertBefore(cue,node);
    } else if (!over && node.classList.contains('lp-scroll')) {
      node.classList.remove('lp-scroll');
      node.removeAttribute('tabindex');
      node.removeAttribute('title');
      const prev=node.tagName==='TD'?node.firstElementChild:node.previousElementSibling;
      if (prev && prev.classList.contains('lp-cue')) prev.remove();
    }
  };
  if (regions.length) {
    const scan=()=>regions.forEach(measure);
    if (document.fonts) document.fonts.ready.then(scan); else scan();
    if (window.ResizeObserver) {
      const ro=new ResizeObserver(entries=>requestAnimationFrame(()=>entries.forEach(e=>measure(e.target))));
      regions.forEach(n=>ro.observe(n));
    } else addEventListener('resize',scan);
  }
  function dashboard() {
    const root=one('#lp-history');
    const [info,sets,modulesByName]=JSON.parse(one('#lp-course').textContent);
    const d=read('fp-course-v1'), lessons=d.lessons||{};
    const keys=Object.keys(info);
    const fraction=k=>lessons[k]?lessons[k].best/(lessons[k].of||3):0;
    const recent=(Array.isArray(d.recent)?d.recent:[d.last]).filter(k=>info[k]);
    const priority=keys.filter(k=>lessons[k] && fraction(k)<0.6).sort((a,b)=>fraction(a)-fraction(b));
    const completed=keys.filter(k=>fraction(k)>=0.6);
    const recentSubject=recent.length?info[recent[0]][1]:null;
    const next=priority[0] || (recent[0] && fraction(recent[0])<0.6 ? recent[0] :
      keys.find(k=>info[k][1]===recentSubject&&fraction(k)<0.6) || keys.find(k=>fraction(k)<0.6));
    const add=(parent,k,text)=>{const a=el('a',text);a.href=k+'.html';parent.appendChild(a);};
    root.textContent='';
    if(!recent.length && !completed.length && !Object.keys(lessons).length &&
      !Object.keys(sets).some(k=>Object.keys(read('fp-practice2-'+k)).length)) return;
    const progress=el('div');progress.className='lp-dash';
    const column=heading=>{const box=el('div');box.appendChild(el('h3',heading));progress.appendChild(box);return box;};
    const plan=column(completed.length+' of '+keys.length+' lessons complete');
    add(plan,next||'course-test',next?(priority.length?'Review · ':'Next · ')+info[next][0]:'Take the final test');
    const stats={};
    keys.forEach(k=>{
      const group=info[k][1];
      if (!stats[group]) stats[group]={total:0,done:0};
      stats[group].total++;
      if (fraction(k)>=0.6) stats[group].done++;
    });
    for (const [subject,v] of Object.entries(stats)) plan.appendChild(el('p',subject+' · '+v.done+'/'+v.total));
    const latest=column('Recently opened');
    if (!recent.length) latest.appendChild(el('p','Open a lesson to return to it here.'));
    recent.slice(0,3).forEach(k=>add(latest,k,info[k][0]));
    const work=column('Practice and revision');
    const scores=[];
    for (const [key,[subject,answers]] of Object.entries(sets)) {
      const saved=read('fp-practice2-'+key);
      let n=0,r=0;
      answers.forEach((v,i)=>{if (saved[i]!==undefined){n++;if (v===saved[i]) r++;}});
      if(n) scores.push({key,subject,n,r});
    }
    scores.sort((a,b)=>a.r/a.n-b.r/b.n);
    priority.slice(0,2).forEach(k=>add(work,k,info[k][0]+' · '+lessons[k].best+'/'+(lessons[k].of||3)));
    if (!scores.length) add(work,'cfa-level-1-practice-questions','Start a Level I question set');
    else {
      work.appendChild(el('p','Correct answers out of questions attempted, lowest accuracy first'));
      const extra=el('details');
      extra.appendChild(el('summary','View other topics'));
      scores.forEach((v,i)=>add(i<3?work:extra,'cfa-level-1-practice-questions-'+v.key,v.subject+' · '+v.r+'/'+v.n));
      if(scores.length>3)work.appendChild(extra);
    }
    const modules=Object.entries(modulesByName);
    if (modules.length) {
      const group=column('Completed modules');
      const done=modules.filter(m=>m.every(slug=>fraction(slug)>=.6));
      group.appendChild(el('p',done.length+' of '+modules.length+' modules complete'));
      if(done.length){
        const completedList=el('details');
        completedList.appendChild(el('summary','See completed modules'));
        done.forEach(([name,slugs])=>add(completedList,slugs[0],name));
        group.appendChild(completedList);
      }
    }
    root.appendChild(progress);
  }
  if (one('#lp-history')) {
    dashboard();
    addEventListener('pageshow',dashboard);
    addEventListener('storage',dashboard);
  }

  // Parse levels before token matching. A single Roman I must never match II or III.
  function query(text) {
    let level='';
    const raw=text.toLowerCase().replace(/\b(?:level\s*|l\s*)(iii|ii|i|1|2|3)\b/g,(_,n)=>{
      level=String(({i:1,ii:2,iii:3})[n]||n);
      return ' ';
    }).replace(/\bcfa\b/g,' ').replace(/\bfsa\b/g,'financial statement analysis')
      .replace(/\bquant\b/g,'quantitative').replace(/\bfi\b/g,'fixed income').replace(/\bet[h]ical\b/g,'ethics');
    return {level,words:raw.split(/[^a-z0-9]+/).filter(Boolean)};
  }
  function score(entry,q,level) {
    if (level && entry.level.indexOf(Number(level))<0) return 0;
    if (q.level && entry.level.indexOf(Number(q.level))<0) return 0;
    if (level && q.level && level!==q.level) return 0;
    if ((q.level||level) && entry.kind && entry.kind!=='guide' && entry.level.length===3 && !(q.words.length&&entry.keywords.includes('shared'))) return 0;
    const words=q.words, name=entry.name.toLowerCase();
    const text=[name,entry.subject.join(' '),entry.kind,entry.keywords,entry.url.replace(/-/g,' ')].join(' ').toLowerCase();
    if(!words.every(w=>text.includes(w))) return 0;
    return 1+(entry.level.length===1 ? 10 : 0)+(name.includes(words.join(' ')) ? 25 : 0)
      +(entry.url==='cfa-level-1-practice-questions.html' && words.includes('practice')?60:0)
      +(entry.url==='cfa-level-'+(level||q.level)+'-all.html'?40:0)
      +(entry.url==='index.html#method'&&words.includes('duration')?60:0);
  }
  // Small editorial illustrations. Keep the same artwork wherever a guide appears.
  const motifs=[
    [/calendar|study-plan|dates|deadline|window/, '<rect x="11" y="15" width="42" height="38" rx="6" fill="white"/><path d="M12 25H52M21 11V19M43 11V19M19 33H23M30 33H34M41 33H45M19 42H23"/><circle cx="40" cy="43" r="7" fill="currentColor"/>'],
    [/how-long|time|hours|length|month|history/, '<circle cx="32" cy="34" r="21" fill="white"/><path d="M27 8H37M32 13V8M32 20V34L42 40"/><circle cx="32" cy="34" r="3" fill="currentColor"/>'],
    [/cost|fee|salary|salaries|pay|worth|roi|money|scholar/, '<path fill="white" d="M10 24V46C10 55 38 55 38 46V24Z"/><ellipse cx="24" cy="24" rx="14" ry="6" fill="currentColor"/><path d="M10 31C10 40 38 40 38 31M10 39C10 48 38 48 38 39"/><circle cx="43" cy="36" r="13" fill="currentColor"/><circle cx="43" cy="36" r="8" stroke="white"/>'],
    [/calculator|formula|ba-ii|math/, '<rect x="15" y="8" width="34" height="48" rx="6" fill="white"/><path fill="currentColor" d="M21 15H43V25H21Z"/><path d="M22 33H24M31 33H33M40 33H42M22 40H24M31 40H33M41 40V47M22 47H24M31 47H33"/>'],
    [/job|career|work|charterholder/, '<rect x="10" y="20" width="44" height="32" rx="5" fill="white"/><path d="M24 20V13H40V20M10 29Q32 44 54 29"/><rect x="28" y="33" width="8" height="8" rx="2" fill="currentColor"/>'],
    [/ready|item-sets|errata|check|bring|exam-day|mock|practice|requirement|register/, '<rect x="14" y="12" width="36" height="44" rx="5" fill="white"/><rect x="24" y="8" width="16" height="9" rx="3" fill="currentColor"/><path d="M21 28L24 31L29 25M34 29H43M21 41L24 44L29 38M34 42H43"/>'],
    [/result|rates|invest|portfolio|performance|weight|analysis/, '<circle cx="31" cy="34" r="21" fill="white"/><path d="M31 13V34L48 46M36 8V29H57A21 21 0 0 0 36 8Z" fill="currentColor"/>'],
    [/fail|retake|difficult|hard|strategy|tackle|pass/, '<circle cx="46" cy="17" r="7" fill="currentColor"/><path d="M6 50L23 22L40 50Z" fill="white"/><path d="M22 50L39 26L57 50Z" fill="currentColor"/><path d="M33 35L39 26L45 35L39 33Z" fill="white"/>'],
    [/compare|differences|ethics|versus|-vs-|acca|frm|mba/, '<path d="M32 12V51M21 51H43M12 22L52 16M16 22L8 38H24ZM48 17L40 33H56Z"/><path d="M8 38A8 8 0 0 0 24 38ZM40 33A8 8 0 0 0 56 33Z" fill="currentColor"/>'],
    [/./, '<path d="M9 16Q21 12 32 19Q43 12 55 16V49Q43 45 32 52Q21 45 9 49Z" fill="white"/><path d="M32 19V52M16 25L25 27M16 32L25 34M16 39L25 41M40 16V33L44 29L48 32V15Z" fill="currentColor"/>']
  ];
  function illustrate(a){
    const slug=a.getAttribute('href');
    const index=motifs.findIndex(([pattern])=>pattern.test(slug));
    const hash=Array.from(slug).reduce((n,c)=>(n*31+c.charCodeAt(0))>>>0,0);
    const [paper,accent,ink]=[['#e3f2eb','#74ba98','#154c41'],['#ffefd8','#f3b657','#644425'],['#e6effc','#89b2e2','#254664'],['#fbe7df','#ed9476','#733f37'],['#efeafa','#ae99dd','#453663']][hash%5];
    const art=el('span');
    art.className='gx-art';
    art.setAttribute('aria-hidden','true');
    art.innerHTML='<svg viewBox="0 0 64 64" fill="none" stroke="'+ink+'" color="'+accent+'" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round"><rect width="64" height="64" rx="12" fill="'+paper+'" stroke="none"/><g transform="rotate('+(hash%2?5:-5)+' 32 32)">'+motifs[index][1]+'</g></svg>';
    a.prepend(art);
    a.classList.add('gx-story');
  }
  all('.fp-directory .fp-list a,.grid a.card[href^="blog-"]:not(.feat),.fp-paths a[href]').forEach(illustrate);
  all('.fp-paths small,.lp-topics a span').forEach(n=>{if(n.textContent.endsWith(' →'))n.textContent=n.textContent.slice(0,-2);});
  function library(box) {
    const data=JSON.parse(one('#lp-data').textContent), filters=all('input,select',box);
    const [input,level,subject,kind]=filters;
    const list=one('.fp-list',box),more=one('.lp-more',box),status=one('[role=status]',box);
    const defaults=one('#lp-default');
    let limit=10;
    function render() {
      const q=query(input.value);
      const active=filters.some(n=>n.value.trim());
      defaults.hidden=active;
      list.textContent='';
      status.textContent='';
      more.hidden=true;
      if(!active)return;
      const matches=data.filter(e=>(!kind.value||e.kind===kind.value)&&(!subject.value||e.subject.includes(subject.value)))
        .map(e=>[e,score(e,q,level.value)]).filter(r=>r[1]).sort((a,b)=>b[1]-a[1]);
      status.textContent=matches.length ? matches.length+(matches.length===1?' result':' results') :
        'No resources match. Try fewer words or clear the filters.';
      matches.slice(0,limit).forEach(([e])=>{
        const a=el('a');a.href=e.url;
        a.appendChild(el('strong',e.name));
        const tag=e.level.length===1?['Foundations','Level I','Level II','Level III'][e.level[0]]+' · ':'';
        a.appendChild(el('small',tag+e.kind));illustrate(a);list.appendChild(a);
      });
      more.hidden=limit>=matches.length;
    }
    function refresh(){
      limit=10;
      const p=new URLSearchParams();
      filters.forEach(n=>{if(n.value)p.set(n.name,n.value);});
      render();
      if(location.protocol!=='file:') history.replaceState(null,'',location.pathname+(p.toString()?'?'+p:'')+'#search');
    }
    const params=new URLSearchParams(location.search);
    filters.forEach(n=>{
      n.value=params.get(n.name)||'';
      n.addEventListener(n===input?'input':'change',refresh);
    });
    one('.lp-clear',box).onclick=()=>{filters.forEach(n=>n.value='');refresh();input.focus();};
    more.onclick=()=>{let index=limit;limit+=10;render();if(list.children[index])list.children[index].focus();};
    box.hidden=false;render();
    if(location.hash==='#search') input.focus({preventScroll:true});
  }
  if(one('.lp-explorer'))library(one('.lp-explorer'));
  // Preserve the server-rendered collections as a no-script fallback.
  const directory=one('.fp-directory');
  if(!directory)return;
  const root=one('#lp-default')||directory;
  const groups=Array.from(root.children).filter(n=>n.matches('details:not(.lp-case)'));
  if(!groups.length)return;
  const finder=one('.fp-find',root);
  const icons={
    'Level I guides':'M4 19V13H8V19ZM10 19V9H14V19ZM16 19V5H20V19Z',
    'Level II guides':'M3 17L9 11L13 15L21 6M15 6H21V12',
    'Level III guides':'M12 3L22 8L12 13L2 8ZM3 12L12 17L21 12M3 16L12 21L21 16',
    'Study methods and practice':'M12 6Q7 3 2 5V18Q7 16 12 19Q17 16 22 18V5Q17 3 12 6V19',
    'Calculator and formulas':'M5 3H19V21H5ZM8 7H16M8 11H9M12 11H13M16 11V17M8 14H9M12 14H13M8 17H9M12 17H13',
    'Exam logistics and fees':'M4 5H20V21H4ZM8 3V7M16 3V7M4 10H20M8 15L11 18L16 13',
    'Results and pass rates':'M12 3A9 9 0 1 0 21 12H12ZM16 3V8H21Q20 4 16 3Z',
    'CFA Program essentials':'M2 9L12 4L22 9L12 14ZM6 11V17Q12 21 18 17V11M22 9V16',
    'Compare qualifications':'M3 7H21L17 3M21 17H3L7 21M21 7L17 11M3 17L7 13',
    'Careers and pay':'M3 7H21V20H3ZM8 7V4H16V7M3 11Q12 16 21 11M12 12V15'
  };
  const labels={'Study methods and practice':'Study methods','Calculator and formulas':'Calculator & formulas',
    'Exam logistics and fees':'Exam dates & fees','Results and pass rates':'Results & pass rates',
    'CFA Program essentials':'CFA essentials','Compare qualifications':'Qualifications','Careers and pay':'Careers & pay'};
  const board=el('div'),menu=el('div'),panels=el('div');
  board.className='gx-board';
  menu.className='gx-menu';
  menu.setAttribute('role','tablist');
  menu.setAttribute('aria-label','Guide topics');
  panels.className='gx-panels';
  groups[0].before(board);
  board.append(menu,panels);
  const tabs=[],lists=[];
  const announce=el('p');
  announce.className='gx-label';
  announce.setAttribute('role','status');
  menu.after(announce);
  groups.forEach((g,i)=>{
    const topic=one('summary span',g).textContent, list=one('.fp-list',g);
    const tab=el('button');
    tab.type='button';
    tab.id='gx-tab-'+i;
    tab.setAttribute('role','tab');
    tab.dataset.topic=topic;
    list.id='gx-list-'+i;
    list.setAttribute('role','tabpanel');
    list.setAttribute('aria-labelledby',tab.id);
    tab.setAttribute('aria-controls',list.id);
    tab.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="'+(icons[topic]||icons['CFA Program essentials'])+'"/></svg>';
    tab.append(el('span',labels[topic]||topic),el('small',String(list.children.length)));
    tabs.push(tab);lists.push(list);menu.append(tab);panels.append(list);g.remove();
  });
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let active=-1,delay,searching=false;
  function cancel(){clearTimeout(delay);}
  function select(index,keyboard=false){
    cancel();
    if(searching)return;
    const prev=active;
    active=index;
    tabs.forEach((tab,i)=>{
      tab.setAttribute('aria-selected',String(index===i));
      tab.tabIndex=i===index?0:-1;
      lists[i].hidden=i!==index;
    });
    if(keyboard)tabs[index].focus();
    if(prev===index)return;
    const list=lists[index],count=list.children.length;
    announce.textContent=tabs[index].dataset.topic+' · '+count+(count===1?' guide':' guides');
    if(prev>=0&&!reduced.matches&&list.animate){
      list.animate([{opacity:.32,transform:'translateY(7px)'},{opacity:1,transform:'translateY(0)'}],
        {duration:230,easing:'cubic-bezier(.2,.7,.25,1)'});
    }
  }
  tabs.forEach((tab,i)=>{
    tab.addEventListener('pointerenter',e=>{
      cancel();
      if(e.pointerType!=='mouse'||panels.contains(document.activeElement))return;
      // Give a pointer travelling across the second row time to reach the guides.
      delay=setTimeout(()=>select(i),170);
    });
    tab.addEventListener('pointerleave',cancel);
    tab.addEventListener('click',()=>select(i));
    tab.addEventListener('keydown',e=>{
      const columns=getComputedStyle(menu).gridTemplateColumns.split(' ').length;
      const keys={ArrowRight:i+1,ArrowLeft:i-1,ArrowUp:i-columns,ArrowDown:i+columns,Home:0,End:tabs.length-1};
      if(!(e.key in keys))return;
      e.preventDefault();
      select((keys[e.key]+tabs.length)%tabs.length,true);
    });
  });
  menu.addEventListener('focusin',cancel);
  menu.addEventListener('keydown',e=>{
    if(e.key==='Tab'&&!e.shiftKey&&active>=0){
      const first=one('a',lists[active]);
      if(first){e.preventDefault();first.focus();}
    }
  });
  select(0);
  if(one('#lp-default')){
    const collection=one('h2',root);
    const featured=one('.fp-paths',root);
    const shortcuts=all('.lp-links',root);
    const headers=all('h2',root);
    // Links to the level hubs are distinct from the previews.
    headers[2].textContent='Explore guides';
    headers[1].textContent='Courses and tools';
    root.append(headers[1],...shortcuts,collection,featured);
  }
  if(finder){
    const input=one('input',finder);
    const results=el('div');results.className='fp-list gx-matches';board.after(results);
    function filter(){
      const q=query(input.value);
      searching=!!input.value.trim();
      cancel();
      board.hidden=searching;
      results.hidden=!searching;
      results.textContent='';
      if(searching)lists.forEach((list,i)=>all('a',list).forEach(a=>{
        const url=a.getAttribute('href');
        const level=query(url.replace(/-/g,' ')).level || query(a.textContent).level;
        if(score({name:a.textContent,url,level:level?[+level]:[1,2,3],subject:[tabs[i].dataset.topic],kind:'guide',keywords:''},q,''))results.append(a.cloneNode(true));
      }));
      const n=results.children.length;
      finder.nextElementSibling.textContent=searching?(n?n+(n===1?' matching guide':' matching guides'):'No matching guides in this collection.'):'';
    }
    finder.hidden=false;
    input.oninput=filter;
    one('button',finder).onclick=()=>{input.value='';filter();input.focus();};
    filter();
  }
})();
