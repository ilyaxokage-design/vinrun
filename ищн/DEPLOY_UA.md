# Deploy 24/7 (без ПК)

## 0) Безпека
Якщо токен бота хоч раз був у коді/чаті, обов'язково перевипусти його в BotFather:
1. `/revoke` для старого токена
2. `/token` для нового токена

## 1) Підготувати репозиторій
1. Створи GitHub-репозиторій.
2. Завантаж туди файли проєкту (`main.py`, `handlers.py`, `keyboards.py`, `config.py`, `requirements.txt`, `render.yaml`).

## 2) Деплой на Render (free)
1. Зареєструйся/увійди на Render.
2. Натисни `New` -> `Blueprint` (або `Web Service` і вибери цей repo).
3. Підключи GitHub-репозиторій.
4. Додай змінну середовища:
   - `BOT_TOKEN` = твій токен Telegram
5. Запусти деплой.

Після деплою отримаєш URL, наприклад:
`https://vinrun-telegram-bot.onrender.com/health`

## 3) Щоб free-сервіс не засинав
Render Free засинає після ~15 хв без вхідного трафіку, тому додай автопінг:

Варіант A (найпростіше): cron-job.org
1. Створи акаунт на cron-job.org
2. Додай job на URL `/health`
3. Інтервал: кожні 10 хвилин

Варіант B: UptimeRobot
1. Створи HTTP monitor на `/health`
2. Інтервал 5 хв (free)

## 4) Перевірка
1. У Telegram відправ `/start`
2. Пройди реєстрацію
3. У Render Logs побачиш `NEW_REGISTRATION: {...}`

## Локальний запуск (за потреби)
PowerShell:

```powershell
$env:BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
python .\main.py
```
