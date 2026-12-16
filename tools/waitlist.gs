// Standalone Google Apps Script. Run setup once as the intended owner.
function setup() {
  const props = PropertiesService.getScriptProperties();
  if (props.getProperty('WAITLIST_ID')) return;
  const book = SpreadsheetApp.create('First Principles course waitlist');
  const sheet = book.getSheets()[0];
  sheet.setName('Waitlist');
  sheet.appendRow(['Email','Launch','Requested at']);
  sheet.setFrozenRows(1);
  props.setProperty('WAITLIST_ID',book.getId());
}

function doPost(e) {
  function result(ok) {
    return ContentService.createTextOutput(JSON.stringify({ok})).setMimeType(ContentService.MimeType.JSON);
  }
  const lock = LockService.getScriptLock();
  try {
    if (e.postData.contents.length > 512) return result(false);
    const {email,level} = JSON.parse(e.postData.contents);
    if (typeof email !== 'string' || email.length > 254 ||
        !/^[a-z0-9_][a-z0-9_.+'%-]*@[a-z0-9-]+(?:\.[a-z0-9-]+)+$/i.test(email) ||
        !['First launch','I','II','III'].includes(level)) return result(false);
    if (!lock.tryLock(8000)) return result(false);
    const id = PropertiesService.getScriptProperties().getProperty('WAITLIST_ID');
    const sheet = SpreadsheetApp.openById(id).getSheetByName('Waitlist');
    const address = email.toLowerCase();
    const matches = sheet.getRange('A1:A'+sheet.getLastRow()).createTextFinder(address)
      .matchEntireCell(true).findAll();
    if (!matches.some(cell => sheet.getRange(cell.getRow(),2).getValue() === level)) {
      sheet.appendRow([address,level,new Date()]);
      SpreadsheetApp.flush();
    }
    return result(true);
  } catch (error) {
    return result(false);
  } finally {
    if (lock.hasLock()) lock.releaseLock();
  }
}