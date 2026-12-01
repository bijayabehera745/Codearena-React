"""
Local seed verifier (no Docker; uses system python/g++/javac).

For each curated problem:
  1. validate the signature against the engine's supported types
  2. PYTHON: run the reference solution on every test input; its output must equal
     the asserted `output` (canonical JSON). This proves the reference is correct
     and generates the expected outputs the live judge will grade against.
  3. C++ / JAVA: compile the driver generated for the signature (with the language
     stub as the Solution) — proves the codegen is valid for this problem in every
     language the platform accepts.

A problem is ADMITTED only if all three pass. Others are reported for `needs_review`.
Mirrors the eventual sandbox harness (judge/verify.py); kept local so the seed can
be validated without a running judge.
"""
import json, os, subprocess, sys, tempfile, shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from judge import signatures as S
from seed.seed_batch2 import PROBLEMS


def run(cmd, stdin="", cwd=None):
    p = subprocess.run(cmd, input=stdin, capture_output=True, text=True, cwd=cwd, timeout=30)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def verify_one(prob, tmp):
    slug = prob["slug"]
    sig = prob["signature"]
    S.validate(sig)  # raises on unsupported type

    # ── Python reference: run + check outputs ──
    py_src = S.driver_python(sig, prob["reference"])
    py_path = os.path.join(tmp, f"{slug}.py")
    open(py_path, "w", encoding="utf-8").write(py_src)
    for t in prob["tests"]:
        rc, out, err = run([sys.executable, py_path], S.encode_stdin(t["input"]))
        if rc != 0:
            return False, f"python runtime error on {t['input']}: {err[:160]}"
        want = json.dumps(t["output"], separators=(",", ":"))
        if S.canonical(out) != S.canonical(want):
            return False, f"python output mismatch in={t['input']} want={want} got={out!r}"

    # ── C++ driver compiles (stub Solution) ──
    cpp_src = S.driver_cpp(sig, S.stub(sig, "cpp"))
    cpp_path = os.path.join(tmp, f"{slug}.cpp")
    open(cpp_path, "w", encoding="utf-8").write(cpp_src)
    rc, _, err = run(["g++", "-std=c++17", "-O2", cpp_path, "-o", os.path.join(tmp, f"{slug}.exe")])
    if rc != 0:
        return False, f"c++ driver compile failed: {err[:200]}"

    # ── Java driver compiles (stub Solution) ──
    jdir = os.path.join(tmp, f"java_{slug}")
    os.makedirs(jdir, exist_ok=True)
    java_src = S.driver_java(sig, S.stub(sig, "java"))
    open(os.path.join(jdir, "Main.java"), "w", encoding="utf-8").write(java_src)
    rc, _, err = run(["javac", os.path.join(jdir, "Main.java")])
    if rc != 0:
        return False, f"java driver compile failed: {err[:200]}"

    return True, f"{len(prob['tests'])} tests OK; c++/java drivers compile"


def main():
    tmp = tempfile.mkdtemp()
    admitted, review = [], []
    print(f"{'slug':<36}{'result':<10}detail")
    print("-" * 100)
    for prob in PROBLEMS:
        try:
            ok, detail = verify_one(prob, tmp)
        except Exception as e:
            ok, detail = False, f"{type(e).__name__}: {e}"
        (admitted if ok else review).append(prob["slug"])
        print(f"{prob['slug']:<36}{'ADMIT' if ok else 'REVIEW':<10}{detail[:60]}")
    print("-" * 100)
    print(f"admitted={len(admitted)}  needs_review={len(review)}  total={len(PROBLEMS)}")
    if review:
        print("needs_review:", review)
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if review else 0)


if __name__ == "__main__":
    main()
