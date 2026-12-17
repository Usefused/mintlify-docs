Use [`@task`](#task) for local jobs or [`@durable.task`](/harnest/reference/api/durable#task) for replay. Call [`.defer()`](#taskcallable-defer) to queue work. Direct calls run inline. See [queue and wait examples](/harnest/build/queued-tasks#decide-whether-to-wait).

## Task parameters

| Parameter | Contract |
|---|---|
| `task(function)` | Supports bare `@task` and configured `@task(...)`. The decorated function must have a docstring. |
| `queue="default"` | 1–64 characters. Starts with an ASCII letter; remaining characters may include ASCII letters, digits, `.`, `_`, `~`, and `-`. Set on the decorator, not on `.defer()`. |
| `max_retries=3` | Integer from 0 to 100. Set on the decorator. |
| `defer(*args, **kwargs)` | Bound against the task's original signature and serialized as strict JSON. Positional-only parameters and `*args` are unsupported in the decorated task. |
| `idempotency_key=None` | Optional nonblank text of at most 512 characters. Durable tools derive a replay-stable key when omitted. |
| `schedule_in=None` | Optional finite, non-negative delay in seconds. |

The names `idempotency_key` and `schedule_in` are options on `.defer()`; avoid using them as task input names. Arguments and results must be strict JSON values: no credentials, arbitrary Python objects, non-string object keys, or non-finite numbers. Workers may retry, so task side effects must be idempotent.

## Handle behavior

| Member | Contract |
|---|---|
| `id` | Opaque queue job identifier. |
| `task_name` | Compiler-owned registered task name. |
| `await status()` | Returns the owning runtime's job state. |
| `await cancel()` | Returns whether cancellation succeeded. |
| `await result()` | Returns the JSON-safe completed result. Unfinished work requires an async `@durable.tool` to wait for the result. |

Handles belong to the compiled runtime that returned them. There is no public handle reconstruction or job-listing API. Calling `.defer()` without an active compiled runtime raises `TaskUnavailableError`; calling the decorated function directly does not require queue storage.

[Execution controls](/harnest/runtime/task-storage#control-task-execution) apply locally by default. For shared concurrency, rate limits or priority, use `@durable.task` with a tier 3 provider.
