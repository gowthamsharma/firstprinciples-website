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
        a.appendChild(el('small',tag+e.kind));list.appendChild(a);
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
  const finder=one('.fp-find');
  if(finder){
    const input=one('input',finder),groups=all('.fp-directory > details:not(.lp-case)');
    let saved;
    function filter(){
      const q=query(input.value), active=!!input.value.trim();
      let total=0;
      if(active&&!saved)saved=groups.map(g=>g.open);
      groups.forEach((group,i)=>{
        const subject=one('summary span',group).textContent;
        let count=0;
        all('a',group).forEach(a=>{
          const level=query(a.getAttribute('href').replace(/-/g,' ')).level || query(a.textContent).level;
          a.hidden=!score({name:a.textContent,url:a.getAttribute('href'),level:level?[+level]:[1,2,3],subject:[subject],kind:'guide',keywords:''},q,'');
          if(!a.hidden) count++;
        });
        total+=count;
        group.hidden=!count;
        if(saved)group.open=active?!!count:saved[i];
        one('small',group).textContent=count+(count===1?' guide':' guides');
      });
      if(!active)saved=null;
      finder.nextElementSibling.textContent=active?(total?total+' matching guides':'No matching guides in this collection.'):'';
    }
    finder.hidden=false;
    input.oninput=filter;
    one('button',finder).onclick=()=>{input.value='';filter();input.focus();};
    filter();
  }
})();
