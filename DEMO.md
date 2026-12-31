# Efficient debugging in Python — demo script (~43 min)

The code is `pops.py`. The data, `POPS` and `BUDGET_MS`, is in `constants.py`. `pops_logging.py` is the same script with logging to `pops.log`.

`report()` loops over 12 PoPs. For each PoP it gets the region budget and the samples. Then it calls `analyze(samples, budget)`.
`analyze()` does **not** receive the PoP, so inside it you cannot tell which PoP you are looking at.

One bug is planted. Do not tell the audience:

| Bug | PoP | Symptom |
|-----|-----|---------|
| Timeouts (`-1`) counted as latency | `par` (loop item 4) | avg 4.8 ms, "fastest PoP", status OK |

Before the session, run `git init && git add -A && git commit -m start`. Then `git restore pops.py` resets the code between rehearsals.

## Timeline

| Time | Min | Topic |
|------|-----|-------|
| 00–03 | 3 | Intro and code walkthrough |
| 03–09 | 6 | `print()` |
| 09–16 | 7 | `logging` |
| 16–31 | 15 | Breakpoints: basic, expressions, hit count, logpoints, wait for breakpoint |
| 31–40 | 9 | FastAPI in Docker with debugpy, attach VS Code |
| 40–43 | 3 | Recap: which tool when |
| 43–50 | 7 | Buffer / Q&A |

---

## 1. Intro (3 min)
- Show `constants.py`, the loop in `report()`, and `analyze()`.
- Point out: `analyze()` gets the samples, not the PoP name.
- Run `uv run pops.py`. Everything is OK.
- Ask: "`par` is the fastest PoP with 4.8 ms, faster than fra. Is that real?"

## 2. print() (6 min)
Add this in the loop, before `analyze`:
```python
print(f"checking, pop {pop['name']}, samples {samples}")
```
- Run it. The output shows `checking par [14, 13, -1, -1, -1]`. The `-1` values pull the average down.
- Now the print output and the report are mixed together.
- Point out the problems with `print()`:
  - It is noisy.
  - You must remove it afterwards, and you will forget one.
  - It has no levels and no timestamps.
  - You cannot turn it off in production.
- Remove the print: `git restore pops.py`.

## 3. logging (7 min)
Open `pops_logging.py`. Show the three parts:
- `log = logging.getLogger(__name__)` at the top.
- `log.debug("checking %s samples=%s budget=%s", ...)` in the loop. This replaces the print.
- `logging.basicConfig(filename="pops.log", level=os.getenv("LOG_LEVEL", "INFO"), format=...)` in `main()`.

Then:
- Run `uv run pops_logging.py`. The report is clean.
- Run `cat pops.log`. It has only the INFO line, because the level is INFO.
- Run `LOG_LEVEL=DEBUG uv run pops_logging.py; cat pops.log`. Now you see every PoP, with a timestamp, the function name, and the line number.
- Point out `log.exception` in `main()`: if the report crashes, the traceback goes to the file.
  Optional: break the data in `constants.py` (for example `"samples": []`) and show the traceback in `pops.log`.
- Key message: the log line can stay in the code. The level decides what you see.
- Next: we look at the `par` problem without editing code.

## 4. Breakpoints (15 min)
Start the debugger with F5 and the config **Run pops.py**.

**4a. Basic breakpoint (4 min)**
- Click the gutter on `stats = analyze(samples, budget)`.
- Show the Variables pane, the Watch pane (add `pop["name"]`), and the Call Stack.
- Show Step Over (F10), Step Into (F11), Step Out (Shift+F11), and Continue (F5).
- Point out: this breakpoint stops 12 times. That is slow. Next, we make it smarter.

**4b. Expressions (conditional breakpoint) (3 min)**
- Right-click the breakpoint, select **Edit Breakpoint**, select **Expression**, and enter: `pop["name"] == "par"`.
- It stops only once.
- Open the Debug Console and type `samples`, then `[s for s in samples if s >= 0]`. You can try the fix live.
- A condition in `analyze()` can only use what `analyze()` knows. For example: `min(samples) < 0`.

**4c. Hit count (2 min)**
- Remove the condition and set **Hit Count** to `4`. It stops at `par`, the 4th loop item.
- Other forms: `>10` or `%3`.

**4d. Logpoint (2 min)**
- Add a logpoint: `{pop['name']}: {stats}`.
- Point out: this is `print()` without editing the code, and you do not need to clean it up.

**4e. Wait for breakpoint (4 min)**
- Problem: we want to stop **inside** `analyze()`, but only for `par`. `analyze()` does not know the PoP name.
  In real code it is also called from other places, for example the API in section 5.
- Step 1: keep the loop breakpoint with the condition `pop["name"] == "par"`. This is the trigger.
- Step 2: in `analyze()`, on the `avg = ...` line, right-click the gutter and select **Add Triggered Breakpoint**.
  Or use **Edit Breakpoint**, select **Wait for Breakpoint**, and select the loop breakpoint.
- Step 3: run. The breakpoint in `analyze()` stays dormant for ams, fra, and lon.
  The loop breakpoint stops at par. Press Continue once, and the debugger stops in `analyze()` for par.
- Step into the data: `samples` has the -1 values. Fix it:

```python
    probes = len(samples)
    new_samples = [s for s in samples if s >= 0]
    degraded = probes != len(new_samples)

    if degraded:
        status = "DEGRADED"
    elif avg > budget_ms:
        status = "SLOW"
    else:
        status = "OK"
```
  Mark the PoP as `DEGRADED` when there are negative samples. This is a good exercise for the audience.

## 5. FastAPI in Docker with debugpy (9 min)
- Show `Dockerfile`. debugpy wraps uvicorn: `python -m debugpy --listen 0.0.0.0:5678 -m uvicorn main:app ...`.
- Show `compose.yml`. The ports are bound to `127.0.0.1`.
  **Security point:** an exposed debugpy port means remote code execution.
- Run `task up` (stop with `task down`). Then run `curl localhost:8000/pops/par` (or open `/docs`).
- In VS Code, select **Attach to container** and press F5.
- Explain `pathMappings`. It maps your `${workspaceFolder}` to `/app` in the container. Without it, breakpoints stay grey.
- Set a breakpoint in `one_pop()` in `main.py` and send the curl again. The request pauses.
  Show `name` and the request context. Step into `pops.report()`.
- Reuse 4e: put the conditional trigger in the `report()` loop and the triggered breakpoint in `analyze()`.
  Then call `/pops`.
- Variants to mention:
  - `--wait-for-client`: the container waits for VS Code. Use it to debug startup code.
  - Code changes: the volume mount updates the files, but uvicorn runs without `--reload`. Run `docker compose restart api`.
    `--reload` with debugpy is unreliable.

## 6. Recap (3 min)
| Tool | Use it when |
|------|-------------|
| `print()` | Quick, throw-away check. Remove it afterwards. |
| `logging` | The information is useful later, and in production. Control it with levels. |
| Breakpoint | You want to explore state interactively. |
| Expression / hit count | The loop is too long to step through. |
| Logpoint | You want a print without editing the code. |
| Wait for breakpoint | You want to stop in a shared function, only for one specific caller or iteration. |
| debugpy attach | The code runs somewhere else: a container, a server, or a remote host. |
