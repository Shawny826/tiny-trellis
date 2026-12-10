# Testing

1. Use `RepoTestCase` for project CLI end-to-end tests. Its setup gives each case a temporary Git repository with a configured identity and one initial README commit, so tests can change files and history in isolation. [Repository fixture](../../tests/support.py#L42) · [Workflow test setup](../../tests/test_workflow.py#L10)
2. Run `init` through `RepoTestCase.install()` using `src/tt.py`, then use `RepoTestCase.tt()` for subsequent commands. Its default target is the temporary project's installed `.trellis/tiny/tt.py`, exercising the copy users run. [CLI runner and install helper](../../tests/support.py#L79) · [Workflow tests](../../tests/test_workflow.py#L31)
3. Keep tests discoverable with `python -m unittest discover -s tests` so contributors can run the same suite as CI, which tests Python 3.9 and 3.x on both Ubuntu and Windows. [CI matrix and test command](../../.github/workflows/test.yml#L19) · [Local test command](../../README.md#running-the-tests)
