"""Offline regression tests for the README builder and contributor updater."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import build_readme
import update_contributors as gallery


def user(uid, login, kind='User'):
    return dict(id=uid, login=login, type=kind)


def issue(number, author, *labels, **extra):
    return dict(id=number, user=author, labels=[dict(name=name) for name in labels], **extra)


class Gallery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / 'README.md').write_bytes(
            f'custom\r\n{gallery.START}\n{gallery.END}\r\nfooter'.encode())
        self.data = {'contributors': [user(1, 'Alpha')], 'issues': [], 'pulls': []}
        self.fetch = self.enterContext(patch.object(
            gallery, 'fetch', side_effect=lambda key, params: (self.data[key], '')))

    def snapshot(self):
        return {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()}

    def refresh(self):
        gallery.update(self.root)
        return (self.root / 'README.md').read_bytes().decode('utf-8')

    def test_first_load_and_no_op(self):
        text = self.refresh()
        self.assertIn('**1 contributor**', text)
        self.assertIn('[@Alpha](https://github.com/Alpha)', text)
        self.assertIn('Code & documentation', text)
        before, block, after = gallery.split_gallery(text)
        self.assertEqual((before, after), ('custom\r\n', '\r\nfooter'))
        self.assertIn('CONTRIBUTING.md', block)
        with patch.object(Path, 'write_bytes', side_effect=AssertionError('unexpected write')):
            self.refresh()

    def test_new_people_priority_renames(self):
        self.refresh()
        self.data['issues'] = [issue(1, user(2, 'Delta')), issue(2, user(2, 'Delta'))]
        self.assertIn('**2 contributors**', self.refresh())
        self.data['contributors'] += [user(3, 'Beta'), user(2, 'Charlie')]
        text = self.refresh()
        self.assertIn('**3 contributors**', text)
        self.assertNotIn('Delta', text)
        self.assertNotIn('Ideas & feedback', text)
        self.assertLess(text.index('@Beta'), text.index('@Charlie'))

    def test_filter_and_merged_pulls(self):
        self.data['contributors'].extend([user(4, 'build', 'Bot'), user(5, 'ci[bot]'), user(6, 'docs-bot')])
        self.data['pulls'] = [
            dict(id=7, user=user(7, 'Writer'), merged_at='date', base={'ref': 'main'}),
            dict(id=8, user=user(8, 'Closed'), merged_at=None),
            dict(id=9, user=user(9, 'Other'), merged_at='date', base={'ref': 'dev'})]
        self.data['issues'] = [
            issue(1, user(7, 'Writer')), issue(2, user(8, 'Closed'), pull_request={}),
            issue(3, user(10, 'Ignored'), 'Spam'), issue(4, user(11, 'Ignored'), 'INVALID'),
            issue(5, user(12, 'Reporter'), body='<script>ignored</script>'), issue(6, None)]
        text = self.refresh()
        self.assertEqual(text.count('['), 1 + 3)  # reference link plus @Alpha, @Writer, @Reporter
        self.assertLess(text.index('@Writer'), text.index('Ideas & feedback'))
        self.assertIn('@Reporter', text)
        self.assertNotIn('<script>', text)

    def test_marking_last_report_invalid_removes_only_that_profile(self):
        self.data['issues'] = [issue(1, user(2, 'Reporter'))]
        self.refresh()
        self.data['issues'][0]['labels'] = [{'name': 'invalid'}]
        self.assertNotIn('@Reporter', self.refresh())

    def test_all_pages_and_full_page_without_link(self):
        rows = [user(i, f'test{i}') for i in range(1, 101)]
        self.fetch.side_effect = [(rows, ''), ([user(101, 'Extra')], ''),
                                  ([], ''), ([issue(1, user(102, 'First'))], '<url>; rel="next"'),
                                  ([issue(2, user(103, 'Second'))], '')]
        self.assertIn('**103 contributors**', self.refresh())
        self.assertEqual([c.args[1]['page'] for c in self.fetch.call_args_list], [1, 2, 1, 1, 2])

    def test_incomplete_or_failed_requests_keep_all_files(self):
        self.data['issues'] = [issue(1, user(2, 'Reporter'))]
        self.refresh()
        previous = self.snapshot()
        self.data['issues'] = []
        with self.assertRaises(ValueError):
            self.refresh()
        for answers in ([URLError('offline')], [([], '')], [({}, '')],
                        [([user(1, 'Alpha')], '<url>; rel="next"'), ([], '')]):
            self.fetch.side_effect = answers
            with self.assertRaises((URLError, ValueError)):
                self.refresh()
        self.assertEqual(previous, self.snapshot())

    def test_rate_limit(self):
        self.refresh()
        previous = self.snapshot()
        with patch.object(gallery, 'fetch', REAL_FETCH):
            for status in (403, 429):
                with patch.object(gallery, 'urlopen', side_effect=HTTPError('url', status, 'limit', {}, None)):
                    with self.assertRaisesRegex(RuntimeError, 'rate limited'):
                        self.refresh()
        self.assertEqual(previous, self.snapshot())

    def test_markers_and_untrusted_login(self):
        for invalid in ('', gallery.END + gallery.START, gallery.START * 2 + gallery.END):
            with self.assertRaises(ValueError):
                gallery.split_gallery(invalid)
        self.data['issues'] = [issue(1, user(2, '\"><script>'))]
        with self.assertRaises(ValueError):
            self.refresh()

    def test_readme_is_canonical_and_preserves_gallery(self):
        text = (gallery.ROOT / 'README.md').read_text()
        self.assertEqual(text, build_readme.render('en', True, text))
        rebuilt = build_readme.render('en', True, text, rebuild=True)
        self.assertEqual(gallery.split_gallery(text)[1], gallery.split_gallery(rebuilt)[1])
        self.assertNotIn('docs/presentation', text)
        self.assertNotIn('website/', text)
        self.assertNotIn('leaf.webp', text)
        self.assertEqual(text.count('docs/screenshots/'), 3)


REAL_FETCH = gallery.fetch
if __name__ == '__main__':
    unittest.main()
