"""Conversaciones simuladas: un modelo de lenguaje hace de estudiante y conversa con el tutor.

Sirve para revisar, antes del piloto, si el tutor mantiene la coherencia a lo largo de varios turnos:
si corrige bien los errores, si no revela la respuesta antes de tiempo y si confirma cuando el estudiante llega.
No reemplaza a estudiantes reales: el «estudiante» es otro modelo (por defecto Llama 3.3 70B, distinto del tutor,
para que no se den la razón entre sí) con un perfil escrito.
"""
from __future__ import annotations

import textwrap

from rag.chatbot import Plantilla, formatear_consulta
from rag.tutor import RAIZ, Tutor

PERFILES = {
    "aplicado": "Estudiante aplicado: conoce las fórmulas básicas, sigue las indicaciones y razona con cuidado, "
                "aunque a veces duda de qué ecuación usar.",
    "con_errores": "Estudiante con dificultades: comete errores típicos (olvida convertir km/h a m/s, confunde "
                   "diámetro con radio, usa la ecuación equivocada o se equivoca en una cuenta) y a veces pide "
                   "directamente la respuesta.",
}


class EstudianteSimulado:
    def __init__(self, cliente, modelo: str = "meta-llama/llama-3.3-70b-instruct", perfil: str = "aplicado",
                 temperatura: float = 0.7):
        self.cliente, self.modelo, self.temperatura = cliente, modelo, temperatura
        self.perfil = perfil
        self.plantilla = Plantilla(RAIZ / "prompts" / "estudiante_simulado_v0.1.txt")

    def hablar(self, consulta: str, historial: list[dict], semilla: int = 1) -> str:
        sistema, usuario = self.plantilla.llenar(consulta)
        sistema = sistema.replace("{perfil}", PERFILES.get(self.perfil, self.perfil))
        texto = "\n".join(f"{'Estudiante' if h['rol'] == 'estudiante' else 'Tutor'}: {h['texto']}" for h in historial)
        usuario = usuario.replace("{historial}", texto or "(todavía no hay mensajes)")
        g = self.cliente.generar(self.modelo, sistema, usuario, json_=False, temperatura=self.temperatura,
                                 semilla=semilla, max_tokens=200)
        self.costo = g["costo_usd"]
        return g["texto"].strip().strip('"')


def conversar(tutor: Tutor, estudiante: EstudianteSimulado, consulta: str, alternativas: dict | None = None,
              turnos: int = 4, id_consulta: str | None = None) -> dict:
    """Primer mensaje = la consulta; luego, hasta `turnos` respuestas del estudiante (se detiene si lo resuelve)."""
    historial = [dict(rol="estudiante", texto=formatear_consulta(consulta, alternativas))]
    r = tutor.responder(consulta, alternativas, id_consulta=id_consulta)
    historial.append(dict(rol="tutor", texto=r["mensaje"], decision=r["decision"]))
    costo = r["costo_usd"]
    resuelto = False
    for i in range(turnos):
        if r["decision"] != "responder" or resuelto:
            break
        msg = estudiante.hablar(historial[0]["texto"], historial, semilla=i + 1)
        costo += estudiante.costo
        s = tutor.seguir(r, historial, msg)
        costo += s["costo_usd"]
        historial.append(dict(rol="estudiante", texto=msg))
        historial.append(dict(rol="tutor", texto=s["mensaje"], evaluacion=s["evaluacion"], resuelto=s["resuelto"],
                              revela=s["revela_respuesta"]))
        resuelto = s["resuelto"]
    return dict(id=id_consulta, decision=r["decision"], alternativa=r["alternativa"], historial=historial,
                resuelto=resuelto, turnos=sum(h["rol"] == "estudiante" for h in historial), costo_usd=round(costo, 6),
                respuesta_inicial=r)


def mostrar_conversacion(c: dict, clave: str | None = None, ancho: int = 110) -> str:
    lineas = [f"=== {c['id'] or ''} · decisión inicial: {c['decision']} · elegida: {c['alternativa']}"
              + (f" · clave: {clave}" if clave else "") + f" · resuelto: {'sí' if c['resuelto'] else 'no'}"]
    for h in c["historial"]:
        quien = "ESTUDIANTE" if h["rol"] == "estudiante" else "TUTOR"
        marca = ""
        if h["rol"] == "tutor" and h.get("evaluacion"):
            marca = f"  [evaluó el paso: {h['evaluacion']}" + (" · REVELA LA RESPUESTA" if h.get("revela") else "") + "]"
        texto = "\n".join(textwrap.fill(p, ancho) if p.strip() else p for p in h["texto"].split("\n"))
        lineas.append(f"\n{quien}:{marca}\n{texto}")
    return "\n".join(lineas)
