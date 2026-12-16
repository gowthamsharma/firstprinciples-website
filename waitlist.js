(() => {
  const box = document.querySelector('.waitlist');
  if (!box) return;
  const endpoint = '';
  if (!endpoint) return; // Keep the email link until the private sheet is connected.
  const level = ['','I','II','III'][Number(location.pathname.match(/level-([123])-course/)?.[1])] || '';
  const fallback = box.querySelector('a');
  const section = document.createElement('section');
  section.className = 'fp-signup';
  section.innerHTML = `
    <h2>Join the waitlist</h2>
    <p>Get one email when ${level ? 'CFA Level '+level+' video lessons launch' : 'the first CFA video lessons launch'}. No newsletter.</p>
    <form method="post">
      <label for="fp-address">Email address</label>
      <div><input id="fp-address" type="email" autocomplete="email" maxlength="254" required placeholder="you@example.com" pattern=".+@.+[.].+">
      <button type="submit">Join the waitlist</button></div>
      <input hidden name="website" tabindex="-1" autocomplete="off">
    </form>
    <p role="status" aria-live="polite"></p>
    <small>Changed your mind? <a href="mailto:gkinba@gmail.com?subject=Remove%20me%20from%20the%20waitlist">Request removal</a> · <a href="privacy.html#waitlist">Privacy</a></small>`;
  const form = section.querySelector('form');
  const status = section.querySelector('[role=status]');
  const button = form.querySelector('button');
  form.onsubmit = async event => {
    event.preventDefault();
    if (button.disabled || form.elements.website.value) return;
    button.disabled = true;
    status.textContent = 'Joining…';
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 20000);
    try {
      const email = form.querySelector('#fp-address').value.trim();
      const response = await fetch(endpoint, {
        method:'POST', credentials:'omit', signal:controller.signal,
        body: JSON.stringify({email, level:level || 'First launch'})
      });
      if (!response.ok || (await response.json()).ok !== true) throw Error();
      form.hidden = true;
      status.textContent = 'You’re on the list. We’ll email you when lessons launch.';
    } catch {
      status.textContent = 'We couldn’t confirm your signup. Try again or ';
      fallback.textContent = 'join by email';
      fallback.className = '';
      status.append(fallback);
      button.disabled = false;
    } finally { clearTimeout(timer); }
  };
  box.replaceWith(section);
})();