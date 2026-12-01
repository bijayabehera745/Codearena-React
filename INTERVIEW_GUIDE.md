# CodeArena interview guide

## Explain it in one minute

“CodeArena is a coding-practice platform. A learner opens a problem, edits a Python, C++ or Java method, runs examples, and submits an answer for grading. Django stores the submission and queues its ID. A Celery worker generates a language-specific driver, executes it in Docker and writes the verdict to PostgreSQL. The browser polls for that result. One of the hardest problems was deciding what a correct answer means. We found legacy fixtures where the inputs could never produce the claimed answer, so the project introduced typed signatures, curated test cases and executable reference solutions.”

Use “I” for work you personally did. The saved Claude session documents assisted implementation. Git identifies several earlier deployment fixes. This guide uses “design trade-off” for engineering reasoning inferred from the implementation and “recorded decision” for choices captured in the project history. For what actually passed on the reviewed checkout, read the [release audit](PRODUCTION_AUDIT.md).

## Follow one real submission

Use **Two Sum** throughout an interview. One example is enough to explain the schema, API, queue, generated code, runtime isolation and a genuine grading bug.

1. React Router opens `/problems/two-sum`. The detail API supplies Markdown, public examples, the signature and a starter method for each language. Numeric links also work for older rows. Monaco holds the current editor contents in React state.
2. The signature names `twoSum`, declares `nums: int[]` and `target: int`, and specifies an `int[]` result. For the first sample, the driver receives two lines of standard input.

   ```text
   [2,7,11,15]
   9
   ```

3. The authenticated browser sends `POST /api/submissions/` with the problem ID, language and code. The server takes the owner from the JWT, saves a row with status `P`, and calls `evaluate_submission.delay(id)`. The normal response is HTTP 201. The client has a durable submission ID before grading finishes.
4. The worker loads the submission, problem and cases. For a signature problem it combines the user's `Solution` class with generated code that reads each argument, calls the named method and serializes its return value. It prepares one sandbox and compiles C++ or Java once. Each case runs a new process inside that same sandbox. Python uses the interpreter.
5. The worker stops on the first failure. It saves the verdict, maximum case wall time and diagnostic detail. The workspace polls about every 1.5 seconds. For Two Sum the reference returns `[0,1]`. The statement also accepts `[1,0]`, which exposed a gap in the original comparator. This problem now declares an unordered integer-array result comparison.

```mermaid
sequenceDiagram
    actor Learner
    participant UI as React workspace
    participant API as Django REST API
    participant DB as PostgreSQL
    participant Q as Redis
    participant W as Celery worker
    participant D as Docker sandbox
    Learner->>UI: Submit solution
    UI->>API: POST submission with JWT
    API->>DB: Insert pending submission
    API->>Q: Publish submission ID
    API-->>UI: 201 with submission ID
    Q->>W: Deliver job
    W->>DB: Read code, signature and cases
    W->>D: Prepare, compile once, execute cases
    D-->>W: Output and exit status
    W->>DB: Save verdict and timing
    UI->>API: Poll status
    API->>DB: Read verdict
    API-->>UI: Result
```

Read the three handoff points in [the workspace](frontend/src/components/WorkspacePage.jsx), [the API](judge/views.py) and [the worker](judge/tasks.py).

## Reconstruct the database on a whiteboard

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER ||--o{ SUBMISSION : makes
    PROBLEM ||--o{ SUBMISSION : receives
    PROBLEM ||--o{ TEST_CASE : has
    PROBLEM ||--o{ REFERENCE_SOLUTION : has
```

| Entity | What one row means | Constraint or design consequence |
| --- | --- | --- |
| Django User | Identity, password hash and account attributes | Unique username. Django verifies passwords. A profile can be created on registration or on first access for an older account. |
| UserProfile | One user's remaining AI hints, default 5 | One-to-one with User. Celery Beat schedules a daily reset at midnight UTC. |
| Problem | Statement, difficulty, resource limits, templates, tags, imported stats and judge configuration | Unique nullable slug preserves older numeric links. Nullable signature selects the judge path. Verification status and reason record catalog quality. Default limits are 1 second and 256 MB. |
| TestCases | One input and expected output belonging to a problem | Foreign key permits many cases. Inputs and outputs are text. Signature inputs contain one JSON value per parameter. Sample and hidden are separate booleans. The seed loader sets them as opposites. |
| ReferenceSolution | A known implementation for one problem and language | Unique pair of problem and language. The seeded canonical solutions are Python. Editor templates contain stubs. |
| Submission | One user's code, language, problem, status, timing and optional diagnostic JSON | Many attempts can link the same user and problem. Default ordering is newest first. Accepted submissions determine solved status. Current relationships cascade on deletion, and submissions reference the current problem definition. |

**Why relational tables plus JSON?** Users, attempts, cases and references need ownership and joins. JSON fits a variable-length parameter list and the language-to-template mapping. The trade-off is that the database does little to validate the inner signature structure. Companies and topics also use JSON. The company filter uses PostgreSQL containment, while title search uses a case-insensitive substring. Indexed columns include title, slug and verification status. A title index alone does not establish that every substring search is fast. Check query plans and timings before claiming a speedup.

**How did the schema evolve?** Migration 0001 introduced the problem, submission and case tables. 0002 added profiles. 0003 added input types and changed the submission default to `P`. 0004–0005 evolved the starter template into a language map. 0006–0008 extended catalog metadata and input formats. 0009 added signatures, slugs, review status, sample labels and references. 0010 added verdict details. 0011 added a quota date and an infrastructure-error verdict. During the upgrade rehearsal the old Two Sum stayed at ID 1 and the verified copy acquired a separate ID and slug. This preserves existing submission history and makes the catalog's publication policy important. [Models](judge/models.py) · [Migrations](judge/migrations)

## Explain each user-facing feature

| Operation | API contract | Where the result lives |
| --- | --- | --- |
| Browse, search, filter | Public `GET /api/problems/`. Page size defaults to 25. Search, difficulty, company and verified filtering are server-side. Production publishes verified signature problems. Development can also expose unverified legacy rows. IntersectionObserver loads more pages. | Database results and React list state |
| Open workspace | Public `GET /api/problems/{id}/` or `/api/problems/slug/{slug}/` | Detail serializer sends templates, signature and sample cases |
| Register, sign in, restore | `/api/auth/register/`, `login/`, `refresh/`, `me/`, `logout/` | Access token in memory, refresh token in local storage, outstanding and blacklisted refresh tokens in the database |
| Run an experiment | Authenticated `POST /api/run/` with optional raw stdin, then authenticated `GET /api/run/{task_id}/` | Celery result backend in Redis. Samples or custom input, no submission or effect on solved count. The client authenticates every poll. A signed token binds the Redis task ID to its owner and expires after one hour. |
| Submit for grading | Authenticated `POST /api/submissions/`, then `GET /api/submissions/{id}/status/` | Durable database verdict. Only the owner can read a verdict. Hidden-case diagnostics retain the case number and total. The API also redacts older verdicts that lack a sample visibility marker. |
| View history and progress | Authenticated `GET /api/submissions/` and `GET /api/me/solved/` | Server filters history by user. The API also applies the optional problem filter. Accepted problems count once. Other previously submitted problems are attempted. |
| Ask for a hint | Authenticated `POST /api/ai-review/` | Server sends the problem statement, code and error context to Gemini. It reserves allowance atomically, refunds on provider failure in the same quota day, and returns the hint and remaining allowance on success. The deterministic judge decides verdicts. |

The frontend has two page routes, the catalog and the problem workspace. The admin is Django's separate site. Acceptance rate, likes, dislikes, company tags and premium labels are stored metadata. There is no implemented purchase flow, vote-backed ranking or live acceptance-rate aggregation in these routes. [Routes](judge/urls.py) · [Serializers](judge/serializers.py) · [React routes](frontend/src/App.jsx) · [Auth context](frontend/src/context/AuthContext.jsx)

## Defend the stack choices

| Choice | What it buys this implementation | Cost and follow-up question |
| --- | --- | --- |
| React, Vite, Monaco and Markdown | A static SPA with an interactive editor, problem navigation, formatted statements and immediate run/submit feedback | Browser code must synchronize credentials, editor state, filters and in-flight polls. Bundling the SPA and loading editor assets are separate checks. |
| Django and Django REST Framework | ORM, migrations, password handling, administration, serializers, permissions and pagination in one backend | Synchronous web workers have limited request capacity. Queuing the judge keeps long grading jobs off the request path. The AI endpoint still waits on a provider. |
| PostgreSQL | Durable attempt history, foreign keys and JSON containment for company filters | SQLite covers many local tests, but exercises different SQL capabilities. Run database-specific checks on PostgreSQL. |
| Celery and Redis | A quick HTTP response while workers run compilers. Redis serves as broker and stores ad-hoc Run results. Workers can scale independently of web processes. | A successful database insert and publication to Redis are separate operations. Recovery and idempotency need explicit design. |
| Docker per signature submission | Shared language images, repeatable toolchains and resource controls around submitted code. The worker reuses compiled artifacts across cases. | Startup and compilation cost latency. A socket-enabled worker is highly privileged. Competing jobs share host capacity and failures need cleanup. |
| Caddy, Gunicorn and WhiteNoise | Caddy terminates TLS and serves the SPA. Gunicorn hosts Django. WhiteNoise serves collected Django static assets, including admin CSS. | Client-side routes need the SPA fallback. Host, proxy headers and CSRF origin configuration must agree. |
| JWT access and rotating refresh tokens | The API verifies bearer tokens across separate requests. Shorter-lived access and revocable refresh tokens limit the lifetime of credentials. | Clients must save each replacement token and coordinate simultaneous refreshes. Local storage is readable by same-origin JavaScript. |
| Gemini hints | Learners can request a natural-language explanation without running a model on the judge | Adds latency, cost, quota accounting and an external data flow. Provider failure should leave ordinary judging available. |

The prior session and roadmap explicitly record the curated-catalog choice, typed-signature redesign, JSON input convention and reversible quarantine. The deployment notes explicitly tie the VM choice to the worker's need for a Docker daemon. The other benefits above are explanations of trade-offs. There is no recorded head-to-head benchmark of frameworks or cloud providers. [Roadmap](ROADMAP.md) · [Deployment design](DEPLOYMENT.md)

## Explain the hardest engineering decisions

**Why replace the legacy wrapper?** A label such as `array_int` loses the number and meaning of arguments. The legacy Add Two Numbers fixture supplies `2 4 3` and expects `7 0 8`; the second list is missing. No parser can recover that missing argument from the schema. The redesign declares each parameter and return type explicitly. A linked list is encoded as an array of values, and a tree uses a level-order array with JSON nulls. Older rows still use the legacy `Solution.solve` wrapper. [Fixture audit](audit_fixtures.py) · [Signature engine](judge/signatures.py)

**Why use a reference solution?** Passing a known solution helps catch contradictory expected outputs and broken drivers. The two local verifiers execute the Python reference on every curated input and compile the generated C++ and Java stubs. A stub compiling proves the generated program type-checks for that signature. The actual judge smoke test exercises program execution. All of those can pass while a different, valid solution gets a wrong verdict. Two Sum illustrates exactly that distinction. [Curated seeds](seed/catalog.py) · [Local verifier](seed/verify_local.py) · [Docker verifier](judge/verify.py)

**Why compile once?** With five cases the legacy C++ path can create five containers and invoke the compiler five times. The signature path builds once and executes five fresh processes inside one container. It reuses the binary and filesystem. An isolated process per case limits ordinary in-memory carryover, while files and background processes can still persist between cases. No measured speedup is recorded here.

**What does execution time measure?** The signature judge records the slowest observed case from immediately before calling the Docker case runner until it returns. It includes Docker exec and process overhead, excludes the initial compilation, and rounds to milliseconds. The per-case timeout is rounded up to a whole second. Legacy timing also includes container startup and, for compiled languages, compilation. Comparing those two paths as an algorithm benchmark would be misleading.

**What is the security boundary?** The API authenticates submissions. The signature worker starts a non-root sandbox with networking disabled, a memory limit, a one-CPU quota, a PID cap and a size-limited temporary filesystem. The trusted worker itself can control the Docker daemon and reads submission data from the database. The legacy path applies fewer controls. The stack also drops capabilities, mounts a read-only root, limits captured output and gives idle sandboxes a bounded lifetime. For a public system, isolate the worker from the web host, restrict its credentials, bound output and cleanup, and verify those controls on the deployment architecture. [Judge implementation](judge/tasks.py) · [Docker daemon security](https://docs.docker.com/engine/security/)

## Bug stories to rehearse

| Symptom | Diagnosis and response | Evidence and remaining limit |
| --- | --- | --- |
| Requests to the deployed host failed, then the browser or admin still failed | Host validation, browser CORS and CSRF checks are separate. Host configuration changed in `7e83821`, CORS in `76d527b`, and admin origin/proxy settings in `c441bac`. | Explain which layer rejects a request and why. The checkout configures an origin allowlist, trusted CSRF origins, secure cookies and proxy scheme handling. |
| Production startup/static setup needed correction | The Gunicorn dependency was added in `34e5d2b`, a static collection path in `37127b4`, and environment-based debug parsing in `d65e8be`. The current stack also uses WhiteNoise. | Separate the historical commits from today's packaging and live TLS checks. |
| A correct program could never satisfy a legacy fixture | The recorded review identified missing arguments and mismatched input categories. The team chose a curated core, explicit signatures, references and review status. | The production API now publishes 63 verified signature problems. We rehearsed the migration with all 1,825 legacy rows and retained them for historical references. |
| C++ and Java could represent string arrays as inputs but generated return code was incomplete | The prior session records adding string-array writers. The engine now has C++ and Java writers for that type. | Compile coverage and normal ASCII tests are distinct from full JSON escape support. |
| The Run button waited while an authenticated API client got an answer | The POST included the token but the browser poll returned 401. Both calls now use the authenticated helper, and the poll ID is bound to its owner. | A before-and-after browser exercise covers the editor and both sample results. |
| Login disappeared on the second page reload | Bootstrap discarded the replacement refresh token after the backend blacklisted its predecessor. Session restoration now persists the replacement and shares in-flight refreshes. | The browser acceptance check includes two consecutive reloads. |
| A correct reversed Two Sum pair failed | Canonical JSON preserves array order. Two Sum now declares an unordered integer-array comparator shared by Run and Submit. Ordered-output problems retain their existing comparator. | Tests cover reversed indices, duplicates, an incorrect size and a boolean posing as an integer. |
| Python users got a runtime error before entering their method | 49 of 63 editor templates referenced missing typing names. The reference solutions omitted annotations. The Python driver now provides the imports and a regression test loads all 63 real starter classes. | The Two Sum smoke test retains the editor signature and implements only its method body. |

## Answer the follow-up questions

1. **What happens if Redis goes down after Submit?** A known broker failure now marks the saved attempt as judge unavailable. A crash between insert and publish can still leave a pending row. The scheduled reconciliation expires pending rows older than 20 minutes. Retrying an HTTP request can create another attempt. A transactional outbox would save the submission and pending dispatch together. A retrying publisher and an idempotent worker would close the gap. `on_commit` helps order publication after a database transaction but cannot guarantee delivery.
2. **Why poll instead of using WebSockets?** The implemented flow needs one terminal result and can work through ordinary HTTP infrastructure. Polling scales with active waiters. At 1.5-second intervals, 150 simultaneous waiters generate about 100 status requests per second before retries. This is arithmetic, not a measured capacity. Backoff, server-sent events or WebSockets are options if measurements justify them.
3. **How would you scale?** Measure queue wait, compile time, per-case time and DB latency separately. Add worker capacity for sustained queue growth, with concurrency bounded by the host's CPU and memory. Tune the web or database tier when request latency or query plans point there. A CDN can serve static assets. More workers also expand the privileged execution footprint.
4. **How would you test grading?** Test generated drivers independently, seed admission against references and alternative valid outputs, then run actual compiled submissions through the broker and Docker. Include compile errors, runtime errors, timeouts and worker failure. Browser tests catch credential and polling bugs that a worker-only test cannot.
5. **What does Accepted prove?** The submitted code passed the stored cases using today's driver and comparator. It says little about untested inputs or asymptotic complexity. The review found 14 sample-only problems. The repaired catalog has 126 sample cases and 63 hidden cases across the 63 problems. Fresh edge cases and problem-specific validators increase confidence.
6. **How would you fix quota races?** Reserve allowance with a conditional atomic database update, and define how provider failures refund a reservation. Decide how to handle requests crossing the daily reset. That read-then-save race was present before the release fix. The current implementation reserves a hint with a conditional database update and uses the quota date to keep refunds and resets consistent.
7. **How would you preserve verdict integrity?** This release restricts attempts to creation and reading, binds status to the owner, and redacts hidden data before storage and serialization. For repeatable rejudging, associate the attempt with a version of the problem, tests, comparator and runtime image.
8. **How would you debug “Pending forever”?** Start with the submission ID and timestamp. Check row creation, publication, worker receipt, image availability, sandbox completion and final database write. The release records an infrastructure error for judge failures and reconciles stale jobs. A browser deadline alone cannot establish a program timeout.
9. **Why defer some Blind 75 problems?** One method call with typed inputs works for many algorithm questions. A stateful design problem such as a trie needs a constructor plus a sequence of operations and expected outputs. Some other deferred problems require unsupported nested types or multiple-answer validation. Each requires a change to the grading contract. [Deferred list](seed/seed_batch2.py)
10. **What would you measure after deployment?** Track API error rate and latency, queue depth and oldest job age, verdict distribution by language, sandbox cleanup, DB connection use, hint-provider errors and quota consumption. Run a known-good canary per language to distinguish a broken runtime from a wave of learner errors. The original Locust scenario sent an unauthenticated legacy submission. The updated scenario signs in, resolves the curated slug and checks for Accepted. Capacity claims require a sustained test with realistic users, data and hardware.
11. **What would you do differently?** “I would define the acceptance rule beside the input signature, design ownership and visibility into both polling contracts, and add a browser test for Run and session restoration. Those choices directly address defects that passed the original unit suite.”

12. **What does a status code mean?** P means queued or running. A means all recorded cases matched. WA means a completed output failed comparison. CE means the compile step failed. RE covers program failures, including Python exceptions. TLE is a case-level timeout. IE is infrastructure failure or an expired pending job. The time displayed in milliseconds is converted from seconds stored in the database. The current judge groups some killed-process exit codes with TLE, so separate memory-limit attribution would need more instrumentation.
13. **How do throttles differ from business quotas?** The Run and Submit creation endpoints share a 30-per-minute throttle. The hint endpoint also has a 15-per-hour request throttle. The five-hint daily allowance counts successful provider work, with failed reservations refunded. Production web processes share a Redis-backed Django cache for throttling. The database is the authority for the daily balance.
14. **How would you index the first slow query?** Start with the real SQL and an execution plan. For per-user history, evaluate a composite index on user, problem and descending submission timestamp. For company containment on a much larger catalog, evaluate a PostgreSQL GIN index on the JSON field. Each extra index adds storage and work on writes. The current schema relies on foreign keys and its existing field indexes.
15. **What changes when deploying to a real VM?** Caddy serves the compiled SPA and forwards API/admin/static requests to Gunicorn. Only the worker gets the Docker socket. Keep the SQL database and Redis private, verify resource limits on the chosen architecture, check public TLS and recover a backup into a disposable database. A green local stack exercises the application contract but cannot establish those host controls.

## Study in three passes

1. **Draw it from memory.** Draw the six application entities and trace Two Sum through the worker. Explain where the code, queue message, transient Run output and final verdict live.
2. **Practice diagnosis.** For one browser failure, one grading failure and one deployment failure, give the symptom, the observation that distinguishes causes, the repair and the regression test. Say which repairs are already in Git and which remain open.
3. **Defend trade-offs.** Explain why the worker needs isolation, what a reference solution proves, how a partial failure becomes a pending row, and what measurement would justify adding workers. Use the [audit](PRODUCTION_AUDIT.md) when quoting any test result or deployment claim.
