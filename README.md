# 0xONI Downloader v3.0

Универсальный веб-загрузчик видео с 1800+ сайтов на NiceGUI.

---

## ✨ Возможности

| Фича | Описание |
|------|----------|
| 🌐 **1800+ сайтов** | YouTube, Rutube, VK, VK Video, Dzen, Bilibili, Twitch и др. |
| 🔧 **Site-specific** | Автонастройка `extractor_args`, `referer`, `User-Agent` под каждую площадку |
| 🍪 **Cookies** | Куки из браузера (Chrome, Firefox, Edge, Brave, Chromium, Opera, Vivaldi, Safari) для VK, Twitch и YouTube через `cookiesfrombrowser`, плюс явный `cookies.txt`; выбор источника в интерфейсе |
| 📋 **Плейлисты/каналы** | Анализ, выбор видео, многопоточная загрузка (3 потока) |
| 📊 **Форматы с размерами** | Показывает размер файла для каждого качества перед загрузкой |
| 🎵 **MP3** | Извлечение аудиодорожки |
| 📝 **Субтитры** | Автоскачивание RU/EN субтитров |
| ✂️ **Обрезка** | Двойной ползунок (range slider) + ручной ввод — ffmpeg режет без перекодировки |
| 🔄 **Автообновление yt-dlp** | Проверка и установка свежей версии при запуске из исходников (в EXE yt-dlp встроен) |
| ☀️🌙 **Тёмная/светлая тема** | Переключатель тем |
| 📜 **История + лог** | Полная история загрузок и детальный лог |

---

## 🚀 Запуск

```bash
pip install -r requirements.txt
python yt-load.py
# Открыть http://localhost:8765
```

---

## 🍪 Cookies

Куки нужны для VK / VK Video, Twitch и YouTube (авторизация, приватные видео, обход «Sign in to confirm you're not a bot»).

Источник выбирается в интерфейсе: поле **«🍪 Куки для VK / Twitch / YouTube»** (сохраняется в `settings.json`).

- **Авто (по умолчанию)** — если рядом с `yt-load.py` есть `cookies.txt`, используется он; иначе для VK/VK Video/Twitch/YouTube подхватываются куки браузера (браузер определяется автоматически по найденному профилю).
- **Chrome / Firefox / Edge / Brave / Chromium / Opera / Vivaldi / Safari** — yt-dlp сам читает куки из выбранного браузера (`cookiesfrombrowser`); при явном выборе браузера куки применяются и к другим сайтам.
- **Только cookies.txt** — берётся только файл `cookies.txt` рядом с `yt-load.py` (формат Netscape, например из расширения «Get cookies.txt LOCALLY»).
- **Не использовать** — куки отключены.

Подсказки:
- Для YouTube войдите в аккаунт в выбранном браузере — тогда пропадает требование «Sign in to confirm you're not a bot».
- На Windows Chrome должен быть закрыт на момент чтения кук (или используйте Firefox/Edge).
- Для старого yt-dlp без поддержки браузера куки экспортируются через `browser-cookie3` во временный Netscape-файл автоматически.

---

## 📦 Сборка в .exe (Windows)

```bash
python build.py web
```

EXE-файл будет в папке `dist/`. При запуске открывает браузер на `localhost:8765`.

Сборка в GitHub Actions: workflow `.github/workflows/build-exe.yml` (запуск вручную через **Actions → Build Windows EXE → Run workflow** или пуш тега `v*`). Готовый `.exe` прикладывается артефактом `0xONI_Downloader_Web-windows`.

> В EXE yt-dlp встроен в сборку: кнопка обновления показывает сообщение, что обновление выходит вместе с новой версией приложения. При запуске из исходников (`python yt-load.py`) автообновление через pip работает.

---

## 🛠 Требования

- Python 3.11+ (yt-dlp требует ≥3.11)
- FFmpeg (для конвертации в MP3 и обрезки)
- Зависимости из `requirements.txt`: `yt-dlp`, `nicegui`, `browser-cookie3`, `aiohttp`

---

## 📄 Лицензия

MIT — см. [LICENSE](LICENSE).

---

## 🔗 Ссылки

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — движок загрузки
- [NiceGUI](https://nicegui.io/) — веб-фреймворк
- [Video-Grabber](https://github.com/Almarus/Video-Grabber/) — вдохновение для site-specific фич
