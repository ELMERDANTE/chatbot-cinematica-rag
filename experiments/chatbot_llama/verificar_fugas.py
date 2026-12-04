"""Verificación automática del sprint «chatbot con Llama».

Comprueba que:
  1. los registros de la corrida principal contienen solo preguntas de validación;
  2. la evaluación final no se usó;
  3. no se publica ningún texto protegido (enunciados o respuestas de preguntas no publicables) fuera de privado/;
  4. la expansión del buscador usó solo preguntas de desarrollo con Jaccard ≤ 0,45 frente a todo lo demás;
  5. ningún archivo publicable contiene una clave de API.

Uso: python experiments/chatbot_llama/verificar_fugas.py [--simulado] [--plantilla v0.3] → resultados/verificacion_fugas.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
from rag.expansion import jaccard, palabras_jaccard  # noqa: E402

SIM = "_simulado" if "--simulado" in sys.argv else ""
PLANTILLA = sys.argv[sys.argv.index("--plantilla") + 1] if "--plantilla" in sys.argv else "v0.3"


def normalizar(t: str) -> str:
    """Solo palabras, en minúsculas (así no importan saltos de línea ni signos)."""
    return " ".join(re.findall(r"\w+", t.lower()))


def cadenas(f: Path) -> str:
    """Texto de un archivo; en JSON/JSONL, todas sus cadenas ya decodificadas (sin escapes \\n)."""
    texto = f.read_text(encoding="utf-8", errors="ignore")
    if f.suffix not in (".json", ".jsonl"):
        return texto
    salida = []

    def rec(x):
        if isinstance(x, str): salida.append(x)
        elif isinstance(x, dict): [rec(v) for v in x.values()]
        elif isinstance(x, list): [rec(v) for v in x]
    for l in ([texto] if f.suffix == ".json" else texto.splitlines()):
        if l.strip():
            rec(json.loads(l))
    return "\n".join(salida)


def main() -> None:
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    ruta = privada if privada.exists() else RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    bat = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    R = DIR / f"resultados{SIM}" / PLANTILLA
    res = {"bateria_usada": "completa (privada)" if ruta == privada else "pública"}
    part = bat.set_index("id").particion
    logs = [json.loads(l) for f in (DIR / f"runs{SIM}" / PLANTILLA).glob("*/log.jsonl") for l in open(f, encoding="utf-8")]
    cuenta = pd.Series([part[x["consulta_id"]] for x in logs]).value_counts().to_dict()
    res["1_logs_solo_validacion"] = dict(consultas_por_particion=cuenta, ok=set(cuenta) == {"validacion"})
    resumen = json.load(open(R / "resumen.json", encoding="utf-8"))
    res["2_evaluacion_final_intacta"] = dict(ok=not resumen["evaluacion_final_usada"] and "evaluacion_final" not in cuenta)

    # 3. Textos protegidos: se buscan frases de 8 palabras de cada enunciado no publicable en todo lo publicable
    pub = pd.DataFrame([json.loads(l) for l in open(RAIZ / "data/bateria/bateria_v4_publica.jsonl", encoding="utf-8")])
    no_pub = set(pub[~(pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne(""))].id)
    protegidos = [t for i, t in zip(bat.id, bat.enunciado) if i in no_pub and isinstance(t, str) and t]
    publicables = [f for f in DIR.rglob("*") if f.is_file() and not any(p.startswith("privado") for p in f.parts) and f.suffix in (".jsonl", ".json", ".csv", ".yaml", ".md")]
    crudo = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in publicables)
    texto_pub = normalizar("\n".join(cadenas(f) for f in publicables))
    # Se descartan frases genéricas que también aparecen en preguntas publicables («Indique verdadero (V) o falso (F)…»)
    textos_publicables = normalizar("\n".join(pub[~pub.id.isin(no_pub)].enunciado.fillna("")))
    hallados = 0
    for t in protegidos:
        p = normalizar(t).split()
        frases = [" ".join(p[i:i + 8]) for i in range(0, max(1, len(p) - 7), 4)] if len(p) >= 8 else [" ".join(p)]
        hallados += any(fr in texto_pub and fr not in textos_publicables for fr in frases)
    sin_texto = sum(1 for x in logs if x["consulta_id"] in no_pub and (x["consulta_texto"] or x["respuesta_json"].get("mensaje_estudiante")))
    res["3_textos_protegidos_fuera_de_privado"] = dict(enunciados_protegidos_revisados=len(protegidos), hallados=hallados,
                                                       logs_con_texto_no_publicable=sin_texto, ok=hallados == 0 and sin_texto == 0)

    usados = resumen["expansion_ids"]
    particiones = pd.Series([part[i] for i in usados]).value_counts().to_dict()
    otras = [palabras_jaccard(t) for t in bat[(bat.particion != "desarrollo") & bat.enunciado.fillna("").ne("")].enunciado]
    texto = bat.set_index("id").enunciado
    verificables = [i for i in usados if isinstance(texto[i], str) and texto[i]]
    jmax = max((max(jaccard(palabras_jaccard(texto[i]), o) for o in otras) for i in verificables), default=0.0)
    res["4_expansion_solo_desarrollo_y_filtrada"] = dict(preguntas_usadas=len(usados), particiones=particiones,
                                                         jaccard_max_vs_no_desarrollo=round(jmax, 3),
                                                         ok=set(particiones) == {"desarrollo"} and jmax <= 0.45)
    claves = re.findall(r"sk-or-[A-Za-z0-9_-]{10,}|sk-[A-Za-z0-9]{20,}", crudo)
    res["5_sin_claves_de_api"] = dict(archivos_revisados=len(publicables), encontradas=len(claves), ok=not claves)
    res["todo_ok"] = all(v["ok"] for v in res.values() if isinstance(v, dict))
    (R / "verificacion_fugas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
