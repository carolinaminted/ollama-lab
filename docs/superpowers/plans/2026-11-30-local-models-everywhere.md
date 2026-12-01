# Local Models Everywhere Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One per-machine catalog, app settings that tell the truth about context, and a `lab` command agents call for code review, screenshot reading and quick answers.

**Architecture:** A stdlib Python package `lab/` with one entry script `bin/lab`, linked into `~/.local/bin`. `catalog.json` at the repo root is the only model list; every command validates it, detects the machine from RAM, and talks to Ollama through one injectable client so all logic is tested offline. App files that Ollama generates are corrected in place by line-preserving edits with backups.

**Tech Stack:** Python 3.9-compatible standard library only (`argparse`, `json`, `urllib`, `unittest`, `subprocess`). Bash for the `build-studio.sh` wrapper. Ollama 0.40.19 HTTP API on `localhost:11434`.

**Spec:** [docs/superpowers/specs/2026-11-30-local-models-everywhere-design.md](../specs/2026-11-30-local-models-everywhere-design.md)

## Global Constraints

- Python standard library only, and every file must run on Python 3.9.6 (no `match`, no `X | Y` type syntax at runtime, no nested same-quote f-strings, no `tomllib`).
- Nothing hard-codes a repo path, a home directory or a weight-store path. The repo root is found from the real path of `bin/lab`.
- No personal paths, account identifiers or private screenshots in checked-in files. Fixtures are synthetic.
- A value nobody measured is the string `"unknown"`. Never guess a digest, a context or an overhead.
- No promoted Modelfile, prompt or `-studio` tag name changes.
- Studio numbers are never written as promotion evidence.
- Existing scripts and skills keep working as entry points.
- Tests run offline with `python3 -m unittest discover -s tests -v` from the repo root. No test may contact Ollama or touch real files under `~`.
- Commit after each task on branch `v2-design`. End each commit message with `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- On the Studio keep one mid-size model loaded at a time during live steps (`ollama stop <tag>` first).

## Review Focus

1. **Empty input.** `lab ask review` with empty stdin and no `--file` must exit 2 with a usage line and load no model. Test in Task 4.
2. **Tag spelling.** A tag written `coder-studio` must match Ollama's `coder-studio:latest`, and `qwen3.8:27b` must not gain `:latest`. Test in Task 2.
3. **Non-text input.** A diff with invalid UTF-8 bytes must be read with replacement characters and still be sized and sent. Test in Task 4.
4. **`config.toml` shapes.** A key that is absent, has a trailing comment, or also appears inside a `[table]` must be handled by editing only the top-level line and leaving every other byte unchanged. Test in Task 7.
5. **Unrecognised machine or unconfigured app.** RAM that is neither 32 nor 128 GiB must stop every command with a clear message, and a Mac where `ollama launch` was never used must make `lab doctor` say "not configured", not crash. Tests in Tasks 1 and 7.

## File Structure

| Path | Responsibility |
|---|---|
| `catalog.json` | Machines, roles, jobs, app offers. The only per-machine context list. |
| `bin/lab` | Entry script. Resolves its real path, puts the repo on `sys.path`, calls `lab.cli.main`. |
| `lab/catalog.py` | Load, validate, detect machine, resolve a job to a target. |
| `lab/ollama.py` | HTTP client, tag normalising, context parsing, fit check. |
| `lab/store.py` | Weight-store resolution. |
| `lab/ask.py` | Size estimate, preflight, chat call, truncation check. |
| `lab/build.py` | Build this machine's tags at catalog contexts; record digests. |
| `lab/apps.py` | Read and correct the Codex/ChatGPT app files; the half-free rule. |
| `lab/fallback.py` | Switch an app to the fallback model and back. |
| `lab/install.py` | Link the command; add or remove the agent instruction block. |
| `lab/cli.py` | `argparse` dispatch, `explain`, `doctor`, exit codes. |
| `tests/` | One `test_<module>.py` per module, plus `tests/fakes.py` and `tests/fixtures/`. |

Exit codes, used everywhere: `0` ok, `2` usage, `3` Ollama down, `4` tag missing, `5` wrong build, `6` role does not run on this Mac, `7` input too large, `8` input was cut, `9` answer hit the output limit.

---

### Task 1: Catalog and machine detection

**Files:**
- Create: `catalog.json`, `lab/__init__.py`, `lab/catalog.py`, `tests/__init__.py`, `tests/test_catalog.py`

**Interfaces:**
- Produces:
  - `UNKNOWN = "unknown"`; `class CatalogError(Exception)`; `class UnknownMachine(CatalogError)`; `class NotOnThisMachine(CatalogError)`; `class UnknownJob(CatalogError)`
  - `REPO: Path` (repo root, from this file's real path)
  - `load(path: Optional[Path] = None) -> dict` (reads and validates)
  - `validate(cat: dict) -> None` (raises `CatalogError` naming the bad field)
  - `detect_machine(cat: dict, ram_bytes: Optional[int] = None, env: Optional[dict] = None) -> str`
  - `Target = namedtuple("Target", "job role tag ctx digest base_digest think evidence")`
  - `resolve_job(cat: dict, machine: str, job: str, mode: Optional[str] = None) -> Target`

- [ ] **Step 1: Write `catalog.json`** with this shape and these exact values.

```json
{
  "version": 1,
  "machines": {
    "macbook-pro": {"ram_gib": 128, "gpu_budget_gb": 96, "tag_suffix": ""},
    "mac-studio":  {"ram_gib": 32,  "gpu_budget_gb": 21, "tag_suffix": "-studio"}
  },
  "roles": {
    "coder": {
      "modelfile": "modelfiles/coder/Modelfile",
      "base": "qwen3.8:27b",
      "evidence": "evals/runs/2026-11-01-coder-round2.md",
      "app_only": false,
      "machines": {
        "macbook-pro": {"runs": true, "tag": "coder", "ctx": 32768, "digest": "unknown", "base_digest": "unknown"},
        "mac-studio":  {"runs": true, "tag": "coder-studio", "ctx": 16384, "digest": "unknown", "base_digest": "unknown"}
      }
    }
  },
  "jobs": {
    "review":     {"role": "coder", "think": false},
    "quick":      {"role": "spark-fast", "think": false},
    "screenshot": {"modes": {"fast": "vision-fast", "pro": "vision-pro"}, "default_mode": "fast", "think": null}
  },
  "apps": {
    "overhead_tokens": {"codex": "unknown", "claude": "unknown"},
    "offers": ["spark-fast", "spark-chat", "coder", "vision-fast"],
    "fallback_default": {"macbook-pro": "coder", "mac-studio": "unknown"}
  }
}
```

Add the other seven roles in the same form:

| Role | Base | Evidence | MacBook Pro ctx | Studio |
|---|---|---|---|---|
| `spark-fast` | `gemma4:e2b` | `evals/runs/2026-11-28-spark-shootout.md` | 65536 | runs, 32768 |
| `spark-chat` | `gemma4:e4b` | `evals/runs/2026-11-28-spark-shootout.md` | 65536 | runs, 32768 |
| `architect-high-slow` | `qwen3.8:27b` | `evals/runs/2026-11-01-architect-shootout.md` | 65536 | runs, 16384 |
| `architect-low-fast` | `gemma4:26b` | `evals/runs/2026-11-01-architect-shootout.md` | 65536 | runs, 16384 |
| `architect-high-fast` | `nemotron-3.5-super:120b-a12b` | `evals/runs/2026-11-01-architect-shootout.md` | 65536 | `"runs": false, "tag": null, "ctx": null` |
| `vision-fast` | `gemma4:26b` | `evals/runs/2026-11-29-vision-fast-v5-ab.md` | 65536 | runs, 16384 |
| `vision-pro` | `qwen3.8:27b` | `evals/runs/2026-11-29-vision-pro-ab.md` | 65536 | runs, 16384 |

Tags are `<role>` on the MacBook Pro and `<role>-studio` on the Studio. All digests start `"unknown"`.

- [ ] **Step 2: Write the failing tests** in `tests/test_catalog.py`.

```python
def test_real_catalog_is_valid(self):            catalog.load()
def test_studio_review(self):
    t = catalog.resolve_job(self.cat, "mac-studio", "review")
    self.assertEqual((t.role, t.tag, t.ctx, t.think), ("coder", "coder-studio", 16384, False))
def test_macbook_review_ctx_follows_modelfile(self):
    self.assertEqual(catalog.resolve_job(self.cat, "macbook-pro", "review").ctx, 32768)
def test_screenshot_modes(self):
    self.assertEqual(catalog.resolve_job(self.cat, "mac-studio", "screenshot").tag, "vision-fast-studio")
    self.assertEqual(catalog.resolve_job(self.cat, "mac-studio", "screenshot", "pro").tag, "vision-pro-studio")
    self.assertIsNone(catalog.resolve_job(self.cat, "mac-studio", "screenshot").think)
def test_detect(self):
    self.assertEqual(catalog.detect_machine(self.cat, ram_bytes=32 * 2**30), "mac-studio")
    self.assertEqual(catalog.detect_machine(self.cat, ram_bytes=128 * 2**30), "macbook-pro")
    self.assertEqual(catalog.detect_machine(self.cat, ram_bytes=1, env={"LAB_MACHINE": "macbook-pro"}), "macbook-pro")
def test_unknown_machine(self):
    with self.assertRaises(catalog.UnknownMachine): catalog.detect_machine(self.cat, ram_bytes=64 * 2**30)
def test_unknown_job(self):
    with self.assertRaises(catalog.UnknownJob): catalog.resolve_job(self.cat, "mac-studio", "translate")
def test_validate_rejects(self):   # each mutation raises CatalogError
    # a job pointing at a missing role; a role missing a machine; ctx of 0; runs true with tag null;
    # an offer naming a missing role; a modelfile path that does not exist for a non-app-only role
```

- [ ] **Step 3: Run** `python3 -m unittest tests.test_catalog -v`. Expected: FAIL, `No module named 'lab'`.

- [ ] **Step 4: Implement `lab/catalog.py`.** `detect_machine` reads `LAB_MACHINE` from `env` first, then `ram_bytes`, then `sysctl -n hw.memsize`; it matches `round(ram_bytes / 2**30)` to `ram_gib` exactly. `resolve_job` raises `NotOnThisMachine` when the role's `runs` is false, with a message naming the role and machine.

- [ ] **Step 5: Run the tests.** Expected: PASS.

- [ ] **Step 6: Commit** `catalog.json lab/ tests/` as "Add the model catalog with machine detection and job resolution".

---

### Task 2: Ollama client, weight store and fit check

**Files:**
- Create: `lab/ollama.py`, `lab/store.py`, `tests/fakes.py`, `tests/test_ollama.py`, `tests/test_store.py`

**Interfaces:**
- Produces:
  - `class OllamaDown(Exception)`; `class OllamaError(Exception)` with `.status: int` and `.body: str`
  - `class Client` with `__init__(self, base: str = "http://localhost:11434")`, `tags() -> Dict[str, dict]` (keyed by normalised name), `ps() -> List[dict]`, `show(tag: str) -> dict`, `chat(payload: dict, timeout: int = 1800) -> dict`, `generate(payload: dict, timeout: int = 900) -> dict`, `version() -> str`
  - `norm(tag: str) -> str`; `num_ctx(show: dict) -> Optional[int]`; `num_predict(show: dict) -> Optional[int]`
  - `fit_check(client, tag: str) -> Tuple[str, str]` returning `("fits" | "spills" | "unmeasured", detail)`
  - `resolve_store(env: dict, home: Path, repo: Path) -> Optional[Path]`
  - `tests/fakes.py`: `class FakeClient` taking `tags`, `ps`, `show`, `chat_reply` and optional `raises`, recording every `chat` and `generate` payload in `.calls`

- [ ] **Step 1: Write the failing tests.**

```python
def test_norm(self):
    self.assertEqual(ollama.norm("coder-studio"), "coder-studio:latest")
    self.assertEqual(ollama.norm("qwen3.8:27b"), "qwen3.8:27b")
    self.assertEqual(ollama.norm("frob/mistral-small-4:119b-a6b"), "frob/mistral-small-4:119b-a6b")
    self.assertEqual(ollama.norm("frob/mistral-small-4"), "frob/mistral-small-4:latest")
def test_num_ctx(self):
    show = {"parameters": "num_ctx                        32768\nnum_predict                    4096\n"}
    self.assertEqual((ollama.num_ctx(show), ollama.num_predict(show)), (32768, 4096))
    self.assertIsNone(ollama.num_ctx({"parameters": "temperature 0.2"}))
def test_fit(self):
    ps = [{"name": "coder-studio:latest", "size": 1000, "size_vram": 1000}]
    self.assertEqual(ollama.fit_check(FakeClient(ps=ps), "coder-studio")[0], "fits")
    ps[0]["size_vram"] = 900
    self.assertEqual(ollama.fit_check(FakeClient(ps=ps), "coder-studio")[0], "spills")
    self.assertEqual(ollama.fit_check(FakeClient(ps=[]), "coder-studio")[0], "unmeasured")
    self.assertEqual(ollama.fit_check(FakeClient(raises=ollama.OllamaError(500, "oom")), "coder-studio")[0], "unmeasured")
def test_store_order(self):   # tmp dirs; a candidate counts only if it contains a "blobs" directory
    # env OLLAMA_MODELS wins; else home/.ollama/models; else repo/models; none valid -> None
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_ollama tests.test_store -v`. Expected: FAIL on import.

- [ ] **Step 3: Implement.** `Client` maps a refused connection or timeout to `OllamaDown` and an HTTP error to `OllamaError`. `fit_check` sends `generate` with `{"model": tag, "prompt": "Say OK.", "stream": False, "think": False, "options": {"num_predict": 5}}`, then reads `ps`; "fits" means `size_vram / size >= 0.995`. `norm` appends `:latest` only when the part after the last `/` has no colon.

- [ ] **Step 4: Run the tests.** Expected: PASS.

- [ ] **Step 5: Commit** as "Add the Ollama client, weight-store resolution and a three-way fit check".

---

### Task 3: The job runner

**Files:**
- Create: `lab/ask.py`, `tests/test_ask.py`

**Interfaces:**
- Consumes: `catalog.Target`, `ollama.Client` methods, `ollama.norm`, `ollama.num_ctx`, `ollama.num_predict`
- Produces:
  - `IMAGE_TOKENS = 1500`; `DEFAULT_RESERVE = 2048`
  - `estimate_tokens(text: str, n_images: int = 0) -> int` (`ceil(len(text.encode()) / 3) + IMAGE_TOKENS * n_images`)
  - `run(client, target: Target, text: str, images: List[Path], out, err, clock=time.monotonic) -> int` (returns an exit code)

- [ ] **Step 1: Write the failing tests.** Use a helper `target(ctx=16384, digest="unknown", think=False)` and a `FakeClient` whose `tags` holds `coder-studio:latest` with digest `"abc"`, whose `show` reports `num_ctx 16384`, `num_predict 6144` and a 900-byte system prompt, and whose `chat_reply` is `{"message": {"content": "ANSWER", "thinking": "SECRET"}, "prompt_eval_count": 500, "eval_count": 100, "done_reason": "stop"}`.

```python
def test_ok(self):                     # code 0; out == "ANSWER\n"; "SECRET" in neither stream
    # err has one line containing "coder-studio", "16384" and "GPU"
def test_no_system_message_sent(self):
    self.assertTrue(all(m["role"] != "system" for m in fake.calls[-1]["messages"]))
def test_think_passed_only_when_set(self):   # think False -> payload["think"] is False; think None -> "think" not in payload
def test_missing_tag(self):            # tags == {} -> 4, no chat call
def test_wrong_digest(self):           # target digest "zzz" -> 5, no chat call
def test_unknown_digest_warns(self):   # digest "unknown" -> 0, err contains "digest not recorded"
def test_built_ctx_differs(self):      # show num_ctx 8192 vs target 16384 -> 5, err names both numbers
def test_too_large(self):              # text of 60_000 bytes -> 7, no chat call, err says how many tokens over
def test_input_cut(self):              # reply prompt_eval_count 16000, eval_count 384 -> 8, out is empty
def test_output_limit(self):           # done_reason "length", counts small -> 9, out == "ANSWER\n", err warns
def test_ollama_down(self):            # raises OllamaDown -> 3
def test_spill_reported(self):         # ps size_vram 80% of size -> 0, err contains "partly on CPU"
def test_unload_reported(self):        # ps before lists spark-fast-studio, after does not -> err contains "unloaded spark-fast-studio"
def test_images_sent(self):            # one image -> payload message has "images" with one base64 string
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_ask -v`. Expected: FAIL on import.

- [ ] **Step 3: Implement `run`.** Order: `tags` → tag present → digest check → `show` → built context equals `target.ctx` → size check → `ps` (before) → `chat` → `ps` (after) → cut checks → write. The size check refuses when `estimate_tokens(text, len(images)) + ceil(len(system) / 3) + reserve > ctx`, where `reserve` is the built `num_predict` or `DEFAULT_RESERVE`. The chat payload is `{"model": tag, "messages": [{"role": "user", "content": text, ...}], "stream": False, "keep_alive": "5m"}`. Input counts as cut when `prompt_eval_count + eval_count >= ctx`.

- [ ] **Step 4: Run the tests.** Expected: PASS.

- [ ] **Step 5: Commit** as "Add the job runner with size refusal and truncation checks".

---

### Task 4: The `lab` command with `ask` and `explain`

**Files:**
- Create: `bin/lab` (executable), `lab/cli.py`, `tests/test_cli.py`

**Interfaces:**
- Consumes: `catalog.load`, `catalog.detect_machine`, `catalog.resolve_job`, `ask.run`, `ollama.Client`
- Produces: `main(argv: Optional[List[str]] = None, client=None, stdin=None, out=None, err=None, env=None) -> int`. Later tasks add subcommands to the same parser.

- [ ] **Step 1: Write the failing tests** (all with `env={"LAB_MACHINE": "mac-studio"}` and a `FakeClient`).

```python
def test_review_from_stdin(self):         # stdin b"diff --git ..." -> 0, chat model "coder-studio"
def test_review_from_file(self):          # --file tmp.diff -> 0
def test_review_empty_input(self):        # stdin b"" and no --file -> 2, no chat call, err has "usage"
def test_review_bad_bytes(self):          # stdin b"ok \xff\xfe" -> 0, sent content contains "�"
def test_quick_joins_arg_and_stdin(self): # ["ask","quick","Rewrite:"] + stdin b"hello" -> content "Rewrite:\n\nhello"
def test_screenshot(self):                # --image fixture.png -> model "vision-fast-studio"; --mode pro -> "vision-pro-studio"
def test_screenshot_default_question(self):  # no QUESTION -> content "Read this screenshot."
def test_screenshot_missing_image(self):  # --image nope.png -> 2
def test_role_not_on_machine(self):       # catalog job pointed at architect-high-fast -> 6
def test_explain_loads_nothing(self):     # ["explain","review"] -> 0, no chat or generate call
    # out contains "coder-studio", "16384", "unknown" and "evals/runs/2026-11-01-coder-round2.md"
def test_explain_all_jobs(self):          # ["explain"] lists review, quick, screenshot fast and pro
def test_unknown_machine(self):           # env {} with ram 64 GiB -> non-zero, err names the RAM found
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_cli -v`. Expected: FAIL on import.

- [ ] **Step 3: Implement.** `bin/lab` is a `#!/usr/bin/env python3` script that resolves `os.path.realpath(__file__)`, inserts its parent's parent on `sys.path`, and calls `sys.exit(main())`. `main` reads stdin as bytes and decodes with `errors="replace"`. Stdin is read only when it is not a terminal. `CatalogError` and its subclasses are caught at the top and printed as one line.

- [ ] **Step 4: Run the tests,** then `bin/lab explain`. Expected: PASS, and four lines naming Studio tags.

- [ ] **Step 5: Commit** as "Add the lab command with ask and explain".

---

### Task 5: Build and record

**Files:**
- Create: `lab/build.py`, `tests/test_build.py`
- Modify: `lab/cli.py` (add `build`, `record`), `build-studio.sh`, `catalog.json`

**Interfaces:**
- Consumes: catalog shape, `ollama.fit_check`, `ollama.norm`
- Produces:
  - `modelfile_text(cat: dict, machine: str, role: str, repo: Path) -> str`
  - `build(cat, machine, roles: List[str], repo: Path, run=subprocess.run, client=None, check: bool = False, out=sys.stdout) -> int`
  - `record(cat_path: Path, machine: str, client, out=sys.stdout) -> int` (writes `digest` and `base_digest` for every role built on this machine)
  - CLI: `lab build [ROLE ...] [--check]`, `lab record`

- [ ] **Step 1: Write the failing tests.**

```python
def test_ctx_replaced(self):      # Modelfile with "PARAMETER num_ctx 65536" -> text has "PARAMETER num_ctx 16384" once, other lines identical
def test_ctx_appended(self):      # Modelfile with no num_ctx -> last line "PARAMETER num_ctx 16384"
def test_app_only_role(self):     # role {"app_only": true, "modelfile": null, "base": "gemma4:e4b", ctx 65536}
    self.assertEqual(text, "FROM gemma4:e4b\nPARAMETER num_ctx 65536\n")
def test_skips_roles_not_here(self):   # architect-high-fast on mac-studio is skipped with a line, exit 0
def test_build_runs_create(self): # fake run records ["ollama","create","coder-studio","-f",<tmp path>]
def test_build_failure(self):     # fake run returncode 1 -> exit 1, other roles still attempted
def test_check_unmeasured_fails(self):  # --check with FakeClient(ps=[]) -> exit 1, out contains "could not measure"
def test_record(self):            # tags give coder-studio digest "d1", qwen3.8:27b digest "b1" -> catalog file updated, other machine untouched, JSON still valid
def test_promoted_modelfile_untouched(self):   # source file bytes identical after build
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_build -v`. Expected: FAIL on import.

- [ ] **Step 3: Implement.** Temporary Modelfiles go in a `tempfile.TemporaryDirectory`. `record` rewrites `catalog.json` with `json.dumps(cat, indent=2) + "\n"` and leaves a missing tag as `"unknown"` with a printed note.

- [ ] **Step 4: Replace the body of `build-studio.sh`** after its RAM guard with `exec "$(dirname "$0")/bin/lab" build "$@"`. Remove the `ROLES` array. Keep the header comment, updated to say contexts come from `catalog.json`.

- [ ] **Step 5: Run the tests and** `bash -n build-studio.sh`. Expected: PASS and no output.

- [ ] **Step 6: Live, on the Studio.** Run `./build-studio.sh --check`, then `bin/lab record`. Expected: seven tags built, each "fits", and `git diff catalog.json` shows only `mac-studio` digests changing from `"unknown"`.

- [ ] **Step 7: Commit** as "Build machine tags from the catalog and record their digests".

---

### Task 6: Machine checks on Python 3.9

**Files:**
- Modify: `.claude/skills/lab-status/lab_status.py`
- Create: `tests/test_py39.py`, `tests/test_lab_status.py`

**Interfaces:**
- Consumes: `store.resolve_store`

- [ ] **Step 1: Write the failing tests.**

```python
# tests/test_py39.py
def test_every_script_compiles(self):
    # for each *.py under lab/, bin/lab, evals/*.py, .claude/skills/*/*.py and build helpers:
    #   compile(source, path, "exec") must not raise on the running interpreter
# tests/test_lab_status.py  (load the module by path with importlib)
def test_machine_line_without_store(self):
    # store resolves to None, ps == [] -> line contains "disk free unknown" and "quiet", no exception
def test_machine_line_with_store(self):   # store is a tmp dir -> line contains "disk free" and a number
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_py39 tests.test_lab_status -v` on the Studio. Expected: FAIL with the f-string `SyntaxError` at `lab_status.py` line 114.

- [ ] **Step 3: Fix `lab_status.py`.** Build the loaded-model strings in plain loops before the two `print` calls that nest same-quote f-strings. Replace the module-level `MODELS = ROOT / "models"` with a call to `resolve_store(os.environ, Path.home(), ROOT)`, importing `lab.store` after inserting `ROOT` on `sys.path`. Where the store is `None`, print disk free and blob totals as `unknown` and skip the manifest walk. Split the `--machine` output into a function `machine_line(loaded, pull, store) -> str` so the tests can call it.

- [ ] **Step 4: Run the tests,** then `python3 .claude/skills/lab-status/lab_status.py --machine`. Expected: PASS, and one line starting `Lab:` with no traceback.

- [ ] **Step 5: Commit** as "Make lab status run on Python 3.9 and resolve the weight store".

---

### Task 7: Read app settings and `lab doctor`

**Files:**
- Create: `lab/apps.py`, `tests/test_apps.py`, `tests/fixtures/codex/ollama-launch-models.json`, `tests/fixtures/codex/config.toml`, `tests/fixtures/ollama/config.json`
- Modify: `lab/cli.py` (add `doctor`)

**Interfaces:**
- Produces:
  - `codex_home(env: dict, home: Path) -> Path` (`$CODEX_HOME` or `home/.codex`)
  - `AppState = namedtuple("AppState", "models selected window compact offered")`
  - `read_state(codex: Path, ollama_home: Path) -> Optional[AppState]` (`None` when the model list file is absent)
  - `get_top_level(toml_text: str, key: str) -> Optional[str]` (raw value text, comment stripped)
  - `set_top_level(toml_text: str, key: str, literal: Optional[str]) -> str` (`None` removes the line)
  - `qualifies(ctx: int, overhead) -> Optional[bool]` (`None` when overhead is `"unknown"`; else `overhead <= ctx // 2`)
  - `doctor(cat, machine, client, codex: Path, ollama_home: Path, out) -> int` (0 when no problems, 1 otherwise)

- [ ] **Step 1: Write the synthetic fixtures.** The model list has two local entries (`spark-fast-studio:latest`, `architect-low-fast-studio:latest`, each with `context_window` and `max_context_window` of 128000) and one cloud entry (`gpt-cloud`, 272000). Copy the field set from a real entry but no real values beyond those. `config.toml`:

```toml
model_context_window = 500000   # cloud default
model_auto_compact_token_limit = 450000

model = "spark-fast-studio:latest"
openai_base_url = "http://127.0.0.1:11434/api/codex/v1"

[profiles.other]
model_context_window = 1
```

`config.json` holds `{"integrations": {"chatgpt": {"models": ["spark-fast-studio:latest", "architect-low-fast-studio:latest"]}}}`.

- [ ] **Step 2: Write the failing tests.**

```python
def test_get_top_level(self):
    self.assertEqual(apps.get_top_level(TOML, "model_context_window"), "500000")
    self.assertEqual(apps.get_top_level(TOML, "model"), '"spark-fast-studio:latest"')
    self.assertIsNone(apps.get_top_level(TOML, "missing"))
def test_set_top_level_keeps_comment_and_table(self):
    new = apps.set_top_level(TOML, "model_context_window", "32768")
    self.assertIn("model_context_window = 32768   # cloud default", new)
    self.assertIn("[profiles.other]\nmodel_context_window = 1", new)
    self.assertEqual(len(new.splitlines()), len(TOML.splitlines()))
def test_set_top_level_inserts_before_first_table(self):   # absent key lands above "[profiles.other]"
def test_set_then_remove_round_trips(self):
    self.assertEqual(apps.set_top_level(apps.set_top_level(T, "new_key", "1"), "new_key", None), T)
def test_qualifies(self):
    self.assertIs(apps.qualifies(32768, 16384), True)
    self.assertIs(apps.qualifies(32768, 16385), False)
    self.assertIsNone(apps.qualifies(32768, "unknown"))
def test_read_state(self):      # selected "spark-fast-studio:latest", window 500000, compact 450000, two offered
def test_read_state_unconfigured(self):   # empty dir -> None
def test_doctor_reports_mismatch(self):   # exit 1; out names spark-fast-studio "told 128000, built 32768",
    # the 500000 override, "coder-studio not offered", "architect-low-fast-studio offered but not in catalog offers"
def test_doctor_unconfigured(self):       # exit 0 for the app section; out contains "not configured"
def test_doctor_catalog_checks(self):     # a missing tag and a digest mismatch are each listed
```

- [ ] **Step 3: Run** `python3 -m unittest tests.test_apps -v`. Expected: FAIL on import.

- [ ] **Step 4: Implement.** "Top level" means lines before the first line matching `^\s*\[`. A local entry is one whose normalised `slug` is a key in `client.tags()`. `doctor` also prints the machine, the resolved store, and for every catalog role on this machine: installed or not, digest status, and built context against catalog context. It writes nothing.

- [ ] **Step 5: Run the tests,** then `bin/lab doctor` on the Studio. Expected: PASS, and exit 1 listing the 128000 and 500000 mismatches.

- [ ] **Step 6: Commit** as "Add lab doctor and read-only parsing of app settings".

---

### Task 8: `lab sync`

**Files:**
- Modify: `lab/apps.py`, `lab/cli.py`, `tests/test_apps.py`

**Interfaces:**
- Consumes: Task 7's functions
- Produces:
  - `RESTORE_FILE = "lab-restore.json"` (in the Codex home)
  - `SyncPlan = namedtuple("SyncPlan", "files summary")` where `files` maps `Path` to new text
  - `plan_sync(state, cat, machine, client, codex: Path, ollama_home: Path) -> SyncPlan`
  - `apply_sync(plan: SyncPlan, yes: bool, out) -> bool` (prints a unified diff; writes only when `yes`)
  - `restore_overrides(codex: Path) -> bool`
  - CLI: `lab sync [--yes]`

Rules the plan computes:
- Every local entry's `context_window` and `max_context_window` become its built `num_ctx`.
- The offered set becomes, for each role in `apps.offers`: this machine's tag, kept only when `qualifies` is not `False`, using `apps.overhead_tokens.codex` (the ChatGPT app and Codex share these files). With overhead `"unknown"`, tags are kept and the summary says the rule was not applied.
- A newly offered tag is added to the model list by copying an existing local entry and changing `slug`, `display_name` and the two context fields. Removed tags are dropped from the model list and from `integrations.<app>.models` for each of `chatgpt` and `codex` present in Ollama's `config.json`.
- When the selected model is local, `model_context_window` becomes its context and `model_auto_compact_token_limit` becomes `context * 8 // 10`. When it is a cloud model, neither key is touched.
- The first time either override is changed, the original raw values (or `null` for absent) are saved in `lab-restore.json`. An existing restore file is never overwritten.
- Each file is copied to `<name>.before-lab` before its first write, only if that copy does not exist.

- [ ] **Step 1: Write the failing tests** (all on temporary copies of the fixtures).

```python
def test_contexts_corrected(self):        # spark-fast-studio entry -> 32768 in both fields
def test_cloud_entry_byte_identical(self):
    self.assertEqual(json.dumps(new["models"][2], sort_keys=True), json.dumps(old["models"][2], sort_keys=True))
def test_offers_follow_catalog(self):     # architect-low-fast-studio gone; coder-studio, spark-chat-studio, vision-fast-studio added
def test_overrides_for_local_model(self): # 32768 and 26214; comment on the first line preserved
def test_overrides_untouched_for_cloud_model(self):   # model = "gpt-cloud" -> config.toml not in plan.files
def test_unqualified_tag_dropped(self):   # overhead 9000 -> 16384-context tags not offered, 32768 ones are
def test_dry_run_writes_nothing(self):    # yes=False -> all three files byte-identical, diff printed
def test_backup_and_restore_file(self):   # yes=True -> *.before-lab exist; lab-restore.json holds "500000" and "450000"
def test_idempotent(self):                # second plan after apply has empty files and summary "nothing to change"
def test_restore_round_trip(self):        # apply, then restore_overrides -> config.toml equals the original bytes
def test_credentials_never_read(self):    # an auth.json in the tmp home is untouched and never opened (patch builtins.open to assert)
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_apps -v`. Expected: the new tests FAIL.

- [ ] **Step 3: Implement.** Write JSON files with the indentation the original uses (detect two or four spaces from the second line). Diffs come from `difflib.unified_diff`.

- [ ] **Step 4: Run the tests.** Expected: PASS.

- [ ] **Step 5: Commit** as "Add lab sync to correct app context sizes and offers".

---

### Task 9: `lab fallback` and the app-only tag

**Files:**
- Create: `lab/fallback.py`, `tests/test_fallback.py`
- Modify: `lab/cli.py`

**Interfaces:**
- Consumes: `apps.qualifies`, `apps.read_state`, `apps.plan_sync`, `apps.apply_sync`, `apps.restore_overrides`, `ollama.num_ctx`
- Produces:
  - `APPS = ("codex", "claude")`
  - `choose(cat, machine, app, client) -> Tuple[Optional[str], str]` (tag or `None`, and the reason)
  - `fallback(app, restore: bool, cat, machine, client, codex: Path, ollama_home: Path, run=subprocess.run, out=sys.stdout) -> int`
  - CLI: `lab fallback APP [--restore]`

Behaviour:
- `choose` takes `apps.fallback_default[machine]`. `"unknown"` returns `None` with "no fallback model recorded for this Mac". An overhead of `"unknown"` returns `None` with "measure the app's overhead first". A tag that fails the half-free rule returns `None` and names the context that would be needed (`overhead * 2`).
- Going in runs `ollama launch APP --config --model TAG --yes`, then for `codex` applies `plan_sync` with `yes=True`, then prints the command that starts the app.
- `--restore` runs `ollama launch APP --restore`, then for `codex` calls `restore_overrides`.

- [ ] **Step 1: Write the failing tests.**

```python
def test_choose_ok(self):                 # default "coder", overhead 9000, ctx 32768 on macbook-pro -> ("coder", ...)
def test_choose_unknown_default(self):    # mac-studio default "unknown" -> None, reason has "no fallback model"
def test_choose_unknown_overhead(self):   # -> None, reason has "measure"
def test_choose_too_small(self):          # overhead 20000, ctx 32768 -> None, reason contains "40000"
def test_unsupported_app(self):           # "vscode" -> exit 2
def test_launch_command(self):            # fake run saw ["ollama","launch","codex","--config","--model","coder","--yes"]
def test_refusal_runs_nothing(self):      # choose None -> exit 1, fake run never called
def test_codex_round_trip(self):          # fallback then --restore; fake run for --restore rewrites model = "gpt-cloud";
    # config.toml overrides equal the original bytes; lab-restore.json removed
def test_claude_does_not_touch_codex_files(self):
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_fallback -v`. Expected: FAIL on import.

- [ ] **Step 3: Implement.**

- [ ] **Step 4: Run the tests.** Expected: PASS.

- [ ] **Step 5: Commit** as "Add lab fallback with the half-free rule".

---

### Task 10: `lab install`, agent instructions and docs

**Files:**
- Create: `lab/install.py`, `tests/test_install.py`
- Modify: `lab/cli.py`, `CLAUDE.md`, `AGENTS.md`, `README.md`

**Interfaces:**
- Produces:
  - `BEGIN = "<!-- lab:begin -->"`, `END = "<!-- lab:end -->"`, `BLOCK: str`
  - `apply_block(text: str) -> str`; `remove_block(text: str) -> str`
  - `install(home: Path, repo: Path, yes: bool, remove: bool, out) -> int`
  - CLI: `lab install [--yes] [--remove]`

`BLOCK` is exactly:

```markdown
<!-- lab:begin -->
## Local models (`lab`)

This Mac has local Ollama models for three jobs. Run them with the `lab` command; it picks the right model for this machine.

- Code review: `git diff | lab ask review` or `lab ask review --file PATH`
- Screenshot reading: `lab ask screenshot --image PATH "question"` (add `--mode pro` for the slower, more careful model)
- Quick answer or rewrite: `lab ask quick "instruction"` with optional text on stdin

The answer is on stdout. A non-zero exit means there is no usable answer, and stderr says why. Run `lab explain` to see which model each job uses here.
<!-- lab:end -->
```

- [ ] **Step 1: Write the failing tests.**

```python
def test_apply_appends_once(self):
    once = install.apply_block("# Mine\n"); self.assertEqual(install.apply_block(once), once)
    self.assertTrue(once.startswith("# Mine\n"))
def test_apply_replaces_old_block(self):   # text with an older block between the markers -> exactly one block, current text
def test_remove_restores(self):
    self.assertEqual(install.remove_block(install.apply_block("# Mine\n")), "# Mine\n")
def test_dry_run(self):                    # yes=False -> no link, files unchanged, out shows the block and both target paths
def test_install(self):                    # yes=True in a tmp home -> .local/bin/lab is a symlink to repo/bin/lab;
    # .claude/CLAUDE.md and .codex/AGENTS.md contain BLOCK; a missing file is created
def test_existing_non_link_not_replaced(self):   # a regular file at .local/bin/lab -> exit 1, file unchanged
def test_remove(self):                     # link gone, both files back to original bytes
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_install -v`. Expected: FAIL on import.

- [ ] **Step 3: Implement.**

- [ ] **Step 4: Update the docs.** In `CLAUDE.md` and `AGENTS.md`, replace the per-role context numbers and the "Promoted roles on the Mac Studio" table with one pointer: "`catalog.json` is the record of which tag runs on which Mac and at what context; run `lab explain` or `lab doctor`." Correct the `coder` context to 32,768. Document `lab build` under the Studio rules and add `python3 -m unittest discover -s tests -v` as the test command. In `README.md`, add rows for `catalog.json`, `lab/`, `bin/lab` and `tests/`.

- [ ] **Step 5: Run the full suite:** `python3 -m unittest discover -s tests -v`. Expected: PASS.

- [ ] **Step 6: Commit** as "Add lab install and point the docs at the catalog".

---

### Task 11: Bring the Studio live

Run on the Mac Studio. Each step that edits files under `~` shows a diff first; stop and report if a diff contains anything other than what the step describes.

- [ ] **Step 1: Install.** Run `bin/lab install`, read the output, then `bin/lab install --yes`. Expected: `which lab` prints `~/.local/bin/lab`, and `lab explain` works from another directory.

- [ ] **Step 2: Measure Codex's overhead.** With the app set to `spark-fast-studio`, run `codex exec "Reply with the single word OK."` and read the input-token count it reports. Write it to `apps.overhead_tokens.codex` in `catalog.json`. If the count is within 5% of 32,768, the prompt was cut: record `"unknown"`, continue to Step 4, and repeat this step on the app-only tag.

- [ ] **Step 3: Measure Claude Code's overhead.** Run `ollama launch claude --model spark-fast-studio -- -p "Reply with the single word OK." --output-format json` and read `usage.input_tokens` plus any cache-read tokens. Record it under `apps.overhead_tokens.claude` with the same 5% rule. Note in the commit message how Claude Code was told the context, if the output shows it.

- [ ] **Step 4: Build an app-only tag if needed.** If no offered Studio tag satisfies `overhead <= ctx // 2` for an app, add a role `app-e4b` to `catalog.json` (`"app_only": true`, `"modelfile": null`, `"base": "gemma4:e4b"`, `"evidence": null`, Studio tag `app-e4b-studio`, MacBook Pro `"runs": false`) and add it to `apps.offers`. Try contexts 131072, 98304, 65536 and 49152 in that order, setting the role's Studio `ctx` in `catalog.json` and running `lab build app-e4b --check` each time, keeping the first that reports "fits" and satisfies the rule. If none does, repeat with `app-e2b` on `gemma4:e2b`. If neither works, leave `fallback_default` as `"unknown"` and report it.

- [ ] **Step 5: Set the Studio fallback default.** Write the largest qualifying offered role to `apps.fallback_default["mac-studio"]`, then run `lab record`.

- [ ] **Step 6: Sync.** Run `lab sync`, read the diff, then `lab sync --yes`, then `lab doctor`. Expected: `lab doctor` exits 0.

- [ ] **Step 7: Round-trip the fallback.** Copy `~/.codex/config.toml` to the scratch directory, run `lab fallback codex`, then `lab fallback codex --restore`, then `diff` against the copy. Expected: no difference.

- [ ] **Step 8: Smoke-test the three jobs.**

```sh
lab ask review --file lab/ask.py
lab ask screenshot --image evals/images/vision-ui-v1/settings.png "List every control and its state."
echo "meeting moved to 3pm thurs, bring the q3 numbers" | lab ask quick "Rewrite as a polite one-line message."
python3 -c "print('x ' * 60000)" | lab ask review; echo "exit $?"
```

Expected: three answers on stdout, each with one stderr line naming a `-studio` tag and `GPU 100%`; the last command prints `exit 7` and `ollama ps` shows no model was loaded for it.

- [ ] **Step 9: Check the session hook.** Start a new Claude Code session in the repo. Expected: the `Lab:` status line and no Python error.

- [ ] **Step 10: Commit** `catalog.json` as "Record Studio digests, app overhead and fallback default".

---

### Task 12: Bring the MacBook Pro live

Run in a session on the MacBook Pro after pulling `v2-design`.

- [ ] **Step 1:** Run `python3 -m unittest discover -s tests -v`. Expected: PASS.
- [ ] **Step 2:** Run `lab doctor` before changing anything and save its output in the scratch directory. It shows whether `ollama launch` has been used here and which tags exist.
- [ ] **Step 3:** Run `bin/lab install --yes`, then `lab record`. Expected: `macbook-pro` digests in `catalog.json` change from `"unknown"`. A promoted tag that is missing stays `"unknown"`; do not build over a promoted tag here without the `/promote` runbook.
- [ ] **Step 4:** Repeat Task 11 Steps 2 and 3 with `coder`. If the overhead differs from the Studio's by more than 10%, record the larger value and say so in the commit message.
- [ ] **Step 5:** Run `lab sync`, read the diff, `lab sync --yes`, then `lab doctor`. Expected: exit 0.
- [ ] **Step 6:** Repeat Task 11 Steps 7 and 8. Expected: tags without the `-studio` suffix.
- [ ] **Step 7: Commit** `catalog.json` as "Record MacBook Pro digests and app settings".
