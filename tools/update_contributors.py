#!/usr/bin/env python3
"""Refresh the BrianOS contributors list in the README. Uses only the Python standard library."""
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
REPO = 'jaysanthosh/Brian-dots'
START = '<!-- CONTRIBUTORS:START -->'
END = '<!-- CONTRIBUTORS:END -->'
COPY = {
    'en': (
        'Contributors', 'contributor', 'contributors',
        'Thank you to everyone who helps build BrianOS. Join in by testing a fix, improving a guide or sharing an idea.',
        'Code & documentation', 'Ideas & feedback', 'Contribution guide',
    ),
}


def fetch(endpoint, params):
    url = f'https://api.github.com/repos/{REPO}/{endpoint}?{urlencode(params)}'
    request = Request(url, headers={'Accept': 'application/vnd.github+json'})
    if token := os.environ.get('GITHUB_TOKEN'):
        request.add_unredirected_header('Authorization', f'Bearer {token}')
    try:
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError(f'Incomplete response from {endpoint}')
            return json.load(response), response.headers.get('Link', '')
    except HTTPError as error:
        if error.code in (403, 429):
            raise RuntimeError(f'GitHub denied access or rate limited {endpoint}. Retry later.') from error
        raise


def pages(endpoint, **filters):
    page = 1
    seen = set()
    expected = False
    while True:
        rows, links = fetch(endpoint, dict(filters, per_page=100, page=page))
        if not isinstance(rows, list) or len(rows) > 100:
            raise ValueError(f'Invalid page from {endpoint}')
        if not rows and expected:
            raise ValueError(f'Missing promised page from {endpoint}')
        for row in rows:
            key = row['id']
            if key in seen:
                raise ValueError(f'Overlapping pages from {endpoint}')
            seen.add(key)
            yield row
        expected = 'rel="next"' in links
        if not expected and len(rows) < 100:
            return
        if not rows:
            raise ValueError(f'Empty intermediate page from {endpoint}')
        page += 1


def collect():
    code, feedback, excluded = {}, {}, set()

    def add(user, group):
        if user is None:  # Deleted account
            return
        uid, login = user['id'], user['login']
        if type(uid) is not int or uid <= 0:
            raise ValueError('Invalid account ID')
        if (user['type'] != 'User' or login.casefold() in {'ghost', 'web-flow'}
                or re.search(r'(\[bot\]|[-_]bot)$', login, re.I)):
            excluded.add(login.casefold())
            return
        if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,38}', login):
            raise ValueError('Invalid GitHub login')
        group[uid] = login

    for user in pages('contributors'):
        add(user, code)
    if not code:
        raise ValueError('No commit authors returned')
    for pr in pages('pulls', state='closed', base='main'):
        if pr['merged_at'] and pr['base']['ref'] == 'main':
            add(pr['user'], code)
    for issue in pages('issues', state='all'):
        if 'pull_request' in issue:
            continue
        if any(label['name'].strip().casefold() in {'spam', 'invalid'} for label in issue['labels']):
            if issue['user']:
                excluded.add(issue['user']['login'].casefold())
            continue
        add(issue['user'], feedback)
    for uid in code:
        feedback.pop(uid, None)
    return code, feedback, excluded


def render(lang, code, feedback):
    title, single, plural, thanks, authors, ideas, guide = COPY[lang]
    count = len(code) + len(feedback)
    lines = [f'## {title}', '', f'**{count} {single if count == 1 else plural}** · {thanks}', '']
    for heading, group in [(authors, code), (ideas, feedback)]:
        if not group:
            continue
        people = ', '.join(f'[@{login}](https://github.com/{login})'
                           for login in sorted(group.values(), key=str.casefold))
        lines += [f'**{heading}:** {people}', '']
    lines += [f'Read the [contribution guide](CONTRIBUTING.md) to report a bug, suggest a feature or send a change.', '']
    return '\n'.join(lines).rstrip()


def split_gallery(text):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(END) < text.index(START):
        raise ValueError('Expected exactly one ordered pair of contributor markers')
    before, rest = text.split(START)
    gallery, after = rest.split(END)
    return before, gallery, after


def update(root=ROOT):
    code, feedback, excluded = collect()
    path = root / 'README.md'
    before, old, after = split_gallery(path.read_bytes().decode('utf-8'))
    previous = {login.casefold() for login in re.findall(r'github\.com/([A-Za-z0-9_-]+)', old)}
    current = {login.casefold() for login in code.values()} | {login.casefold() for login in feedback.values()} | excluded
    if previous.difference(current) and len(current) <= len(previous):
        raise ValueError('Previously recognized accounts missing from API results')
    gallery = render('en', code, feedback)
    data = f'{before}{START}\n\n{gallery}\n\n{END}{after}'.encode('utf-8')
    if data != path.read_bytes():
        path.write_bytes(data)
    print(f'{len(code)} code and documentation, {len(feedback)} ideas and feedback')


if __name__ == '__main__':
    try:
        update()
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as error:
        sys.exit(f'Contributor update failed: {error}')
