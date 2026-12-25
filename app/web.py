"""Interfaz web del tutor de cinemática (prototipo de demostración, Gradio).

Flujo: escribir el ejercicio, o fotografiarlo → girar y recortar → revisar y confirmar el texto → recibir la guía.
La foto solo se transcribe (src/rag/foto.py); lo que responde es siempre el texto confirmado (src/rag/tutor.py).

Uso (cuaderno 13):
    from web import lanzar
    lanzar(tutor, modo_docente=True)      # imprime el enlace, el usuario y el código de acceso

`modo_docente=True` agrega el panel «Cómo se llegó a esta respuesta», que muestra la solución interna: es para la
exposición. Con estudiantes debe ir en False.
"""
from __future__ import annotations

import re
import secrets
import threading
import traceback

import gradio as gr

from PIL import ImageDraw

from rag.foto import abrir, esta_de_costado, separar, transcribir

LARGO_MAXIMO = 1800
EJEMPLOS = [
    ["Con alternativas", "Un ciclista parte del reposo y acelera a razón de 3 m/s². ¿Qué distancia recorre en los primeros 4 s?\n"
                         "A) 12 m\nB) 18 m\nC) 24 m\nD) 36 m\nE) 48 m"],
    ["Sin alternativas", "Desde una torre de 80 m de altura se suelta una piedra. ¿Cuánto tarda en llegar al suelo? (g = 10 m/s²)"],
    ["Fuera del tema", "¿Cuál es la capital de Australia?"],
]
TITULOS = {"responder": "Guía para resolverlo", "derivar": "Mejor consúltalo con tu profesor", "abstener": "Eso no es cinemática"}
CSS = """
.gradio-container{max-width:680px!important;margin:0 auto!important;padding:16px 12px 40px!important}
#cabecera h1{font-size:1.6rem;line-height:1.2;margin:0 0 4px}
#cabecera p{margin:0;opacity:.8}
#resultado{min-height:0}
#resultado:has(p){border-left:4px solid var(--primary-500);padding:2px 0 2px 16px}
#resultado h3{margin-top:0}
#aviso_foto{min-height:0}
#vista .icon-button-wrapper{display:none!important}
#vista img{cursor:crosshair}
button.lg,button.sm{min-height:44px}
#ejemplos p{margin:12px 0 0;opacity:.8}
footer{display:none!important}
"""


def _tema():
    return gr.themes.Soft(primary_hue="teal", neutral_hue="slate", font=["system-ui", "sans-serif"])


def panel_docente(r: dict) -> str:
    """Resumen técnico de una consulta, para la exposición."""
    alt = r["alternativa"]
    elegido = f"{alt}) {r['alternativas'].get(alt, '')}" if alt else (", ".join(f"{v:.4g}" for v in r["valor"]) if r["valor"] else "ninguno")
    conteo = " · ".join(f"{k}: {n}" for k, n in r["detalle_votos"].items()) or "sin votos válidos"
    filas = [("Decisión", r["decision"]), ("Resultado interno", elegido), ("Acuerdo", f"{r['votos']} de {r['de']} soluciones ({conteo})"),
             ("Cálculo con Python", f"decidió en {r['python_decidio']} de {r['de']}"), ("Fichas recuperadas", ", ".join(r["fichas"])),
             ("Fichas citadas", ", ".join(r["fuentes"]) or "ninguna"),
             ("Control del mensaje", "se usó la guía general" if r["mensaje_general"] else f"{r['redacciones']} redacción(es)"),
             ("Modelo", r["modelo"] + (" (respaldo)" if r["uso_respaldo"] else "")),
             ("Tiempo", f"{r['segundos']['total']} s (resolver {r['segundos']['resolver']}, mensaje {r['segundos']['mensaje']})"),
             ("Costo", f"US$ {r['costo_usd']:.5f}")]
    tabla = "\n".join(f"- {a}: {b}" for a, b in filas)
    sol = {"letra_modelo": None, **r["soluciones"][0]}
    # la línea «RESPUESTA: X» la escribe el modelo antes de que se ejecute el código: mostrarla confunde
    ejemplo = re.sub(r"^.*RESPUESTA\s*(?:FINAL)?\s*[:：].*$", "", sol["texto"], flags=re.M | re.I).replace("````", "").strip()
    alts, valores = r["alternativas"] or {}, sol["valores"]
    cierre = []
    if valores:
        cierre.append("Python calculó: " + ", ".join(f"{v:.4g}" for v in valores))
    if sol["letra"] in alts:
        como = "por el cálculo de Python" if sol["fuente"] == "python" else "la escribió el modelo; Python no decidió"
        cierre.append(f"Alternativa elegida: {sol['letra']}) {alts[sol['letra']]} ({como})")
        if sol["fuente"] == "python" and sol["letra_modelo"] in alts and sol["letra_modelo"] != sol["letra"]:
            cierre.append(f"El modelo había anotado {sol['letra_modelo']}) {alts[sol['letra_modelo']]} antes de calcular; se descartó")
    fin = "\n".join(f"- {c}" for c in cierre)
    return f"{tabla}\n\nPrimera de las {r['de']} soluciones internas:\n\n````text\n{ejemplo}\n````\n\n{fin}"


def construir_app(tutor, modo_docente: bool = True, limite: int = 200) -> gr.Blocks:
    usadas, cerrojo = {"n": 0}, threading.Lock()

    def hay_cupo() -> bool:
        """Tope de llamadas por sesión del servidor: protege el saldo si el enlace circula."""
        with cerrojo:
            usadas["n"] += 1
            return usadas["n"] <= limite

    def elegir_foto(ruta):
        try:
            im = abrir(ruta)
        except Exception as e:   # noqa: BLE001
            print(f"[foto] {type(e).__name__}: {str(e)[:200]}")
            return None, None, None, gr.update(visible=False), "No pude abrir esa imagen. Prueba con una foto JPG o PNG."
        aviso = "Si salió de costado, gírala. Si hay otros ejercicios, recorta."
        original = im
        if esta_de_costado(im):
            im, aviso = im.rotate(-90, expand=True), ("Parecía estar de costado y la giré. Si quedó de cabeza, toca Girar dos veces; "
                                                      "si ya estaba bien, toca Foto completa.")
        return original, im, None, gr.update(value=im, visible=True), aviso

    def girar(im):
        if im is None:
            return None, None, gr.update(), "Primero elige una foto."
        im = im.rotate(-90, expand=True)
        return im, None, im, ""

    def tocar(im, esquina, evt: gr.SelectData):
        """Primer toque: marca una esquina. Segundo toque: recorta el rectángulo."""
        if im is None:
            return im, None, gr.update(), ""
        x, y = (int(v) for v in evt.index[:2])
        if esquina is None:
            marca, radio = im.convert("RGB"), max(8, max(im.size) // 60)
            ImageDraw.Draw(marca).ellipse((x - radio, y - radio, x + radio, y + radio), fill="#d6336c", outline="white", width=max(2, radio // 4))
            return im, (x, y), marca, "Ahora toca la esquina opuesta del ejercicio."
        (x0, x1), (y0, y1) = sorted((x, esquina[0])), sorted((y, esquina[1]))
        if x1 - x0 < im.width * 0.08 or y1 - y0 < im.height * 0.04:
            return im, None, im, "El recorte quedó muy pequeño. Toca otra vez las dos esquinas."
        # margen: los toques con el dedo suelen cortar la última letra, y el modelo completa lo que falta sin avisar
        mx, my = int(im.width * 0.04), int(im.height * 0.02)
        im = im.crop((max(0, x0 - mx), max(0, y0 - my), min(im.width, x1 + mx), min(im.height, y1 + my)))
        return im, None, im, "Recorte listo. Comprueba que no se cortó ninguna letra ni número en los bordes; si no, toca Foto completa."

    def restaurar(original):
        return original, None, original, ""

    def leer_foto(imagen):
        if imagen is None:
            return gr.update(), None, "Primero elige una foto."
        if not hay_cupo():
            return gr.update(), None, "Se alcanzó el límite de consultas de esta demostración."
        try:
            t = transcribir(tutor.cliente, imagen, tutor.cfg)
        except Exception as e:   # noqa: BLE001
            print(f"[foto] {type(e).__name__}: {str(e)[:300]}")
            return gr.update(), None, "No pude leer la foto en este momento. Inténtalo otra vez o escribe el ejercicio."
        if not t["legible"]:
            return gr.update(), None, "No logro leer el ejercicio. Acércate más, con buena luz y un solo ejercicio en la foto, o escríbelo."
        avisos = ["Compara el texto con la foto, sobre todo los números y cada alternativa."]
        if t["diferencias"]:
            avisos.insert(0, "ATENCIÓN: leí la foto dos veces y no coinciden " + "; ".join(t["diferencias"]) + ".")
        if t["figura"]:
            avisos.append("Describí la figura con palabras; comprueba que coincida.")
        if t["varios"]:
            avisos.append("La foto tiene varios ejercicios y copié uno solo.")
        if t["dudas"]:
            avisos.append("No se lee bien: " + "; ".join(t["dudas"]) + ".")
        return t["texto"], t, " ".join(avisos)

    def consultar(texto, foto):
        ocultar = gr.update(visible=False)
        texto = (texto or "").strip()
        problema = ("Escribe el ejercicio o lee una foto." if len(texto) < 8 else
                    f"El texto es muy largo (máximo {LARGO_MAXIMO} caracteres). Envía un solo ejercicio." if len(texto) > LARGO_MAXIMO else
                    "Falta completar lo que no se leía en la foto: reemplaza cada [?] por el dato correcto." if "[?]" in texto else None)
        if problema is None and not hay_cupo():
            problema = "Se alcanzó el límite de consultas de esta demostración."
        if problema:
            yield problema, ocultar, "", gr.update(interactive=True)
            return
        yield "Resolviendo el ejercicio varias veces para comprobarlo. Suele tardar entre 5 y 15 segundos.", ocultar, "", gr.update(interactive=False)
        try:
            enunciado, alternativas = separar(texto)
            registro = dict(origen="foto" if foto else "texto")
            if foto:
                registro.update(transcripcion=foto["texto"], transcripcion_editada=foto["texto"].strip() != texto, dudas_foto=foto["dudas"],
                                diferencias_foto=foto.get("diferencias", []), prompt_foto=foto["prompt"], costo_foto_usd=foto["costo_usd"],
                                latencia_foto_ms=foto["latencia_ms"])
            r = tutor.responder(enunciado, alternativas=alternativas, extra_registro=registro)
        except Exception:   # noqa: BLE001
            print("[consulta]", traceback.format_exc()[-1500:])
            yield "No pude responder en este momento. Espera unos segundos y vuelve a intentarlo.", ocultar, "", gr.update(interactive=True)
            return
        tecnico = ""
        if modo_docente:
            try:
                tecnico = panel_docente(r)
            except Exception:   # noqa: BLE001 — un fallo del panel no debe ocultar la guía
                print("[panel]", traceback.format_exc()[-1500:])
                tecnico = "No se pudo armar el detalle técnico de esta consulta."
        yield f"### {TITULOS[r['decision']]}\n\n{r['mensaje']}", gr.update(visible=modo_docente), tecnico, gr.update(interactive=True)

    def borrar_respuesta():
        """La guía anterior no debe quedar debajo de un ejercicio nuevo."""
        return "", gr.update(visible=False), "", gr.update(interactive=True)

    def limpiar():
        return "", None, None, None, None, gr.update(value=None, visible=False), "", "", gr.update(visible=False), ""

    estilo = {} if int(gr.__version__.split(".")[0]) >= 6 else dict(theme=_tema(), css=CSS)
    with gr.Blocks(title="Tutor de cinemática", **estilo) as app:
        foto = gr.State(None)
        gr.Markdown("# Tutor de cinemática\n\nTe guío paso a paso; la respuesta la encuentras tú. Puedo equivocarme: si algo no cuadra, "
                    "consulta con tu profesor.", elem_id="cabecera")
        original, trabajo, esquina = gr.State(None), gr.State(None), gr.State(None)
        with gr.Accordion("Leer el ejercicio desde una foto", open=False):
            b_foto = gr.UploadButton("Tomar o elegir foto", file_types=["image"], type="filepath")
            with gr.Column(visible=True):
                vista = gr.Image(type="pil", interactive=False, show_label=False, visible=False, elem_id="vista")
            gr.Markdown("Para recortar, toca una esquina del ejercicio y luego la esquina opuesta. Sin rostros ni nombres.")
            with gr.Row():
                b_girar = gr.Button("Girar", size="sm", min_width=90)
                b_todo = gr.Button("Foto completa", size="sm", min_width=90)
            nota = gr.Markdown("")
            b_leer = gr.Button("Leer foto", variant="primary")
        aviso = gr.Markdown("", elem_id="aviso_foto")
        texto = gr.Textbox(label="Ejercicio", lines=6, max_lines=16, placeholder="Escribe el enunciado. Si tiene alternativas, ponlas como A) … B) …")
        with gr.Row():
            b_consultar = gr.Button("El texto está correcto: consultar", variant="primary")
            b_limpiar = gr.Button("Nueva consulta")
        salida = gr.Markdown("", elem_id="resultado", latex_delimiters=[dict(left="$$", right="$$", display=True), dict(left="$", right="$", display=False)])
        with gr.Accordion("Cómo se llegó a esta respuesta (solo para el docente)", open=False, visible=False) as detalle:
            tecnico = gr.Markdown("")
        gr.Markdown("Ejemplos para probar", elem_id="ejemplos")
        with gr.Row():
            for nombre, ejemplo in EJEMPLOS:
                gr.Button(nombre, size="sm", min_width=90).click(lambda e=ejemplo: (e, None, ""), None, [texto, foto, aviso], api_name=False)
        b_foto.upload(elegir_foto, b_foto, [original, trabajo, esquina, vista, nota], api_name=False).then(
            lambda: ("", None, ""), None, [texto, foto, aviso], api_name=False)
        b_girar.click(girar, trabajo, [trabajo, esquina, vista, nota], api_name=False)
        b_todo.click(restaurar, original, [trabajo, esquina, vista, nota], api_name=False)
        vista.select(tocar, [trabajo, esquina], [trabajo, esquina, vista, nota], api_name=False)
        anterior = [salida, detalle, tecnico, b_consultar]
        texto.change(borrar_respuesta, None, anterior, api_name=False, show_progress="hidden")
        b_leer.click(borrar_respuesta, None, anterior, api_name=False, show_progress="hidden")
        b_foto.upload(borrar_respuesta, None, anterior, api_name=False, show_progress="hidden")
        b_leer.click(lambda: "Leyendo la foto…", None, aviso, api_name=False).then(
            leer_foto, trabajo, [texto, foto, aviso], api_name=False)
        b_consultar.click(consultar, [texto, foto], [salida, detalle, tecnico, b_consultar], api_name=False)
        b_limpiar.click(limpiar, None, [texto, original, trabajo, esquina, foto, vista, aviso, salida, detalle, tecnico], api_name=False)
    return app


def lanzar(tutor, modo_docente: bool = True, limite: int = 200, compartir: bool = True, **kw):
    """Abre la web con usuario y código de acceso. `compartir=True` crea un enlace público temporal para el teléfono."""
    codigo = secrets.token_hex(3)
    app = construir_app(tutor, modo_docente, limite).queue(default_concurrency_limit=3, max_size=20)
    if int(gr.__version__.split(".")[0]) >= 6:
        kw.update(theme=_tema(), css=CSS)
    print(f"Usuario: agora · Código de acceso: {codigo}")
    app.launch(share=compartir, auth=("agora", codigo), auth_message="Tutor de cinemática: demostración", max_file_size="12mb", **kw)
    return app
