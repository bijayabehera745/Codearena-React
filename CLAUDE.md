# Ponytail Anti-Bloat Protocol

Before writing any code, evaluate this sequence and stop at the first passing rung:
1. **Delete:** Does this even need to exist? (Skip speculative code).
2. **Reuse:** Does an existing helper/utility in the repo cover this?
3. **Stdlib / Native:** Can standard libraries or platform features solve it?
4. **Dependency:** Is an existing package already manifest-installed for this?
5. **One-Line:** Can it be written cleanly in a single line?
6. **Minimal:** Write the absolute minimum code that works.

## Prohibitions & Rules
- **No unrequested abstractions:** No single-implementation interfaces, abstract base classes, or redundant wrappers.
- **Dependency minimalism:** Do not add external packages for logic that can be written in under 20 lines.
- **Output format:** Deliver the code immediately, followed only by a 1-sentence note of what was skipped or simplified.

