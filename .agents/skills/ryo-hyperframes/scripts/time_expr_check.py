#!/usr/bin/env python3
"""HyperFrames の時刻式パーサー兼スキャナ。

build.py が置換する `{{line-id}}` / `{{line-id.end}}` / `{{@dur}}` を含む時刻式は、
足し算・引き算だけでなく、かっこ・掛け算・割り算・単項 +/- を使ってよい。
このスクリプトは、その式を安全に評価するための参照実装と、HTML 中の式が
構文として解釈できるかを確かめる簡易チェックを提供する。

Usage:
  python3 time_expr_check.py videos/video04-vpc-network-basics/project/scenes-src/*.html
  python3 time_expr_check.py --selftest
Exit: 0 = すべて解釈できる、1 = 解釈できない式がある、2 = 引数エラー。読み取り専用。stdlib only。
"""
import ast
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\{\{[@\w.-]+\}\}")
TOKEN = re.compile(r"\{\{[@\w.-]+\}\}|\d+(?:\.\d+)?|\.\d+|[+\-*/()]|\s+|.", re.S)
ALLOWED = {"placeholder", "number", "operator", "space"}


def _token_kind(token):
    if PLACEHOLDER.fullmatch(token):
        return "placeholder"
    if re.fullmatch(r"\d+(?:\.\d+)?|\.\d+", token):
        return "number"
    if re.fullmatch(r"[+\-*/()]", token):
        return "operator"
    if token.isspace():
        return "space"
    return "other"


def _balance(expr):
    depth = 0
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
    return depth


def _trim_unmatched_close(expr):
    # fi("...", EXPR) のように書かれた式をスキャンすると、関数呼び出し側の閉じかっこが
    # 右端に1つ残ることがある。式そのものの対応するかっこは残し、余分なものだけを外す。
    while expr.endswith(")") and _balance(expr) < 0:
        expr = expr[:-1].rstrip()
    return expr


def scan_time_exprs(text):
    """text から placeholder を含む数値四則式を見つけ、(start, end, expr) を返す。

    スキャン対象は数字・演算子・かっこ・空白・placeholder だけが連続している範囲。
    関数名・カンマ・セミコロン・文字列などは境界になる。戻り値の式は構文チェック済みとは
    限らないので、評価前に eval_time_expr または validate_text で確かめる。
    """
    tokens = []
    for m in TOKEN.finditer(text):
        tokens.append((m.group(0), _token_kind(m.group(0)), m.start(), m.end()))

    runs = []
    cur = []
    for token in tokens:
        if token[1] in ALLOWED:
            cur.append(token)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)

    out = []
    for run in runs:
        if not any(t[1] == "placeholder" for t in run):
            continue
        while run and run[0][1] == "space":
            run = run[1:]
        while run and run[-1][1] == "space":
            run = run[:-1]
        if not run:
            continue
        start, end = run[0][2], run[-1][3]
        expr = _trim_unmatched_close(text[start:end])
        end = start + len(expr)
        out.append((start, end, expr))
    return out


def _validate_node(node):
    if isinstance(node, ast.Expression):
        _validate_node(node.body)
        return
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
        _validate_node(node.left)
        _validate_node(node.right)
        return
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        _validate_node(node.operand)
        return
    raise ValueError(f"unsupported syntax: {ast.dump(node, include_attributes=False)}")


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        return float(node.value)
    if isinstance(node, ast.BinOp):
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        return left / right
    if isinstance(node, ast.UnaryOp):
        value = _eval_node(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    raise ValueError(f"unsupported syntax: {ast.dump(node, include_attributes=False)}")


def _check_placeholder_adjacency(expr):
    matches = list(PLACEHOLDER.finditer(expr))
    for left, right in zip(matches, matches[1:]):
        if right.start() == left.end():
            raise ValueError(f"missing operator between {left.group(0)} and {right.group(0)}")
    for match in matches:
        key = match.group(0)
        before = expr[match.start() - 1] if match.start() else ""
        after = expr[match.end()] if match.end() < len(expr) else ""
        if before.isdigit() or before == ".":
            raise ValueError(f"missing operator before {key}")
        if after.isdigit() or after == ".":
            raise ValueError(f"missing operator after {key}")


def _parse_time_expr(expr, numeric):
    try:
        tree = ast.parse(numeric, mode="eval")
        _validate_node(tree)
        return tree
    except (SyntaxError, ValueError) as e:
        raise ValueError(f"invalid time expression {expr!r}: {e}") from e


def validate_time_expr(expr):
    """placeholder 込みの時刻式が、許可する四則演算の構文になっているかだけを確かめる。

    ここでは数値計算を行わない。dummy 値では分母が 0 になることがあり、実際の音声尺では
    問題ない式まで落ちるため。演算子の書き忘れ（`{{cue}}0.5` など）はプレースホルダーと
    数字の直接接続として検出する。
    """
    _check_placeholder_adjacency(expr)
    _parse_time_expr(expr, PLACEHOLDER.sub("1", expr))


def _identifier_char(ch):
    return ch.isalpha() or ch in "_$"


def _continues_dynamic_value(text, start, end):
    i = start - 1
    while i >= 0 and text[i].isspace():
        i -= 1
    if i >= 0 and _identifier_char(text[i]):
        return True
    i = end
    while i < len(text) and text[i].isspace():
        i += 1
    return i < len(text) and _identifier_char(text[i])


def eval_time_expr(expr, values):
    """placeholder 込みの時刻式を評価する。values は cue 名（`q01-01` など）から秒への dict。

    対応する構文は数値、placeholder、`+` `-` `*` `/`、かっこ、単項 `+` `-` だけ。
    Python/JS の eval は使わず、AST を許可リストで評価する。
    """
    missing = []

    def replace(match):
        key = match.group(0)[2:-2]
        if key not in values:
            missing.append(key)
            return "0"
        return format(float(values[key]), ".12g")

    _check_placeholder_adjacency(expr)
    numeric = PLACEHOLDER.sub(replace, expr)
    if missing:
        raise ValueError(f"unknown cue(s): {', '.join(sorted(set(missing)))}")
    tree = _parse_time_expr(expr, numeric)
    try:
        return float(_eval_node(tree))
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError(f"invalid time expression {expr!r}: {e}") from e


def validate_text(text):
    """text 中の placeholder を含む式を構文チェックし、(expr, error) の一覧を返す。"""
    bad = []
    for start, end, expr in scan_time_exprs(text):
        try:
            _check_placeholder_adjacency(expr)
        except ValueError as e:
            bad.append((expr, str(e)))
            continue
        try:
            validate_time_expr(expr)
        except ValueError as e:
            # `{{cue}} + 2.2 + i * 0.55` のように JS のループ変数を含む式は、変数名が
            # スキャン境界になるため部分式に見える。完成した HTML では有効なので構文エラーにしない。
            if not _continues_dynamic_value(text, start, end):
                bad.append((expr, str(e)))
    return bad


def _selftest():
    values = {"p02-06": 10.0, "p02-06.end": 14.0, "q01d1-02": 4.688, "q01d1-02.end": 14.544}
    cases = [
        ("{{p02-06}}+0.3", 10.3),
        ("({{p02-06}}+0.3)+-1.20", 9.1),
        ("{{q01d1-02}} + ({{q01d1-02.end}} - {{q01d1-02}}) * 0.18", 6.46208),
        ("(({{p02-06}}+0.15) + (({{p02-06.end}}+0.3) - ({{p02-06}}+0.15)) * 0.500)", 12.225),
    ]
    bad = []
    for expr, want in cases:
        got = eval_time_expr(expr, values)
        if abs(got - want) > 0.0001:
            bad.append(f"{expr}: got {got}, want {want}")
    scanned = scan_time_exprs('fi("#x", {{p02-06}}+0.3); tl.to("#y", {}, ({{p02-06}}+0.3)+-1.20);')
    if len(scanned) != 2 or any(validate_text(text) for _s, _e, text in scanned):
        bad.append(f"scan_time_exprs did not scan the call-site expressions cleanly: {scanned!r}")
    loop_src = 'x.forEach((p, i) => { const st = {{p02-06}} + 2.2 + i * 0.55; });'
    if validate_text(loop_src):
        bad.append(f"loop-variable expression was falsely rejected: {validate_text(loop_src)!r}")
    for expr in ("{{p02-06}}0.5", "0.5{{p02-06}}", "{{p02-06}}{{p02-06.end}}"):
        try:
            validate_time_expr(expr)
            bad.append(f"missing operator was accepted: {expr}")
        except ValueError:
            pass
    loop_missing_op = 'x.forEach((p, i) => { const st = {{p02-06}}0.5 + i * 0.55; });'
    if not validate_text(loop_missing_op):
        bad.append("missing operator before a loop variable was not reported")
    try:
        validate_time_expr("1/({{p02-06}} - {{p02-06}})")
    except ValueError as e:
        bad.append(f"syntax validation evaluated a dummy zero denominator: {e}")
    if bad:
        print("time_expr_check selftest: NG")
        print("\n".join(bad))
        return 1
    print("time_expr_check selftest: OK")
    return 0


def main(argv):
    if argv == ["--selftest"]:
        return _selftest()
    if not argv:
        print("usage: time_expr_check.py <html-or-dir> [...] | --selftest", file=sys.stderr)
        return 2
    files = []
    for name in argv:
        p = Path(name)
        if p.is_dir():
            files.extend(sorted(p.glob("*.html")))
        elif p.is_file():
            files.append(p)
        else:
            print(f"time_expr_check: not found: {p}", file=sys.stderr)
            return 2
    count, bad = 0, []
    for f in files:
        text = f.read_text(encoding="utf-8")
        count += len(scan_time_exprs(text))
        for expr, error in validate_text(text):
            bad.append((f, expr, error))
    for f, expr, error in bad:
        print(f"ERROR time_expr {f}: {error} :: {expr}")
    print(f"time_expr_check: {len(bad)} error(s), {count} expression(s) in {len(files)} file(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
