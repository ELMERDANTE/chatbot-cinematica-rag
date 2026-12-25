"""Fotografía de un ejercicio → texto que el estudiante revisa y confirma.

La foto solo se transcribe. El texto confirmado entra al mismo tutor que se evaluó con texto (src/rag/tutor.py), de modo
que un error de lectura no se confunde con uno de razonamiento. La imagen no se guarda en disco.

    transcribir(cliente, imagen, cfg)        → dict con el texto propuesto, las dudas y el costo
    componer(enunciado, alternativas, figura) → texto único, editable («enunciado», «(Figura: …)», «A) …»)
    separar(texto)                            → (enunciado, alternativas o None), a partir de ese mismo texto
"""
from __future__ import annotations

import base64
import io
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PROMPT = "transcribir_v0.2"
LADO_MAXIMO = 1600      # px; suficiente para un ejercicio y evita envíos pesados desde el teléfono
MAX_TOKENS = 900


def leer_json(texto: str) -> dict | None:
    """Objeto JSON de la respuesta de un modelo, aunque venga entre ``` o con texto alrededor."""
    t = re.sub(r"^\s*```(?:json)?|```\s*$", "", (texto or "").strip(), flags=re.M).strip()
    for candidato in (t, t[t.find("{"): t.rfind("}") + 1] if "{" in t else ""):
        try:
            d = json.loads(candidato, strict=False)
            if isinstance(d, dict):
                return d
        except ValueError:
            continue
    return None


def codificar(imagen) -> str:
    """Imagen (PIL) → data URI JPEG: aplica la rotación del teléfono, convierte a sRGB y reduce el tamaño."""
    from PIL import Image, ImageCms, ImageOps
    im = ImageOps.exif_transpose(imagen)
    perfil = im.info.get("icc_profile")
    if im.mode in ("RGBA", "LA", "P"):                      # fondo blanco para capturas con transparencia
        im = im.convert("RGBA")
        fondo = Image.new("RGBA", im.size, "white")
        im = Image.alpha_composite(fondo, im)
    if perfil and im.mode == "RGB":
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(perfil)), ImageCms.createProfile("sRGB"),
                                           outputMode="RGB")
        except Exception:   # noqa: BLE001 — perfil dañado: se sigue sin convertir
            pass
    im = im.convert("RGB")
    im.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def abrir(ruta):
    """Abre la foto del teléfono ya derecha según su etiqueta EXIF."""
    from PIL import Image, ImageOps
    im = Image.open(ruta)
    perfil = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    if perfil:
        im.info["icc_profile"] = perfil
    im.thumbnail((2400, 2400))
    return im


def esta_de_costado(imagen) -> bool:
    """¿Los renglones van en vertical? En un texto derecho, los renglones y los espacios entre ellos hacen que la tinta varíe
    mucho más por filas que por columnas. Prueba inclinaciones de hasta 6°. No distingue si está de cabeza."""
    import numpy as np
    from PIL import Image, ImageFilter, ImageOps
    g = ImageOps.grayscale(imagen.convert("RGB"))
    g.thumbnail((800, 800))
    # tinta = más oscuro que su entorno (descarta las sombras de la foto)
    dif = np.asarray(g.filter(ImageFilter.BoxBlur(max(6, max(g.size) // 50))), dtype=float) - np.asarray(g, dtype=float)
    tinta = Image.fromarray(((dif > max(8.0, 2.0 * dif.std())) * 255).astype("uint8"))

    def contraste(angulo: float, eje: int) -> float:
        t = np.asarray(tinta.rotate(angulo), dtype=float) / 255
        m = max(6, min(t.shape) // 9)                     # sin los bordes, que al inclinar quedan vacíos
        v = t[m:-m, m:-m].mean(axis=eje)
        n = max(5, len(v) // 12)                          # solo la alternancia renglón–espacio, no el margen o la forma del párrafo
        tendencia = np.convolve(np.pad(v, n, mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), mode="valid")
        return float((v - tendencia).std() / (v.mean() + 1e-9))
    if np.asarray(tinta).mean() / 255 < 0.005:
        return False
    angulos = np.arange(-6, 6.1, 1)
    filas, columnas = (max(contraste(x, eje) for x in angulos) for eje in (1, 0))
    return columnas > 1.25 * filas


def componer(enunciado: str, alternativas: dict | None = None, figura: str | None = None) -> str:
    partes = [str(enunciado).strip()]
    if figura:
        partes.append(f"(Figura: {str(figura).strip()})")
    if alternativas:
        partes.append("\n".join(f"{k}) {v}" for k, v in sorted(alternativas.items())))
    return "\n".join(p for p in partes if p)


_LINEA = re.compile(r"^\s*\(?([A-Ea-e])\s*[).:\-]\s*(\S.*)$")
_EN_LINEA = re.compile(r"(?:(?<=\s)|^)\(?([A-E])\)\s*")


def separar(texto: str) -> tuple[str, dict | None]:
    """Separa el enunciado de sus alternativas. Reconoce «A) …» en líneas aparte o seguidas en una misma línea.

    Solo las acepta si son al menos tres y van en orden desde la A; si no, todo queda como enunciado.
    """
    texto = (texto or "").replace("\r", "").strip()
    lineas = texto.split("\n")
    for inicio, l in enumerate(lineas):
        m = _LINEA.match(l)
        if not m or m.group(1).upper() != "A" or _EN_LINEA.findall(l)[1:]:
            continue
        alts, ultima = {}, None
        for l2 in lineas[inicio:]:
            m2 = _LINEA.match(l2)
            if m2 and m2.group(1).upper() == "ABCDE"[min(len(alts), 4)] and len(alts) < 5:
                ultima = m2.group(1).upper()
                alts[ultima] = m2.group(2).strip()
            elif l2.strip() and ultima:
                alts[ultima] += " " + l2.strip()
        if len(alts) >= 3:
            return "\n".join(lineas[:inicio]).strip(), alts
    marcas = list(_EN_LINEA.finditer(texto))
    for i, m in enumerate(marcas):
        tramo = marcas[i:i + 5]
        letras = "".join(x.group(1) for x in tramo)
        n = next((n for n in (5, 4, 3) if letras[:n] == "ABCDE"[:n]), 0)
        if n:
            fines = [x.start() for x in tramo[1:n]] + [len(texto)]
            alts = {x.group(1): texto[x.end():f].strip(" \n;,") for x, f in zip(tramo[:n], fines)}
            if all(alts.values()):
                return texto[:m.start()].strip(), alts
    return texto, None


def _leer(cliente, imagen, cfg, semilla: int) -> dict:
    """Una lectura de la foto con el modelo multimodal (el mismo del tutor, con el mismo proveedor fijo)."""
    sistema, usuario = (p.strip() for p in (RAIZ / "prompts" / f"{PROMPT}.txt").read_text(encoding="utf-8")
                        .replace("[SISTEMA]", "").split("[USUARIO]"))
    contenido = [{"type": "text", "text": usuario}, {"type": "image_url", "image_url": {"url": codificar(imagen)}}]
    extra = {"provider": {"order": cfg.proveedor, "allow_fallbacks": False}} if cfg.proveedor else {}
    g = cliente.generar(cfg.modelo, sistema, contenido, extra_body=extra, temperatura=0.0, semilla=semilla, max_tokens=MAX_TOKENS)
    d = leer_json(g["texto"]) or {}
    enunciado = str(d.get("enunciado") or "").strip()
    alts = d.get("alternativas")
    alts = {str(k).strip(" ).").upper(): str(v).strip() for k, v in alts.items() if str(v or "").strip()} if isinstance(alts, dict) else {}
    dudas = d.get("dudas") or []
    dudas = [str(x) for x in dudas if str(x).strip()] if isinstance(dudas, list) else [str(dudas)]
    figura = d.get("figura")
    figura = str(figura).strip() if figura and str(figura).strip().lower() not in ("null", "none", "no hay figura") else None
    return dict(legible=bool(enunciado) and d.get("legible") is not False, varios=bool(d.get("varios")), enunciado=enunciado,
                alternativas=alts, figura=figura, dudas=dudas, g=g)


def _numeros(t: str) -> list[str]:
    return [x.replace(",", ".") for x in re.findall(r"\d+(?:[.,]\d+)?", t)]


def _plano(t: str) -> str:
    return re.sub(r"\s", "", t.lower().replace(",", "."))


def comparar(a: dict, b: dict) -> list[str]:
    """Diferencias entre dos lecturas que cambiarían la solución: números del enunciado y alternativas."""
    dif = []
    if _numeros(a["enunciado"]) != _numeros(b["enunciado"]):
        solo_a, solo_b = ([n for n in _numeros(x["enunciado"]) if n not in _numeros(y["enunciado"])] for x, y in ((a, b), (b, a)))
        dif.append("los números del enunciado" + (f" ({', '.join(solo_a) or 'ninguno'} frente a {', '.join(solo_b) or 'ninguno'})"
                                                   if solo_a or solo_b else ""))
    for k in sorted(set(a["alternativas"]) | set(b["alternativas"])):
        x, y = a["alternativas"].get(k, "vacía"), b["alternativas"].get(k, "vacía")
        if _plano(x) != _plano(y):
            dif.append(f"la alternativa {k} ({x} frente a {y})")
    return dif


def transcribir(cliente, imagen, cfg) -> dict:
    """Lee la foto dos veces (la segunda, con otro tamaño y más contraste) y señala en qué no coinciden.

    Que coincidan no garantiza que la lectura sea correcta: el estudiante siempre revisa el texto.
    """
    from PIL import ImageOps
    rgb = imagen.convert("RGB")
    segunda = ImageOps.autocontrast(rgb.resize((max(1, int(rgb.width * 0.8)), max(1, int(rgb.height * 0.8)))), cutoff=1)
    with ThreadPoolExecutor(max_workers=2) as ex:
        f2 = ex.submit(_leer, cliente, segunda, cfg, 20261016)
        a = _leer(cliente, imagen, cfg, 20261015)
        try:
            b = f2.result()
        except Exception as e:   # noqa: BLE001 — la segunda lectura es solo un control
            print(f"[foto] segunda lectura: {type(e).__name__}: {str(e)[:200]}")
            b = None
    if not a["legible"] and b and b["legible"]:
        a, b = b, a
    dif = comparar(a, b) if b and a["legible"] and b["legible"] else []
    gs = [x["g"] for x in (a, b) if x]
    return dict(legible=a["legible"], varios=a["varios"], figura=bool(a["figura"]), dudas=a["dudas"], diferencias=dif, lecturas=len(gs),
                texto=componer(a["enunciado"], a["alternativas"], a["figura"]) if a["legible"] else "",
                prompt=PROMPT, modelo=a["g"]["modelo_id_devuelto"], proveedor=a["g"].get("proveedor"),
                costo_usd=round(sum(g["costo_usd"] for g in gs), 6), latencia_ms=max(g["latencia_ms"] for g in gs),
                cortada=any(g.get("fin") == "length" for g in gs))
