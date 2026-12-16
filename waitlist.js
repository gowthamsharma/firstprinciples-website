(() => {
  const box = document.querySelector('.waitlist');
  if (!box) return;
  const endpoint = 'https://script.google.com/macros/s/AKfycbyFfIjq2nr76MZAfa7rPPw7_cTlohi0FOzg-FcGoy0cQHMqB89MxDDxGKjIGPLS3cWd/exec';
  const client = '85594225552-9ldvuqcasveuigiooemodksvftaqcsap.apps.googleusercontent.com';
  const number = location.pathname.match(/level-([123])-course/)?.[1];
  const level = number ? 'Level ' + 'I'.repeat(Number(number)) : 'First launch';
  const subject = number ? 'CFA ' + level + ' video lessons' : 'the first CFA video lessons';
  const fallback = box.querySelector('a');
  const section = document.createElement('section');
  section.className = 'fp-signup';
  section.innerHTML = `<h2>Join the waitlist</h2>
    <p>By joining, you agree to receive one email when ${subject} launch. No newsletter or promotions.</p>
    <button type="button">Join the waitlist</button>
    <p role="status" aria-live="polite"></p>
    <div class="google-choice"></div>
    <small><a href="mailto:gkinba@gmail.com?subject=Remove%20me%20from%20the%20waitlist">Request removal</a> · <a href="privacy.html#waitlist">Privacy</a></small>`;
  const start = section.querySelector('button');
  const status = section.querySelector('[role=status]');
  const host = section.querySelector('.google-choice');
  const request = async options => {
    const response = await fetch(endpoint, {credentials:'omit',signal:AbortSignal.timeout(24000),...options});
    if (!response.ok) throw Error();
    return response.json();
  };
  function retry() {
    start.disabled = false;
    host.replaceChildren();
    status.textContent = 'We couldn’t confirm your signup. Try again or ';
    fallback.className = '';
    fallback.href = 'mailto:gkinba@gmail.com?subject=' + encodeURIComponent('Waitlist: ' + level) +
      '&body=' + encodeURIComponent('Please send me one email when ' + subject + ' launch.');
    fallback.textContent = 'join by email';
    status.append(fallback);
  }
  async function join({credential}) {
    if (!credential || !start.disabled || start.hidden) return;
    host.replaceChildren();
    status.textContent = 'Saving your choice…';
    try {
      const result = await request({method:'POST',body:JSON.stringify({
        credential, action:'waitlist', level, launchConsent:true, page:location.pathname
      })});
      if (!result.ok || result.joined !== level) throw Error();
      start.hidden = true;
      status.textContent = 'You’re on the waitlist. We’ll email you when lessons launch.';
    } catch { retry(); }
  }
  start.onclick = async () => {
    start.disabled = true;
    status.textContent = 'Checking availability…';
    try {
      if ((await request({})).waitlist !== 1) {
        retry();
        status.firstChild.textContent = 'To finish joining, send the prepared email using this link: ';
        return;
      }
      if (!window.google?.accounts?.id) await new Promise((resolve,reject) => {
        const script = document.createElement('script');
        const timer = setTimeout(reject,15000);
        script.onload = () => {clearTimeout(timer); resolve();};
        script.onerror = () => {clearTimeout(timer); reject();};
        script.src = 'https://accounts.google.com/gsi/client';
        document.head.append(script);
      });
      status.textContent = 'Confirm your Google account to join.';
      google.accounts.id.initialize({client_id:client, callback:join, auto_select:false});
      google.accounts.id.renderButton(host,{theme:'outline',size:'large',shape:'pill',text:'continue_with'});
    } catch { retry(); }
  };
  box.replaceWith(section);
})();