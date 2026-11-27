"""Verificación automática de cero fuga para el sprint «arquitectura de búsqueda».

Comprueba que:
  1. las particiones de la CV no comparten familias;
  2. los registros de las ejecuciones contienen solo preguntas de validación;
  3. la evaluación final no se usó para medir;
  4. no se publican textos protegidos;
  5. la expansión usada en validación contiene solo preguntas de DESARROLLO, ninguna de validación o de
     evaluación final, y todas con Jaccard ≤ 0,45 frente a cualquier pregunta que no sea de desarrollo.

Uso: python experiments/arquitectura_busqueda/verificar_fugas.py → resultados/verificacion_fugas.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

RAIZ = Path(__file__).resolve().parents[2]
DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
from rag.expansion import jaccard, palabras_jaccard  # noqa: E402


def main() -> None:
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    ruta = privada if privada.exists() else RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    bat = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    res = {"bateria_usada": "completa (privada)" if ruta == privada else "pública"}
    dev = bat[(bat.particion == "desarrollo") & bat.respondible & bat.enunciado.notna() & (bat.enunciado != "")].reset_index(drop=True)
    comp = [len(set(dev.iloc[tr].familia) & set(dev.iloc[te].familia))
            for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=20261015).split(dev, dev.subtema, dev.familia)]
    res["1_cv_sin_familias_compartidas"] = dict(familias_compartidas=comp, ok=sum(comp) == 0)
    part = bat.set_index("id").particion
    logs = [json.loads(l) for f in (DIR / "runs").glob("*/log.jsonl") for l in open(f, encoding="utf-8")]
    cuenta = pd.Series([part[x["consulta_id"]] for x in logs]).value_counts().to_dict()
    res["2_logs_solo_validacion"] = dict(consultas_por_particion=cuenta, ok=set(cuenta) == {"validacion"})
    resumen = json.load(open(DIR / "resultados/resumen.json", encoding="utf-8"))
    res["3_evaluacion_final_intacta"] = dict(ok=not resumen["evaluacion_final_usada"] and "evaluacion_final" not in cuenta)
    pub = pd.DataFrame([json.loads(l) for l in open(RAIZ / "data/bateria/bateria_v4_publica.jsonl", encoding="utf-8")])
    publ = (pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne("")).set_axis(pub.id)
    expuestos = sum(1 for x in logs if x["consulta_texto"] and not publ[x["consulta_id"]])
    res["4_textos_protegidos_en_logs"] = dict(expuestos=expuestos, ok=expuestos == 0)
    usados = resumen["expansion_validacion"]["ids_usados"]
    particiones_usadas = pd.Series([part[i] for i in usados]).value_counts().to_dict()
    otras = [palabras_jaccard(t) for t in bat[(bat.particion != "desarrollo") & bat.enunciado.notna() & (bat.enunciado != "")].enunciado]
    texto = bat.set_index("id").enunciado
    # Con la batería pública, las preguntas de libros protegidos no tienen texto: no se pueden recalcular aquí
    verificables = [i for i in usados if isinstance(texto[i], str) and texto[i]]
    jmax = max((max(jaccard(palabras_jaccard(texto[i]), o) for o in otras) for i in verificables), default=0.0)
    res["5_expansion_solo_desarrollo_y_filtrada"] = dict(preguntas_usadas=len(usados), particiones=particiones_usadas,
                                                         jaccard_recalculado_en=len(verificables),
                                                         jaccard_max_vs_no_desarrollo=round(jmax, 3),
                                                         ok=set(particiones_usadas) == {"desarrollo"} and jmax <= 0.45)
    res["todo_ok"] = all(v["ok"] for k, v in res.items() if isinstance(v, dict))
    (DIR / "resultados/verificacion_fugas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
