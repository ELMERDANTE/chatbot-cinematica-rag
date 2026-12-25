"""Verificación automática del experimento «sin alternativas» (misma lógica que experiments/modelos_pequenos/verificar_fugas.py).

Comprueba que:
  1. los registros contienen solo preguntas de DESARROLLO (validación y evaluación final no se usan);
  2. en cada pliegue, ninguna pregunta evaluada está en el índice de expansión con que se respondió, la expansión usa
     solo desarrollo y respeta Jaccard ≤ 0,45 frente a todo lo que no es entrenamiento;
  3. las familias no se separan entre pliegues;
  4. no se publica ningún texto protegido fuera de privado/;
  5. ningún archivo publicable contiene una clave de API.

Uso: python experiments/sin_alternativas/verificar_fugas.py [--simulado] → resultados/v0.1/verificacion_fugas.json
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
PLANTILLA = sys.argv[sys.argv.index("--version") + 1] if "--version" in sys.argv else "v0.1"


# Coincidencias revisadas a mano: (registro publicado, pregunta protegida) → motivo. Solo se ignora ese par y solo en la
# respuesta del modelo; cualquier otra coincidencia sigue deteniendo la verificación.
EXCEPCIONES = {
    ("BAT-MRUV-033", "BAT-MRUV-007"): "Falso positivo (23-12-2026): el modelo parafrasea el enunciado publicable de BAT-MRUV-033, "
                                      "de Ágora (parten del reposo, aceleración de 6 m/s²), y coincide en 8 palabras.",
}


def normalizar(t: str) -> str:
    return " ".join(re.findall(r"\w+", t.lower()))


def cadenas(f: Path) -> str:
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
    part, fam = bat.set_index("id").particion, bat.set_index("id").familia
    logs = [json.loads(l) for f in (DIR / f"runs{SIM}").rglob("log.jsonl") for l in open(f, encoding="utf-8")]
    cuenta = pd.Series([part[x["consulta_id"]] for x in logs]).value_counts().to_dict()
    resumen = json.load(open(R / "resumen.json", encoding="utf-8"))
    res["1_solo_desarrollo"] = dict(consultas_por_particion=cuenta, ok=set(cuenta) == {"desarrollo"}
                                    and not resumen["validacion_usada"] and not resumen["evaluacion_final_usada"])

    texto = bat.set_index("id").enunciado
    detalle, ok2 = {}, True
    for f, ids_pliegue in resumen["pliegues"].items():
        exp = resumen["expansion_por_pliegue"][f]["ids"]
        cruce = set(exp) & set(ids_pliegue)
        particiones = set(part[i] for i in exp)
        # entrenamiento del pliegue = preguntas respondibles de desarrollo que no están en él (igual que en ejecutar.py)
        entren = set(bat[(bat.particion == "desarrollo") & bat.respondible.astype(bool)].id) - set(ids_pliegue)
        no_entren = bat[~bat.id.isin(entren) & bat.enunciado.fillna("").ne("")]
        otras = [palabras_jaccard(t) for t in no_entren.enunciado]
        verificables = [i for i in exp if isinstance(texto[i], str) and texto[i]]
        jmax = max((max(jaccard(palabras_jaccard(texto[i]), o) for o in otras) for i in verificables), default=0.0)
        bien = not cruce and set(exp) <= entren and particiones == {"desarrollo"} and jmax <= 0.45
        ok2 &= bien
        detalle[f] = dict(preguntas_evaluadas=len(ids_pliegue), expansion=len(exp), cruce=len(cruce), jaccard_max=round(jmax, 3), ok=bien)
    res["2_expansion_sin_las_preguntas_evaluadas"] = dict(por_pliegue=detalle, ok=ok2)

    pliegue_de = {q: int(f) for f, ids in resumen["pliegues"].items() for q in ids}
    familias = pd.Series({q: fam[q] for q in pliegue_de}).groupby(lambda q: fam[q]).apply(lambda s: len({pliegue_de[q] for q in s.index}))
    res["3_familias_en_un_solo_pliegue"] = dict(familias_partidas=int((familias > 1).sum()), ok=int((familias > 1).sum()) == 0)

    pub = pd.DataFrame([json.loads(l) for l in open(RAIZ / "data/bateria/bateria_v4_publica.jsonl", encoding="utf-8")])
    no_pub = set(pub[~(pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne(""))].id)
    protegidos = [(i, t) for i, t in zip(bat.id, bat.enunciado) if i in no_pub and isinstance(t, str) and t]
    publicables = [f for f in DIR.rglob("*") if f.is_file() and not any(p.startswith("privado") for p in f.parts)
                   and f.suffix in (".jsonl", ".json", ".csv", ".yaml", ".md")]
    crudo = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in publicables)
    # partes: (registro, texto normalizado); la respuesta del modelo va aparte para poder aplicar las excepciones
    partes = []
    for f in publicables:
        if f.name != "log.jsonl":
            partes.append((None, normalizar(cadenas(f))))
            continue
        for l in f.read_text(encoding="utf-8").splitlines():
            x = json.loads(l)
            partes.append((x["consulta_id"], normalizar(str(x.pop("respuesta_texto", "") or ""))))
            partes.append((None, normalizar(" ".join(str(v) for v in x.values()))))
    textos_publicables = normalizar("\n".join(pub[~pub.id.isin(no_pub)].enunciado.fillna("")))
    hallados, exceptuados = 0, set()
    for prot, t in protegidos:
        p = normalizar(t).split()
        frases = [" ".join(p[i:i + 8]) for i in range(0, max(1, len(p) - 7), 4)] if len(p) >= 8 else [" ".join(p)]
        frases = [fr for fr in frases if fr not in textos_publicables]
        encontrado = False
        for registro, texto_parte in partes:
            if any(fr in texto_parte for fr in frases):
                if (registro, prot) in EXCEPCIONES:
                    exceptuados.add((registro, prot))
                else:
                    encontrado = True
        hallados += encontrado
    res["4_textos_protegidos_fuera_de_privado"] = dict(
        enunciados_protegidos_revisados=len(protegidos), hallados=hallados,
        excepciones_revisadas=[dict(registro=r, protegida=q, motivo=EXCEPCIONES[r, q]) for r, q in sorted(exceptuados)], ok=hallados == 0)
    claves = re.findall(r"sk-or-[A-Za-z0-9_-]{10,}|sk-[A-Za-z0-9]{20,}", crudo)
    res["5_sin_claves_de_api"] = dict(archivos_revisados=len(publicables), encontradas=len(claves), ok=not claves)
    res["todo_ok"] = all(v["ok"] for v in res.values() if isinstance(v, dict))
    (R / "verificacion_fugas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
