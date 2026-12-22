# -*- coding: utf-8 -*-
"""Caso dourado (PLANO-MELHORIAS-2026-12-21): congela a saída de analisar() para 4 entradas fixas (texto, CSV, JSONL, grafo).
Campos voláteis (datas, tempos, caminhos) são ignorados. Avisa se uma mudança alterar a saída sem querer.
Mudou de propósito? Regere: set DOURADO_REGERAR=1 e rode este teste (suba o JSON novo)."""
import hashlib, json, os, sys, tempfile, unittest
from pathlib import Path
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from fabrica import analisar  # noqa: E402

ARQ = os.path.join(AQUI, "dourado", "regras_v1.json")
VERSAO_PAYLOAD = 1
FIX = {"texto.txt": "Se chove então molha.\nSe esfria então congela.\ntexto livre",
       "tabela.csv": "a;b;rotulo\ntrue;false;true\nfalse;true;false\ntrue;true;true\nfalse;false;false\ntrue;true;true\nfalse;false;false\n",
       "reg.jsonl": '{"a":1,"b":"x"}\n{"a":2,"b":"y"}\n{"a":3,"b":"x"}\n',
       "grafo.json": json.dumps({"nodes": [{"id": "x"}, {"id": "y"}], "edges": [{"source": "x", "target": "y"}, {"source": "x", "target": "z"}]})}
VOLATEIS = {"criado", "criado_em", "data", "tempo", "duracao_ms", "segundos", "caminho", "arquivo", "timestamp", "gerado_em"}


def _limpa(o):
    if isinstance(o, dict):
        return {k: _limpa(v) for k, v in o.items() if k not in VOLATEIS}
    if isinstance(o, list):
        return [_limpa(v) for v in o]
    return o


def _casos():
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for nome, txt in FIX.items():
            p = Path(d) / nome
            p.write_bytes(txt.encode("utf-8"))   # bytes: mesmo conteúdo no Windows e no Linux (sem CRLF)
            out[nome] = hashlib.sha256(json.dumps(_limpa(analisar(p)), ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    return out


class TestDourado(unittest.TestCase):
    def test_saida_igual_ao_dourado(self):
        atual = _casos()
        if os.environ.get("DOURADO_REGERAR") == "1" or not os.path.exists(ARQ):
            os.makedirs(os.path.dirname(ARQ), exist_ok=True)
            with open(ARQ, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"versao_payload": VERSAO_PAYLOAD, "casos": atual}, f, indent=1, sort_keys=True)
            self.skipTest("dourado (re)gerado")
        with open(ARQ, encoding="utf-8") as f:
            dourado = json.load(f)
        self.assertEqual(dourado["versao_payload"], VERSAO_PAYLOAD)
        mudou = sorted(k for k in set(dourado["casos"]) | set(atual) if dourado["casos"].get(k) != atual.get(k))
        self.assertFalse(mudou, f"saída mudou em: {mudou}")


if __name__ == "__main__":
    unittest.main()
