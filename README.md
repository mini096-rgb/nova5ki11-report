# Nova5ki11 — sales decision dashboard

Open `index.html` in any modern browser. No backend or external dependencies.

## Included interactions
- Month selector (June / July / August) updates daily lead and hot-request KPIs.
- Funnel selector switches warm contacts / hot applications.
- Staffing slider recalculates workload, capacity and deficit/balance/reserve state.
- Recommendation button expands the phased transition plan.

## Staffing math
48 useful hours/day × 7 days = 336 hours/week. One FTE at 5/2 and 7 useful hours/shift = 35 hours/week. 336 / 35 = 9.6, rounded up to 10. Add 20–25% reserve => 12–13 people. For line coverage, 48 / 7 = 6.86, rounded to 7 simultaneously.

## Notes
The brief contains OCR-like typos. The dashboard interprets the call attempts as 96/day and peak hot requests as 86/day, and preserves other figures as provided. Peak launch staffing is explicitly marked as a separate capacity-planning item.

## Telegram → Google Sheets (no separate server)
`Code.gs` is a Google Apps Script webhook implementation. Create the Telegram bot with `@BotFather`, create/import the spreadsheet, paste `Code.gs` into Apps Script, set Script Properties (`TELEGRAM_TOKEN`, `SPREADSHEET_ID`, `WEBHOOK_KEY`, `WEB_APP_URL`), deploy as a Web App executing as the owner with access for anyone, then run `setupWebhook()` once. The bot appends validated emails to the `Задача 2` sheet. Keep the bot token and webhook key private; do not put them in the public spreadsheet or source repository.
