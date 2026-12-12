"""Analisis de sensibilidad del formato de edicion (respuesta a la revision B-M2).

Reinterpreta las salidas crudas con un analizador tolerante que acepta, ademas
del formato pedido, la variante que produce Llama-3.1-8B: el marcador de cierre
">>>>>>> REPLACE" usado como separador entre el fragmento original y el
sustituto (y la variante "<<< A >>> === B >>>"). E2 se evalua fuera de linea
contra el archivo incluido en el prompt (contexto oraculo), sin git apply ni
harness: mide si las ediciones encajan en el archivo, no si reparan el issue.

Uso: python sensitivity_format.py ../resultados/generacion/<modelo>_<split>.jsonl [ids.txt]
"""
import json
import re
import sys
from collections import Counter

import convert

MARK = re.compile(r"^[ \t]*(<{5,9}|={5,9}|>{5,9})[ \t]*(?:SEARCH|REPLACE)?[ \t]*$")


def parse_tolerant(text, default_path, truncated=False):
    """Si la salida se corto por el limite de tokens, el ultimo bloque sin cierre se descarta."""
    lines = (text or "").splitlines(keepends=True)
    blocks, i, n = [], 0, len(lines)
    while i < n:
        m = MARK.match(lines[i])
        if not (m and m.group(1).startswith("<")):
            i += 1
            continue
        path = default_path
        j = i - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        if j >= 0 and not MARK.match(lines[j]) and "/" in lines[j] and " " not in lines[j].strip():
            path = lines[j].strip().strip("`")
        # fragmento original: hasta el primer separador (=== o >>>)
        k = i + 1
        while k < n and not MARK.match(lines[k]):
            k += 1
        if k >= n:
            break
        search = "".join(lines[i + 1:k])
        sep = MARK.match(lines[k]).group(1)
        if sep.startswith("<"):
            i = k
            continue
        k += 1
        # variante "<<< A >>> === B >>>": saltar un === inmediato
        if sep.startswith(">") and k < n and MARK.match(lines[k]) and MARK.match(lines[k]).group(1).startswith("="):
            k += 1
        e = k
        while e < n and not MARK.match(lines[e]):
            e += 1
        rep_lines = lines[k:e]
        # si el siguiente bloque empieza con una linea de ruta, no es parte del sustituto
        if e < n and MARK.match(lines[e]).group(1).startswith("<"):
            while rep_lines and not rep_lines[-1].strip():
                rep_lines.pop()
            if rep_lines and "/" in rep_lines[-1] and " " not in rep_lines[-1].strip():
                rep_lines.pop()
        if e >= n and truncated:
            break
        blocks.append((path, search, "".join(rep_lines)))
        i = e if (e < n and MARK.match(lines[e]).group(1).startswith("<")) else e + 1
    return blocks


def file_from_prompt(prompt, path):
    m = re.search(r'<file path="' + re.escape(path) + r'">\n(.*?)</file>', prompt, re.S)
    return m.group(1) if m else None


def evaluate(row, tolerant):
    raw, path = row["raw_output"] or "", row["path"]
    content = file_from_prompt(row["prompt"], path)
    if tolerant:
        orig = convert.parse_blocks
        trunc = row.get("finish_reason") == "length"
        convert.parse_blocks = lambda t, p: parse_tolerant(t, p, trunc)
        try:
            res = convert.to_diff(raw, path, content or "", finish_reason=row.get("finish_reason"))
        finally:
            convert.parse_blocks = orig
    else:
        res = convert.to_diff(raw, path, content or "", finish_reason=row.get("finish_reason"))
    return res


def main():
    rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
    if len(sys.argv) > 2:
        keep = {l.strip() for l in open(sys.argv[2], encoding="utf-8") if l.strip()}
        rows = [r for r in rows if r["instance_id"] in keep]
    for mode in (False, True):
        e1 = e2 = 0
        causes = Counter()
        for r in rows:
            res = evaluate(r, mode)
            e1 += res["e1"]
            e2 += res["e2"]
            causes[res["cause"] or "ok"] += 1
        name = "tolerante" if mode else "estricto"
        print(f"{name:10s} n={len(rows)} E1={e1} E2={e2} causas={dict(causes)}")


if __name__ == "__main__":
    main()
