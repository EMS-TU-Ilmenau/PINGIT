import os
import shutil
import subprocess
import sys
import tempfile
import unittest


PINGIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      'bin', 'pingit')


class StatusTest(unittest.TestCase):
    def setUp(self):
        self.path = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.path)
        self.git('init', '-q')
        self.git('checkout', '-qb', 'newbranch')
        self.git('commit', '-q', '--allow-empty', '-m', 'first')
        self.git('remote', 'add', 'origin', '.')

    def git(self, *args):
        subprocess.check_call(
            ['git', '-c', 'user.name=Tester', '-c', 'user.email=test@example.org',
             '-c', 'commit.gpgsign=false'] + list(args), cwd=self.path)

    def status(self):
        return subprocess.check_output(
            [sys.executable, PINGIT, 'status', '-v'], cwd=self.path,
            stderr=subprocess.STDOUT, universal_newlines=True)

    def test_unpublished_branch(self):
        output = self.status()
        self.assertIn('origin/newbranch', output)
        self.assertIn('may not have been pushed', output)
        self.assertNotIn('ERROR', output)

    def test_missing_branch_does_not_hide_other_remotes(self):
        self.git('remote', 'add', 'second', '.')
        self.git('update-ref', 'refs/remotes/second/newbranch', 'HEAD')
        self.git('commit', '-q', '--allow-empty', '-m', 'second')
        output = self.status()
        self.assertIn('is ahead of second by 1', output)
        self.assertNotIn('ERROR', output)

    def test_published_branch(self):
        self.git('update-ref', 'refs/remotes/origin/newbranch', 'HEAD')
        output = self.status()
        self.assertIn('OK', output)
        self.assertNotIn('WARNING', output)
