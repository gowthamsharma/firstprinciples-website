(() => {
  const box = document.querySelector('.fp-directory');
  const bar = box.querySelector('.fp-find');
  const input = bar.querySelector('input');
  const status = box.querySelector('[role=status]');
  const groups = Array.from(box.querySelectorAll('details'));
  let saved;
  function filter() {
    const query = input.value.trim().toLowerCase();
    if (query && !saved) saved = groups.map(group => group.open);
    let total = 0;
    groups.forEach((group, i) => {
      let count = 0;
      const topic = group.querySelector('summary span').textContent;
      group.querySelectorAll('a').forEach(link => {
        const words = (topic + ' ' + link.textContent + ' ' + link.getAttribute('href').replaceAll('-', ' ')).toLowerCase();
        link.hidden = !query.split(/\s+/).every(word => words.includes(word));
        if (!link.hidden) count++;
      });
      group.hidden = !count;
      if (saved) group.open = query ? !!count : saved[i];
      group.querySelector('small').textContent = count + (count === 1 ? ' guide' : ' guides');
      total += count;
    });
    if (!query) saved = null;
    status.textContent = !query ? '' : total ? total + (total === 1 ? ' match' : ' matches') : 'No guides found. Try a shorter search or clear the search.';
  }
  bar.hidden = false;
  input.addEventListener('input', filter);
  bar.querySelector('button').onclick = () => { input.value = ''; filter(); input.focus(); };
  filter();
})();