#!/usr/bin/env python3
"""
Run this script ONCE while you have internet access.
It downloads all frontend vendor files needed for offline use.

Usage:
    python download_vendors.py

Place this file in your project root (same level as manage.py).
"""

import os
import urllib.request

VENDOR_DIR = os.path.join('static', 'vendor')
FA_CSS_DIR = os.path.join(VENDOR_DIR, 'fontawesome', 'css')
FA_WEB_DIR = os.path.join(VENDOR_DIR, 'fontawesome', 'webfonts')

FILES = {
    # Bootstrap
    os.path.join(VENDOR_DIR, 'bootstrap.min.css'):
        'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css',
    os.path.join(VENDOR_DIR, 'bootstrap.bundle.min.js'):
        'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js',

    # jQuery
    os.path.join(VENDOR_DIR, 'jquery.min.js'):
        'https://code.jquery.com/jquery-3.7.1.min.js',
    os.path.join(VENDOR_DIR, 'jquery-ui.min.js'):
        'https://code.jquery.com/ui/1.13.2/jquery-ui.min.js',
    os.path.join(VENDOR_DIR, 'jquery-ui.min.css'):
        'https://code.jquery.com/ui/1.13.2/themes/base/jquery-ui.css',

    # Alpine.js
    os.path.join(VENDOR_DIR, 'alpine.min.js'):
        'https://cdn.jsdelivr.net/npm/alpinejs@3.14.1/dist/cdn.min.js',

    # Font Awesome CSS
    os.path.join(FA_CSS_DIR, 'all.min.css'):
        'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css',
}

# Font Awesome webfonts (needed for icons to render)
FA_WEBFONTS = [
    'fa-solid-900.woff2',
    'fa-solid-900.ttf',
    'fa-regular-400.woff2',
    'fa-regular-400.ttf',
    'fa-brands-400.woff2',
    'fa-brands-400.ttf',
]
FA_BASE = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/webfonts/'


def download(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        print(f'  [skip] {dest}')
        return
    print(f'  [dl]   {dest}')
    try:
        urllib.request.urlretrieve(url, dest)
        size = os.path.getsize(dest)
        print(f'         → {size:,} bytes')
    except Exception as e:
        print(f'  [ERR]  {dest}: {e}')


if __name__ == '__main__':
    print('\n=== HavenHub Vendor Downloader ===\n')

    for dest, url in FILES.items():
        download(url, dest)

    for wf in FA_WEBFONTS:
        download(FA_BASE + wf, os.path.join(FA_WEB_DIR, wf))

    # Fix Font Awesome CSS paths (CDN uses /webfonts/, local uses ../webfonts/)
    fa_css_path = os.path.join(FA_CSS_DIR, 'all.min.css')
    if os.path.exists(fa_css_path):
        with open(fa_css_path, 'r', encoding='utf-8') as f:
            css = f.read()
        css = css.replace('../webfonts/', '../webfonts/')  # already correct
        with open(fa_css_path, 'w', encoding='utf-8') as f:
            f.write(css)

    print('\n✅ Done! Your static/vendor/ folder is ready for offline use.\n')
    print('Folder structure:')
    for root, dirs, files in os.walk(VENDOR_DIR):
        level = root.replace(VENDOR_DIR, '').count(os.sep)
        print('  ' + '  ' * level + os.path.basename(root) + '/')
        for file in files:
            size = os.path.getsize(os.path.join(root, file))
            print('  ' + '  ' * (level+1) + f'{file}  ({size:,} bytes)')
