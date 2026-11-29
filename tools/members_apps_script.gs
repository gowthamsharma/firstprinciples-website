/**
 * First Principles: course members (Sign in with Google on the prerequisites courses).
 * Standalone Google Apps Script. Deploy as a web app:
 *   Execute as: Me   ·   Who has access: Anyone
 * POST -> body is JSON text {credential, consent, page}. The Google ID token is checked with Google
 *         (signature, audience, expiry) before anything is stored; one row per email address.
 * The first run creates the spreadsheet "First Principles course members" in the owner's Drive
 * (its ID is kept in Script Properties). Only email people whose "Course and discount emails" says Yes,
 * and remove anyone who unsubscribes (set it to No, or delete the row).
 */
const CLIENT_ID = '85594225552-9ldvuqcasveuigiooemodksvftaqcsap.apps.googleusercontent.com';
const SHEET = 'Members';
const HEAD = ['Email', 'Name', 'Google ID', 'First sign-in', 'Last sign-in', 'Sign-ins', 'Course and discount emails', 'Consent changed', 'First page'];

function book_() {
  const props = PropertiesService.getScriptProperties();
  let id = props.getProperty('BOOK_ID'), ss;
  if (id) ss = SpreadsheetApp.openById(id);
  else { ss = SpreadsheetApp.create('First Principles course members'); props.setProperty('BOOK_ID', ss.getId()); }
  let sh = ss.getSheetByName(SHEET);
  if (!sh) {
    sh = ss.getSheets()[0]; sh.setName(SHEET); sh.clear();
    sh.appendRow(HEAD); sh.setFrozenRows(1); sh.getRange(1, 1, 1, HEAD.length).setFontWeight('bold');
  }
  return sh;
}
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function clip_(s, n) { return String(s == null ? '' : s).replace(/^[=+\-@]/, "'$&").slice(0, n || 200); }

/* Google's tokeninfo endpoint checks the signature and expiry; we check the audience and issuer. */
function verify_(token) {
  const r = UrlFetchApp.fetch('https://oauth2.googleapis.com/tokeninfo?id_token=' + encodeURIComponent(token), { muteHttpExceptions: true });
  if (r.getResponseCode() !== 200) return null;
  const c = JSON.parse(r.getContentText());
  if (c.aud !== CLIENT_ID) return null;
  if (['accounts.google.com', 'https://accounts.google.com'].indexOf(c.iss) < 0) return null;
  if (String(c.email_verified) !== 'true' || !c.email) return null;
  return c;
}

function doGet() { return out_({ ok: true }); }

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (x) { return out_({ ok: false, error: 'format' }); }
  const c = verify_(String(d.credential || ''));
  if (!c) return out_({ ok: false, error: 'token' });
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = book_(), now = new Date(), email = String(c.email).toLowerCase();
    const rows = sh.getDataRange().getValues();
    for (let i = 1; i < rows.length; i++) {
      if (String(rows[i][0]).toLowerCase() === email) {
        const r = i + 1;
        sh.getRange(r, 5).setValue(now);
        sh.getRange(r, 6).setValue((Number(rows[i][5]) || 0) + 1);
        if (d.consent === true && rows[i][6] !== 'Yes') { sh.getRange(r, 7).setValue('Yes'); sh.getRange(r, 8).setValue(now); }
        return out_({ ok: true });
      }
    }
    sh.appendRow([email, clip_(c.name, 120), "'" + c.sub, now, now, 1, d.consent === true ? 'Yes' : 'No', d.consent === true ? now : '', clip_(d.page, 120)]);
    return out_({ ok: true });
  } finally { lock.releaseLock(); }
}

/* Run once from the editor: creates the sheet and asks for the permissions the web app needs. */
function setup() {
  book_();
  UrlFetchApp.fetch('https://oauth2.googleapis.com/tokeninfo?id_token=test', { muteHttpExceptions: true });
}
