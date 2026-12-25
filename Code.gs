/** Telegram → Google Sheets email collector. Deploy as Web App (execute as you; access anyone). */
function doPost(e) {
  const props = PropertiesService.getScriptProperties();
  if (!e || !e.parameter || e.parameter.key !== props.getProperty('WEBHOOK_KEY')) {
    return ContentService.createTextOutput('forbidden');
  }
  const update = JSON.parse((e.postData && e.postData.contents) || '{}');
  const msg = update.message;
  if (!msg || !msg.text || String(msg.text).startsWith('/')) return ContentService.createTextOutput('ok');
  const email = String(msg.text).trim();
  const emailRe = /^[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$/i;
  const chatId = msg.chat.id;
  const token = props.getProperty('TELEGRAM_TOKEN');
  if (!emailRe.test(email)) {
    telegramSend_(token, chatId, 'Не похоже на корректный email. Отправьте адрес в формате name@example.com.');
    return ContentService.createTextOutput('ok');
  }
  try {
    const ss = SpreadsheetApp.openById(props.getProperty('SPREADSHEET_ID'));
    let sheet = ss.getSheetByName('Задача 2');
    if (!sheet) sheet = ss.insertSheet('Задача 2');
    if (sheet.getLastRow() === 0) sheet.appendRow(['Дата и время UTC', 'Email', 'Telegram user ID', 'Telegram username']);
    sheet.appendRow([new Date(), email, msg.from && msg.from.id || '', msg.from && msg.from.username || '']);
    telegramSend_(token, chatId, 'Готово: email добавлен в таблицу.');
  } catch (err) {
    console.error(err);
    telegramSend_(token, chatId, 'Не удалось записать email. Попробуйте позже.');
  }
  return ContentService.createTextOutput('ok');
}
function telegramSend_(token, chatId, text) {
  UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/sendMessage', {
    method: 'post', contentType: 'application/json', payload: JSON.stringify({chat_id: chatId, text: text}), muteHttpExceptions: true
  });
}
/** Run once after setting Script Properties and deploying the web app. */
function setupWebhook() {
  const p = PropertiesService.getScriptProperties();
  const url = p.getProperty('WEB_APP_URL') + '?key=' + encodeURIComponent(p.getProperty('WEBHOOK_KEY'));
  const token = p.getProperty('TELEGRAM_TOKEN');
  const result = UrlFetchApp.fetch('https://api.telegram.org/bot' + token + '/setWebhook', {
    method: 'post', payload: {url: url}, muteHttpExceptions: true
  });
  Logger.log(result.getContentText());
}
