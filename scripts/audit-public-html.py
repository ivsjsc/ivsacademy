"""Read-only inventory of root and Pages HTML source; no requests or submissions."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re

ROOT = Path(__file__).resolve().parents[1]
LOCALES = {lang: json.loads((ROOT / 'lang' / f'{lang}.json').read_text(encoding='utf-8'))
           for lang in ('vi', 'en', 'zh')}
PLACEHOLDER = re.compile(r'^(translated\b|translate\b|title$|description$|text$|subtitle$|label$|button$|content$|标题$|描述$|翻译[:：])', re.I)


class Source(HTMLParser):
    def __init__(self):
        super().__init__()
        self.keys, self.links, self.h1, self.in_h1 = set(), [], [], False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('a', 'img', 'link', 'script'):
            target = attrs.get('href', attrs.get('src'))
            if target:
                self.links.append((tag, target))
        if attrs.get('data-lang-key'):
            self.keys.add(attrs['data-lang-key'])
        if tag == 'h1':
            self.in_h1 = True
            self.h1.append('')

    def handle_data(self, data):
        if self.in_h1:
            self.h1[-1] += data

    def handle_endtag(self, tag):
        if tag == 'h1':
            self.in_h1 = False


def inspect(path):
    source = path.read_text(encoding='utf-8', errors='replace')
    page = Source()
    page.feed(source)
    rel = path.relative_to(ROOT).as_posix()
    refs = []
    for tag, target in page.links:
        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path or url.path.startswith('/__/'):
            continue
        decoded = unquote(url.path)
        dest = ROOT / decoded.lstrip('/') if decoded.startswith('/') else path.parent / decoded
        if dest.exists() or (not dest.suffix and dest.with_suffix('.html').is_file()):
            continue
        refs.append({'tag': tag, 'target': target})
    translations = []
    for key in sorted(page.keys):
        for lang, strings in LOCALES.items():
            v = strings.get(key)
            if not isinstance(v, str) or not v.strip() or PLACEHOLDER.match(v.strip()):
                translations.append({'lang': lang, 'key': key})
    return {
        'file': rel,
        'literal_placeholder': bool(re.match(r'\s*placeholder\b', source, re.I)),
        'h1_count': len(page.h1),
        'empty_h1': any(not text.strip() for text in page.h1),
        'missing_or_placeholder_translations': translations,
        'missing_local_references': refs
    }


def main():
    files = sorted(set(ROOT.glob('*.html')) | set((ROOT / 'Pages').rglob('*.html')))
    results = [inspect(path) for path in files]
    summary = {
        'source_files': len(results),
        'literal_placeholders': sum(p['literal_placeholder'] for p in results),
        'files_with_translation_gaps': sum(bool(p['missing_or_placeholder_translations']) for p in results),
        'files_with_missing_local_references': sum(bool(p['missing_local_references']) for p in results),
        'missing_local_references': sum(len(p['missing_local_references']) for p in results)
    }
    print(json.dumps({'summary': summary, 'files': results}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
