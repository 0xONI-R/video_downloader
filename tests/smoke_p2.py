#!/usr/bin/env python3
"""Smoke-тесты P2 для yt-load.py (без сети и без браузера).

Запуск:  python tests/smoke_p2.py
Проверяет: авто-субтитры (writeautomaticsub), retries/таймауты, многострочную
очередь, пагинацию плейлиста и ZIP-упаковку, сохранность лимитов P1.
"""
import os
import pathlib
import runpy
import sys
import tempfile
import zipfile

REPO = pathlib.Path(__file__).resolve().parent.parent
TMP = pathlib.Path(tempfile.mkdtemp(prefix='vd_p2_smoke_'))
os.chdir(TMP)
sys.path.insert(0, str(REPO))

for key in ('VD_HOST', 'VD_STORAGE_SECRET', 'VD_AUTH_TOKEN', 'VD_MAX_FILESIZE',
            'VD_MAX_PLAYLIST_ITEMS', 'VD_MAX_URL_LENGTH', 'VD_SUBTITLE_LANGS',
            'VD_DOWNLOAD_RETRIES', 'VD_FRAGMENT_RETRIES', 'VD_EXTRACTOR_RETRIES',
            'VD_SOCKET_TIMEOUT', 'VD_MAX_QUEUE_ITEMS'):
    os.environ.pop(key, None)

from nicegui import ui

run_called = {}
ui.run = lambda **kw: run_called.update(kw)

ns = runpy.run_path(str(REPO / 'yt-load.py'), run_name='__main__')
src = (REPO / 'yt-load.py').read_text(encoding='utf-8')
print('[1] import OK, APP_VERSION=%s, host=%s' % (ns['APP_VERSION'], run_called.get('host')))
assert ns['APP_VERSION'] == '3.0.0'
assert run_called.get('host') == '127.0.0.1'

build_ydl_opts = ns['build_ydl_opts']
base_kw = dict(audio_only_flag=False, quality_val='720', fmt_val='mp4',
               speed_val='Без ограничения', subtitles_flag=False)

# --- 1. Авто-субтитры ---------------------------------------------------
assert ns['get_subtitle_langs']() == ['ru', 'en']
opts = build_ydl_opts('https://example.com/video', subtitles_flag=True, **{
    k: v for k, v in base_kw.items() if k != 'subtitles_flag'})
assert opts['writesubtitles'] is True
assert opts['writeautomaticsub'] is True, 'writeautomaticsub must be enabled'
assert opts['subtitleslangs'] == ['ru', 'en']
assert opts['subtitlesformat'] == 'srt/best'
opts_nosub = build_ydl_opts('https://example.com/video', **base_kw)
assert 'writeautomaticsub' not in opts_nosub and 'writesubtitles' not in opts_nosub
os.environ['VD_SUBTITLE_LANGS'] = 'ru, en, en-orig'
assert ns['get_subtitle_langs']() == ['ru', 'en', 'en-orig']
assert build_ydl_opts('https://example.com/video', subtitles_flag=True, **{
    k: v for k, v in base_kw.items() if k != 'subtitles_flag'})['subtitleslangs'] == ['ru', 'en', 'en-orig']
os.environ['VD_SUBTITLE_LANGS'] = ' , '
assert ns['get_subtitle_langs']() == ['ru', 'en']
os.environ.pop('VD_SUBTITLE_LANGS')
print('[2] subtitles: writesubtitles+writeautomaticsub, langs ru/en, VD_SUBTITLE_LANGS honored')

# --- 2. Retries / таймауты ----------------------------------------------
assert ns['get_download_retries']() == 10
assert ns['get_fragment_retries']() == 10
assert ns['get_extractor_retries']() == 3
assert ns['get_socket_timeout']() == 30
assert opts_nosub['retries'] == 10
assert opts_nosub['fragment_retries'] == 10
assert opts_nosub['extractor_retries'] == 3
assert opts_nosub['socket_timeout'] == 30
assert opts_nosub['file_access_retries'] == 3
os.environ['VD_DOWNLOAD_RETRIES'] = '4'
os.environ['VD_FRAGMENT_RETRIES'] = '7'
os.environ['VD_EXTRACTOR_RETRIES'] = '2'
os.environ['VD_SOCKET_TIMEOUT'] = '45'
opts_env = build_ydl_opts('https://example.com/video', **base_kw)
assert (opts_env['retries'], opts_env['fragment_retries'],
        opts_env['extractor_retries'], opts_env['socket_timeout']) == (4, 7, 2, 45), opts_env
os.environ['VD_SOCKET_TIMEOUT'] = 'bogus'
assert ns['get_socket_timeout']() == 30
for key in ('VD_DOWNLOAD_RETRIES', 'VD_FRAGMENT_RETRIES',
            'VD_EXTRACTOR_RETRIES', 'VD_SOCKET_TIMEOUT'):
    os.environ.pop(key, None)
print('[3] retries/timeouts: defaults 10/10/3/30s, env overrides, invalid -> default')

# --- 3. Существующее поведение не сломано --------------------------------
mp3 = build_ydl_opts('https://example.com/video', audio_only_flag=True, quality_val='720',
                     fmt_val='mp4', speed_val='Без ограничения', subtitles_flag=False)
assert mp3['format'] == 'bestaudio/best'
assert mp3['postprocessors'][0]['key'] == 'FFmpegExtractAudio'
assert mp3['postprocessors'][0]['preferredcodec'] == 'mp3'
cut = build_ydl_opts('https://example.com/video', audio_only_flag=False, quality_val='720',
                     fmt_val='mp4', speed_val='Без ограничения', subtitles_flag=False,
                     trim_start_sec=5.0, trim_end_sec=15.0)
assert cut['format'] == 'best' and callable(cut['download_ranges'])
assert cut['force_keyframes_at_cuts'] is True
custom = build_ydl_opts('https://example.com/video', audio_only_flag=False, quality_val='720',
                        fmt_val='mp4', speed_val='Без ограничения', subtitles_flag=False,
                        custom_format_id='137+140')
assert custom['format'] == '137+140'
assert opts_nosub['format'] == 'bestvideo[height<=720]+bestaudio/best[height<=720]'
assert opts_nosub['merge_output_format'] == 'mp4'
assert opts_nosub['max_filesize'] == 2 * 1024 ** 3
assert opts_nosub['playlistend'] == 50
limited = build_ydl_opts('https://example.com/video', audio_only_flag=False, quality_val='720',
                         fmt_val='mp4', speed_val='5M', subtitles_flag=False)
assert limited['ratelimit'] == 5_000_000
os.environ['VD_MAX_PLAYLIST_ITEMS'] = '7'
assert build_ydl_opts('https://example.com/video', **base_kw)['playlistend'] == 7
os.environ.pop('VD_MAX_PLAYLIST_ITEMS')
print('[4] existing opts intact: MP3, trim, custom format, quality, merge, max_filesize, playlistend, ratelimit')

# --- 4. Очередь URL -------------------------------------------------------
parse_url_lines = ns['parse_url_lines']
assert parse_url_lines('') == []
assert parse_url_lines(' \n \n') == []
assert parse_url_lines(' https://a.example/1 \n\nhttps://b.example/2\nhttps://a.example/1\n\thttps://c.example/3  ') == \
    ['https://a.example/1', 'https://b.example/2', 'https://c.example/3']
assert ns['get_max_queue_items']() == 20
os.environ['VD_MAX_QUEUE_ITEMS'] = '3'
assert ns['get_max_queue_items']() == 3
os.environ.pop('VD_MAX_QUEUE_ITEMS')
assert "queue_btn.on('click', start_batch_download)" in src
assert 'url_queue_input = ui.textarea(' in src
assert "nonlocal queue_active, queue_cancel" in src
print('[5] queue: parse_url_lines strips/blanks/dedupes; limit 20/env; wired to UI button')

# --- 5. Плейлист: пагинация + ZIP ----------------------------------------
assert ns['PLAYLIST_PAGE_SIZE'] == 50
assert ns['PLAYLIST_ZIP_THRESHOLD'] == 5
for needle in ('def show_more_playlist', 'Показать ещё',
               'playlist_videos[:playlist_visible]',
               'len(new_files) > PLAYLIST_ZIP_THRESHOLD',
               'build_zip_archive([str(f) for f in new_files]'):
    assert needle in src, needle
assert 'if completed - failed >= 5' not in src
assert '[:50]' not in src

files = []
for i in range(7):
    p = TMP / f'video_{i}.mp4'
    p.write_bytes(('data-%d' % i).encode())
    files.append(p)
dup_dir = TMP / 'dup'
dup_dir.mkdir()
(dup_dir / 'video_0.mp4').write_bytes(b'B')
files.append(dup_dir / 'video_0.mp4')
archive = ns['build_zip_archive']([str(p) for p in files])
assert archive.is_file() and archive.suffix == '.zip'
with zipfile.ZipFile(archive) as zf:
    names = zf.namelist()
    assert len(names) == 8, names
    assert len(set(names)) == 8, names
    assert 'video_0.mp4' in names and 'video_0_2.mp4' in names, names
    assert zf.read('video_6.mp4') == b'data-6'
    assert zf.read('video_0.mp4') == b'data-0'
    assert zf.read('video_0_2.mp4') == b'B'
try:
    ns['build_zip_archive']([str(TMP / 'missing.mp4')])
except ValueError:
    pass
else:
    raise AssertionError('empty archive must raise ValueError')
print('[6] playlist: pagination (50/«Показать ещё»), >5 files -> single ZIP (8 entries)')

print('P2_SMOKE_OK')
