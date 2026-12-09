"""End-to-end tests for DeepSeek Harness (dsh >= 0.2.2-rc.5) adaptation and Cordis plugin."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from support import SOURCE_PACKAGE, SOURCE_SCRIPT, RepoTestCase, make_temp_dir, remove_temp_tree

from ttlib import __version__
from ttlib.dsh import DSH_PLUGIN_PACKAGE, dsh_plugin_status
from ttlib.install import detect_platforms

NODE = shutil.which("node")
PLUGIN_DIR = SOURCE_PACKAGE / "assets" / "dsh-plugin"


class DshBundleMetadataTest(unittest.TestCase):
    def test_bundle_manifest_locales_and_icon_satisfy_dsh_contract(self):
        manifest = json.loads((PLUGIN_DIR / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], DSH_PLUGIN_PACKAGE)
        self.assertEqual(manifest["version"], __version__)
        self.assertEqual(manifest["type"], "module")
        self.assertEqual(manifest["engines"]["dsh"], ">=0.2.2-rc.5")
        self.assertEqual(manifest["dsh"]["bundle"]["patch"], "./cordis.patch.yml")
        self.assertEqual(manifest["icon"], "./icon.svg")
        self.assertEqual(manifest["exports"]["."], "./index.js")
        self.assertEqual(manifest["exports"]["./package.json"], "./package.json")
        self.assertEqual(manifest["exports"]["./locale/*.json"], "./locale/*.json")
        self.assertEqual(manifest["exports"]["./icon"], "./icon.svg")

        for entry in manifest["files"]:
            if "*" in entry:
                self.assertTrue(list(PLUGIN_DIR.glob(entry)), entry)
            else:
                self.assertTrue((PLUGIN_DIR / entry).is_file(), entry)

        for lang in ("en", "zh"):
            locale_data = json.loads((PLUGIN_DIR / "locale" / f"{lang}.json").read_text(encoding="utf-8"))
            self.assertTrue(locale_data["meta"]["title"].strip(), lang)
            self.assertTrue(locale_data["meta"]["description"].strip(), lang)

        icon_bytes = (PLUGIN_DIR / "icon.svg").read_bytes()
        self.assertIn(b"<svg", icon_bytes)
        self.assertLessEqual(len(icon_bytes), 256 * 1024)

        self.assertIn(DSH_PLUGIN_PACKAGE, (PLUGIN_DIR / "cordis.patch.yml").read_text(encoding="utf-8"))
        self.assertIn("./index.js", (PLUGIN_DIR / "overlay.patch.yml").read_text(encoding="utf-8"))


class DshInitAndStatusTest(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.fake_dsh_home = make_temp_dir()
        self.fake_tt_home = make_temp_dir()
        self.addCleanup(remove_temp_tree, self.fake_dsh_home)
        self.addCleanup(remove_temp_tree, self.fake_tt_home)
        self.dsh_env = {
            "DSH_HOME": str(self.fake_dsh_home),
            "TT_HOME": str(self.fake_tt_home),
        }

    def test_dsh_init_writes_dsh_skills_and_prints_registration_steps(self):
        completed = self.tt("init", "--dsh", script=SOURCE_SCRIPT, env=self.dsh_env)
        self.assert_ok(completed)
        config = json.loads(self.read(".trellis/tiny/config.json"))
        self.assertEqual(config["platforms"], ["dsh"])
        self.assertTrue((self.root / "AGENTS.md").is_file())
        self.assertTrue((self.root / ".dsh/skills/tt-task/SKILL.md").is_file())
        self.assertIn("disable-model-invocation: true", self.read(".dsh/skills/tt-status/SKILL.md"))
        self.assertNotIn("disable-model-invocation", self.read(".dsh/skills/tt-task/SKILL.md"))
        self.assertFalse((self.root / ".claude").exists())
        self.assertFalse((self.root / ".codex").exists())
        self.assertFalse((self.root / ".agents").exists())
        self.assertIn(DSH_PLUGIN_PACKAGE, completed.stdout)
        self.assertIn("Plugins -> Add plugin", completed.stdout)
        self.assertIn("dsh plugin --profile web add", completed.stdout)

    def test_deleted_dsh_skill_stays_deleted_on_update(self):
        self.assert_ok(self.tt("init", "--dsh", script=SOURCE_SCRIPT, env=self.dsh_env))
        self.commit("install dsh")
        target = self.root / ".dsh/skills/tt-status/SKILL.md"
        target.unlink()
        updated = self.tt("update", script=SOURCE_SCRIPT, env=self.dsh_env)
        self.assert_ok(updated)
        self.assertIn("not recreated because you deleted it", updated.stdout)
        self.assertFalse(target.exists())

    def test_status_detects_unregistered_profile_bundle_and_home_patch(self):
        self.assert_ok(self.tt("init", "--dsh", script=SOURCE_SCRIPT, env=self.dsh_env))
        self.commit("install dsh")

        # 1. Empty DSH_HOME -> hint shown in en and zh.
        status_en = self.tt("status", env={**self.dsh_env, "TT_LANG": "en"})
        self.assert_ok(status_en)
        self.assertIn("DeepSeek Harness plugin not registered", status_en.stdout)
        status_zh = self.tt("status", env={**self.dsh_env, "TT_LANG": "zh"})
        self.assert_ok(status_zh)
        self.assertIn("本机 DeepSeek Harness 尚未挂载 tiny-trellis 插件", status_zh.stdout)

        # 2. Installed in dependencies only (disabled / omitted from dsh.profile.bundles) -> still unregistered.
        web_dir = self.fake_dsh_home / "profiles" / "web"
        web_dir.mkdir(parents=True)
        (web_dir / "package.json").write_text(
            json.dumps({
                "dependencies": {DSH_PLUGIN_PACKAGE: "file:/tmp/dsh-plugin"},
                "dsh": {"profile": {"bundles": ["@deepseek-ai/dsh-base"]}},
            }),
            encoding="utf-8",
        )
        self.assertFalse(dsh_plugin_status(self.fake_dsh_home).is_installed)

        # 3. Full-line and inline YAML comments in home cordis.patch.yml -> still unregistered.
        (self.fake_dsh_home / "cordis.patch.yml").write_text(
            f"# - name: '{DSH_PLUGIN_PACKAGE}'\n"
            f"- id: other # {DSH_PLUGIN_PACKAGE}\n",
            encoding="utf-8",
        )
        self.assertFalse(dsh_plugin_status(self.fake_dsh_home).is_installed)

        # 3b. Unreadable / invalid UTF-8 files under DSH_HOME never crash status or init.
        desktop_dir = self.fake_dsh_home / "profiles" / "desktop"
        desktop_dir.mkdir(parents=True)
        (desktop_dir / "package.json").write_bytes(b"\xff\xfe\x00invalid-utf8")
        (self.fake_dsh_home / "cordis.patch.yml").write_bytes(b"\x80\x81\x82")
        self.assertFalse(dsh_plugin_status(self.fake_dsh_home).is_installed)
        resilient_status = self.tt("status", env={**self.dsh_env, "TT_LANG": "en"})
        self.assert_ok(resilient_status)
        self.assertIn("DeepSeek Harness plugin not registered", resilient_status.stdout)
        (desktop_dir / "package.json").unlink()
        (self.fake_dsh_home / "cordis.patch.yml").unlink()

        # 4. Profile-level cordis.patch.yml entry -> detected as installed in that profile.
        (web_dir / "cordis.patch.yml").write_text(
            f"- insert:\n    - id: tiny-trellis\n      name: '{DSH_PLUGIN_PACKAGE}'\n",
            encoding="utf-8",
        )
        st_profile_patch = dsh_plugin_status(self.fake_dsh_home)
        self.assertTrue(st_profile_patch.is_installed)
        self.assertEqual(st_profile_patch.installed_profiles, ("web",))
        (web_dir / "cordis.patch.yml").unlink()

        # 5. Selected in web profile bundles -> detected as installed, hint disappears.
        (web_dir / "package.json").write_text(
            json.dumps({
                "dependencies": {DSH_PLUGIN_PACKAGE: "file:/tmp/dsh-plugin"},
                "dsh": {"profile": {"bundles": ["@deepseek-ai/dsh-base", DSH_PLUGIN_PACKAGE]}},
            }),
            encoding="utf-8",
        )
        st = dsh_plugin_status(self.fake_dsh_home)
        self.assertTrue(st.is_installed)
        self.assertEqual(st.installed_profiles, ("web",))
        status_registered = self.tt("status", env=self.dsh_env)
        self.assert_ok(status_registered)
        self.assertNotIn("DeepSeek Harness plugin not registered", status_registered.stdout)

        # 6. Home cordis.patch.yml entry -> detected as installed_globally, and fresh init reports registered in en/zh.
        (web_dir / "package.json").unlink()
        (self.fake_dsh_home / "cordis.patch.yml").write_text(
            f"- insert:\n    - id: tiny-trellis\n      name: '{DSH_PLUGIN_PACKAGE}'\n",
            encoding="utf-8",
        )
        st_global = dsh_plugin_status(self.fake_dsh_home)
        self.assertTrue(st_global.installed_globally)
        self.assertTrue(st_global.is_installed)

        for lang, expected in (
            ("en", "is already registered (home cordis.patch.yml)"),
            ("zh", "已挂载 @tiny-trellis/dsh-plugin 插件（全局 cordis.patch.yml）"),
        ):
            fresh = make_temp_dir()
            self.addCleanup(remove_temp_tree, fresh)
            subprocess.run(["git", "init", "-q"], cwd=fresh, check=True)
            subprocess.run(["git", "config", "user.name", "Test User"], cwd=fresh, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=fresh, check=True)
            subprocess.run(
                ["git", "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", "init"],
                cwd=fresh,
                check=True,
            )
            fresh_init = subprocess.run(
                [sys.executable, str(SOURCE_SCRIPT), "init", "--dsh"],
                cwd=fresh,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env={**os.environ, **self.dsh_env, "TT_LANG": lang},
            )
            self.assertEqual(fresh_init.returncode, 0, fresh_init.stdout + fresh_init.stderr)
            self.assertIn(expected, fresh_init.stdout)

        # Remove home patch -> zh init prints localized setup steps even when project files are up to date.
        (self.fake_dsh_home / "cordis.patch.yml").unlink()
        unreg_zh = self.tt("init", "--dsh", script=SOURCE_SCRIPT, env={**self.dsh_env, "TT_LANG": "zh"})
        self.assert_ok(unreg_zh)
        self.assertIn("DeepSeek Harness 生命周期插件（@tiny-trellis/dsh-plugin）已就绪", unreg_zh.stdout)

    def test_detect_platforms_recognizes_dsh_markers(self):
        clean_env = {
            k: v for k, v in os.environ.items()
            if k not in ("TT_DETECTED_PLATFORMS", "ANTIGRAVITY_CLI", "DSH_HOME", "DSH_PROFILE")
        }
        empty_home = self.fake_dsh_home / "empty-home"
        empty_home.mkdir()
        with mock.patch.dict(os.environ, {**clean_env, "DSH_HOME": ""}, clear=True):
            with mock.patch("ttlib.install.shutil.which", return_value=None):
                with mock.patch("ttlib.install.dsh_home", return_value=empty_home):
                    self.assertNotIn("dsh", detect_platforms(self.root))

                    (self.root / ".dsh").mkdir()
                    self.assertIn("dsh", detect_platforms(self.root))
                    (self.root / ".dsh").rmdir()

                    (empty_home / "profiles").mkdir()
                    self.assertIn("dsh", detect_platforms(self.root))
                    (empty_home / "profiles").rmdir()
                    self.assertNotIn("dsh", detect_platforms(self.root))

        with mock.patch.dict(os.environ, {**clean_env, "DSH_PROFILE": "web"}, clear=True):
            with mock.patch("ttlib.install.shutil.which", return_value=None):
                with mock.patch("ttlib.install.dsh_home", return_value=empty_home):
                    self.assertIn("dsh", detect_platforms(self.root))

    def test_tt_install_mirrors_dsh_plugin_and_status_points_to_installed_home(self):
        bin_dir = make_temp_dir()
        runtime_home = self.fake_tt_home / "installed"
        self.addCleanup(remove_temp_tree, bin_dir)
        installed = subprocess.run(
            [
                sys.executable,
                str(SOURCE_SCRIPT),
                "install",
                "--bin-dir",
                str(bin_dir),
                "--home-dir",
                str(runtime_home),
            ],
            cwd=SOURCE_SCRIPT.parents[1],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "TT_LANG": "en"},
        )
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        mirrored = runtime_home / "dsh-plugin"
        self.assertTrue((mirrored / "package.json").is_file())
        self.assertTrue((mirrored / "index.js").is_file())
        self.assertTrue((mirrored / "cordis.patch.yml").is_file())
        self.assertTrue((mirrored / "overlay.patch.yml").is_file())

        # Installed CLI (even without TT_HOME set) points to its own mirrored <home-dir>/dsh-plugin.
        installed_script = runtime_home / "tt.py"
        init_from_home = self.tt("init", "--dsh", script=installed_script, env={
            "DSH_HOME": str(self.fake_dsh_home),
            "TT_HOME": "",
        })
        self.assert_ok(init_from_home)
        self.assertIn(mirrored.as_posix(), init_from_home.stdout)

        # Source checkout (--dev) points to src/ttlib/assets/dsh-plugin even when TT_HOME has a mirror.
        init_from_source = self.tt("init", "--dsh", script=SOURCE_SCRIPT, env={
            "DSH_HOME": str(self.fake_dsh_home),
            "TT_HOME": str(runtime_home),
        })
        self.assert_ok(init_from_source)
        self.assertIn(PLUGIN_DIR.resolve().as_posix(), init_from_source.stdout)

        # Project-local `.trellis/tiny/tt.py status` prefers the global mirrored bundle when TT_HOME is set.
        status = self.tt("status", env={
            "DSH_HOME": str(self.fake_dsh_home),
            "TT_HOME": str(runtime_home),
        })
        self.assert_ok(status)
        self.assertIn(mirrored.as_posix(), status.stdout)

        uninstalled = subprocess.run(
            [
                sys.executable,
                str(SOURCE_SCRIPT),
                "uninstall",
                "--bin-dir",
                str(bin_dir),
                "--home-dir",
                str(runtime_home),
            ],
            cwd=SOURCE_SCRIPT.parents[1],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "TT_LANG": "en"},
        )
        self.assertEqual(uninstalled.returncode, 0, uninstalled.stdout + uninstalled.stderr)
        self.assertFalse(mirrored.exists())
        self.assertFalse(runtime_home.exists())


@unittest.skipUnless(NODE, "node is required to execute the DSH Cordis plugin tests")
class DshPluginRuntimeNodeTest(RepoTestCase):
    def run_node_scenario(self, script_body: str, extra_env: dict | None = None) -> dict:
        plugin_url = (PLUGIN_DIR / "index.js").resolve().as_uri()
        harness = f"""
import assert from 'node:assert/strict'
import * as plugin from {json.dumps(plugin_url)}

function createMockCtx(workdirMap) {{
  const listeners = new Map()
  const disposers = []
  const warnings = []
  return {{
    warnings,
    logger: {{ warn: (msg) => warnings.push(msg) }},
    workingDirectory: {{
      async ensure(agent) {{
        return workdirMap.get(agent.id) ?? agent.cwd
      }},
    }},
    on(event, fn) {{
      if (!listeners.has(event)) listeners.set(event, [])
      listeners.get(event).push(fn)
    }},
    effect(fn) {{
      const disposer = fn()
      if (typeof disposer === 'function') disposers.push(disposer)
    }},
    async emitSerial(event, payload) {{
      for (const fn of listeners.get(event) ?? []) {{
        await fn(payload)
      }}
    }},
    async emitWaterfall(event, payload, baseDecision) {{
      const fns = listeners.get(event) ?? []
      let idx = 0
      const next = async () => {{
        if (idx >= fns.length) return baseDecision
        const fn = fns[idx++]
        return await fn(payload, next)
      }}
      return await next()
    }},
    async dispose() {{
      for (const d of disposers) await d()
    }},
  }}
}}

function createMockAgent(id, cwd, header = {{}}) {{
  const injected = []
  const steered = []
  let derived = []
  let contentGeneration = 0
  return {{
    id,
    cwd,
    injected,
    steered,
    inbox: {{ nextStep: [] }},
    session: {{
      header,
      surface: {{
        get contentGeneration() {{ return contentGeneration }},
      }},
      deriveMessages() {{ return [...derived] }},
      commit(msg) {{ derived.push(msg) }},
      compact() {{ derived = []; contentGeneration += 1 }},
    }},
    inject(msg) {{
      injected.push(msg)
      this.inbox.nextStep.push(msg)
    }},
    steer(msg) {{
      steered.push(msg)
    }},
  }}
}}

const ctx = createMockCtx(new Map())
assert.equal(plugin.name, 'tiny-trellis')
assert.deepEqual(plugin.inject, ['agents', 'workingDirectory'])
plugin.apply(ctx)

const output = await (async () => {{
{script_body}
}})()
await ctx.dispose()
console.log(JSON.stringify({{ output, warnings: ctx.warnings }}))
"""
        completed = subprocess.run(
            [NODE, "--input-type=module", "-e", harness],
            cwd=self.root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "TT_LANG": "en", **(extra_env or {})},
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        return json.loads(completed.stdout)

    def test_session_start_compaction_recovery_subagent_and_non_tt_repo(self):
        self.install("--dsh")
        self.commit("install dsh")

        non_tt_repo = make_temp_dir()
        self.addCleanup(remove_temp_tree, non_tt_repo)
        subprocess.run(["git", "init", "-q"], cwd=non_tt_repo, check=True)

        result = self.run_node_scenario(f"""
const rootAgent = createMockAgent('root-1', {json.dumps(str(self.root))}, {{}})
await ctx.emitSerial('agent/created', {{ agent: rootAgent, source: 'startup' }})
assert.equal(rootAgent.injected.length, 1)
const initial = rootAgent.injected[0]
assert.equal(initial.role, 'user')
assert.equal(initial.source.kind, 'tiny-trellis')
assert.equal(initial.source.form, 'notice')
assert.equal(initial.source.event, 'session-start')
assert.ok(initial.source.summary.length <= 120)
assert.ok(initial.content[0].text.includes('tiny-trellis: run commands as'))

// Commit injected status into visible surface, clear inbox, run normal pre-step -> no duplicate.
rootAgent.session.commit(initial)
rootAgent.inbox.nextStep.length = 0
const normalDecision = await ctx.emitWaterfall(
  'agent/pre-step',
  {{ agent: rootAgent, messages: [], turn: 1, step: 2 }},
  {{ kind: 'enter', messages: [], startsRequestSeries: true }},
)
assert.equal(normalDecision.messages.length, 0)
assert.equal(normalDecision.startsRequestSeries, true)

// Simulate compaction shadowing the status notice -> pre-step restores it once before runtime-context.
rootAgent.session.compact()
const userPrompt = {{ role: 'user', content: [{{ type: 'text', text: 'continue' }}], source: {{ kind: 'user' }} }}
const runtimeCtx = {{ role: 'user', content: [{{ type: 'text', text: '<runtime/>' }}], source: {{ kind: 'runtime-context' }} }}
const postCompact = await ctx.emitWaterfall(
  'agent/pre-step',
  {{ agent: rootAgent, messages: [userPrompt], turn: 2, step: 2 }},
  {{ kind: 'enter', messages: [userPrompt, runtimeCtx], startsRequestSeries: true }},
)
assert.equal(postCompact.messages.length, 3)
assert.equal(postCompact.startsRequestSeries, true)
assert.equal(postCompact.messages[0], userPrompt)
assert.equal(postCompact.messages[1].source.event, 'session-start')
assert.ok(postCompact.messages[1].content[0].text.includes('tiny-trellis: run commands as'))
assert.equal(postCompact.messages[2], runtimeCtx)

// Subagent is skipped on created and pre-step.
const subAgent = createMockAgent('sub-1', {json.dumps(str(self.root))}, {{ origin: 'subagent', delegationDepth: 1 }})
await ctx.emitSerial('agent/created', {{ agent: subAgent, source: 'startup' }})
assert.equal(subAgent.injected.length, 0)
const subStep = await ctx.emitWaterfall(
  'agent/pre-step',
  {{ agent: subAgent, messages: [{{ role: 'user', content: [{{ type: 'text', text: 'review' }}], source: {{ kind: 'user' }} }}], turn: 1, step: 1 }},
  {{ kind: 'enter', messages: [{{ role: 'user', content: [{{ type: 'text', text: 'review' }}], source: {{ kind: 'user' }} }}] }},
)
assert.equal(subStep.messages.length, 1)

// Non-tt repo is silently ignored.
const otherAgent = createMockAgent('other-1', {json.dumps(str(non_tt_repo))}, {{}})
await ctx.emitSerial('agent/created', {{ agent: otherAgent, source: 'startup' }})
assert.equal(otherAgent.injected.length, 0)

return {{ ok: true }}
""")
        self.assertTrue(result["output"]["ok"])
        self.assertEqual(result["warnings"], [])

    def test_stop_hook_checks_loop_guard_corrupt_state_and_self_healing(self):
        self.install("--dsh")
        check_src = (
            "import json, sys\n"
            "from pathlib import Path\n"
            "needle = 'BA' + 'D'\n"
            "data = json.load(sys.stdin)\n"
            "for f in data['changed_files']:\n"
            "    p = Path(data['root']) / f\n"
            "    if p.is_file() and needle in p.read_text(encoding='utf-8'):\n"
            "        print('found forbidden marker')\n"
            "        sys.exit(1)\n"
        )
        self.write(".trellis/tiny/checks/no_bad.py", check_src)
        self.commit("add check")

        # 1. Remove .runtime to verify fresh-clone interpreter fallback + self-healing.
        shutil.rmtree(self.root / ".trellis/tiny/.runtime")
        self.write("app.py", "BAD = 1\n")

        result1 = self.run_node_scenario(f"""
const agent = createMockAgent('root-stop', {json.dumps(str(self.root))}, {{}})
await ctx.emitSerial('agent/created', {{ agent, source: 'startup' }})
assert.equal(agent.injected.length, 1)
assert.ok(agent.injected[0].content[0].text.includes('1 changed file(s)'))

// Subagent should never run Stop checks even when check fails.
const sub = createMockAgent('sub-stop', {json.dumps(str(self.root))}, {{ origin: 'subagent', delegationDepth: 1 }})
await ctx.emitSerial('agent/turn-stopping', {{ agent: sub, turn: 1 }})
assert.equal(sub.steered.length, 0)

// First stop in turn 1 -> blocks via steer.
await ctx.emitSerial('agent/turn-stopping', {{ agent, turn: 1 }})
assert.equal(agent.steered.length, 1)
assert.equal(agent.steered[0].source.event, 'stop-block')
assert.ok(agent.steered[0].content[0].text.includes('found forbidden marker'))

// Second stop in same turn 1 with no fix -> allowed through, warning logged.
await ctx.emitSerial('agent/turn-stopping', {{ agent, turn: 1 }})
assert.equal(agent.steered.length, 1)
return {{ steeredCount: agent.steered.length }}
""")
        self.assertEqual(result1["output"]["steeredCount"], 1)
        self.assertTrue(any("same check failure came back" in w for w in result1["warnings"]))
        self.assertTrue((self.root / ".trellis/tiny/.runtime/local.json").is_file())

        # 2. Fix app.py -> passes cleanly without steering.
        self.write("app.py", "GOOD = 1\n")
        result2 = self.run_node_scenario(f"""
const agent = createMockAgent('root-pass', {json.dumps(str(self.root))}, {{}})
await ctx.emitSerial('agent/turn-stopping', {{ agent, turn: 2 }})
assert.equal(agent.steered.length, 0)
return {{ ok: true }}
""")
        self.assertTrue(result2["output"]["ok"])
        self.assertEqual(result2["warnings"], [])

        # 3. Corrupt state.json -> blocks once (stop_hook_active: false), then lets through (stop_hook_active: true).
        self.write(".trellis/tiny/.runtime/state.json", "{{corrupt")
        result3 = self.run_node_scenario(f"""
const agent = createMockAgent('root-broken', {json.dumps(str(self.root))}, {{}})
await ctx.emitSerial('agent/turn-stopping', {{ agent, turn: 3 }})
assert.equal(agent.steered.length, 1)
await ctx.emitSerial('agent/turn-stopping', {{ agent, turn: 3 }})
assert.equal(agent.steered.length, 1)
await ctx.emitSerial('agent/disposed', {{ agent }})
return {{ steeredCount: agent.steered.length }}
""")
        self.assertEqual(result3["output"]["steeredCount"], 1)
        self.assertTrue(any("failed twice in a row" in w for w in result3["warnings"]))


if __name__ == "__main__":
    unittest.main()
