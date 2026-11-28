"""既知の補題とツールの出力が一致するかの回帰テスト（数十秒）。"""
from fe.finite import analyze, classify
from fe.numeric import rigidity_report, verify
from fe.problem import Problem, load_all

P = load_all()


def test_classify_shifted_power():
    p, pts = 7, list(range(7))
    quad = tuple((2 * pow(t - 3, 2, p) + 1) % p for t in pts)          # 2(t-3)^2 + 1
    inv = tuple((pow(t - 3, p - 2, p) + 5) % p for t in pts)           # 1/(t-3) + 5（t=3 では 5）
    assert classify(quad, pts, p) == "shifted-power(k=2)"
    assert classify(inv, pts, p) == "shifted-power(k=5)"


def test_rigidity_exactly_zero_column():
    # g ≡ 0 だと t² の列が厳密に 0 になる。丸め誤差を正規化して変形方向を落とすバグの回帰テスト
    prob = Problem(id="T-weighted", eq="f(x*y + g(x)) == x**2*f(y) + h(x)")
    sol = {"f": "2*t**2+3", "g": "0*t", "h": "3*(1-t**2)"}
    assert rigidity_report(prob, sol)["target_dim"] == 3   # 1, t, t²（b, t0, a の微分）


def test_finite_L001():
    r = analyze(P["P001"], 5)
    assert r["verdict"] == "rigid-affine"
    assert r["classes"] == {"constant": 5, "affine": 20}


def test_finite_L003_only_identity():
    r = analyze(P["P003"], 5)
    assert r["classes"] == {"constant": 1, "affine": 1}


def test_finite_sqrt_dependence_L004():
    # d/c = -1: p=5 では sqrt(-1) があるので解あり、p=7 ではなし
    assert analyze(P["P004b"], 5)["verdict"] == "rigid-affine"
    assert analyze(P["P004b"], 7)["verdict"] == "only-constant"


def test_finite_csp_matches_fast():
    a = analyze(P["P001"], 5, method="csp")
    b = analyze(P["P001"], 5, method="fast")
    assert a["classes"] == b["classes"]


def test_verify_codomain():
    v = verify(P["P005"], {"f": "log(t)", "g": "1+0*t", "h": "log(1+t)"})
    assert v["max_residual"] < 1e-9
    assert v["codomain_violation"]["f"] > 0.3 and not v["ok"]


def test_rigidity_dims():
    assert rigidity_report(P["P001"], {"f": "2*t+1", "g": "sin(t)", "h": "2*sin(t)+1-t"})["target_dim"] == 2
    assert rigidity_report(P["P003"], {"f": "t", "g": "t**2+1", "h": "t**2+1"})["target_dim"] == 0
    assert rigidity_report(P["P005"], {"f": "t", "g": "t", "h": "t"})["target_dim"] == 3


def test_build_site(tmp_path):
    # 補題一覧サイトが作れて、公開しない節（ツールの証拠・レビュー記録など）や問題 ID が漏れていないこと
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    subprocess.run([sys.executable, str(root / "scripts" / "build_site.py"), "--out", str(tmp_path)],
                   check=True, capture_output=True)
    pages = sorted((tmp_path / "p").glob("*.html"))
    assert (tmp_path / "index.html").exists() and {"K001.html", "L006.html"} <= {p.name for p in pages}
    for f in [tmp_path / "index.html", *pages]:
        t = f.read_text(encoding="utf-8")
        assert not any(w in t for w in ("ツールの証拠", "レビュー記録", "rigidity", "finite", "G-weighted")), f.name
