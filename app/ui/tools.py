"""Prácticas guiadas de las herramientas.

Ninguna depende de IA: pasos con temporizador, respiración animada o
preguntas guiadas que componen una frase. Al terminar, la práctica se
registra una sola vez por herramienta (+XP).
"""
from __future__ import annotations

from typing import Any, Callable

from nicegui import ui

from app import services
from app.ui.theme import reward_feedback


def breathing_ui(
    container,
    cycles: int,
    inhale: int,
    exhale: int,
    on_complete: Callable[[], None],
) -> None:
    """Círculo que crece al inhalar y se encoge al exhalar, con temporizador real."""
    container.clear()
    state: dict[str, Any] = {"t": 0.0, "running": False, "timer": None}
    with container:
        with ui.element("div").classes("breath-wrap"):
            circle = ui.element("div").classes("breath-circle")
            label = ui.label("Listo para empezar").classes("breath-label")
            count = ui.label(f"{cycles} ciclos · inhala {inhale} · exhala {exhale}").classes("breath-count")
        with ui.row().classes("gap-2 justify-center w-full mt-4"):
            start_btn = ui.button("Comenzar", icon="play_arrow").classes("btn-primary")
            stop_btn = ui.button("Detener", icon="stop").props("flat").classes("text-white")
        stop_btn.disable()

    def tick() -> None:
        if not state["running"]:
            return
        cycle = inhale + exhale
        t = state["t"] % cycle
        if t < inhale:
            scale = 0.62 + 0.38 * (t / inhale)
            phase, remaining = "Inhala", inhale - t
        else:
            scale = 1.0 - 0.38 * ((t - inhale) / exhale)
            phase, remaining = "Exhala", cycle - t
        circle.style(f"transform: scale({scale:.3f})")
        label.text = phase
        count.text = f"Ciclo {int(state['t'] // cycle) + 1}/{cycles} · {int(remaining) + 1} s"
        state["t"] += 0.1
        if state["t"] >= cycle * cycles:
            stop()
            label.text = "Muy bien"
            count.text = "Nota un cambio, aunque sea pequeño."
            on_complete()

    def start() -> None:
        if state["running"]:
            return
        state["running"] = True
        state["t"] = 0.0
        start_btn.disable()
        stop_btn.enable()
        state["timer"] = ui.timer(0.1, tick)

    def stop() -> None:
        state["running"] = False
        if state["timer"]:
            state["timer"].cancel()
            state["timer"] = None
        start_btn.enable()
        stop_btn.disable()

    start_btn.on("click", start)
    stop_btn.on("click", stop)


def _completion(dialog, container, tool: dict, user_id: Any, summary: str | None = None) -> None:
    container.clear()
    with container:
        ui.label("PRÁCTICA COMPLETADA").classes("eyebrow")
        ui.label(tool["title"]).classes("text-h5 mt-2")
        if summary:
            with ui.element("div").classes("quote mt-4"):
                ui.label(summary)

        def save() -> None:
            data, newly, achievements = services.complete_activity(
                user_id, f"tool-{tool['id']}", "tool", tool["xp"]
            )
            reward_feedback(newly, achievements, tool["xp"], tool["title"])
            dialog.close()
            ui.navigate.reload()

        with ui.row().classes("gap-2 mt-5"):
            ui.button("Registrar práctica", on_click=save, icon="check").classes("btn-primary")
            ui.button("Cerrar", on_click=dialog.close).props("flat").classes("text-white")
        ui.label("Las herramientas funcionan sin IA y no se comparten con el asistente.").classes("footer-note")


def _dots(container, index: int, total: int) -> None:
    with container:
        with ui.element("div").classes("step-dots mt-3"):
            for i in range(total):
                cls = "step-dot done" if i < index else "step-dot active" if i == index else "step-dot"
                ui.element("div").classes(cls)


def _steps_tool(dialog, tool: dict, user_id: Any) -> None:
    steps = tool["steps"]
    body = ui.column().classes("w-full mt-4")
    state = {"index": 0, "remaining": 0, "timer": None}

    def advance() -> None:
        state["index"] += 1
        render()

    def render() -> None:
        if state["timer"]:
            state["timer"].cancel()
            state["timer"] = None
        body.clear()
        if state["index"] >= len(steps):
            _completion(dialog, body, tool, user_id)
            return
        step = steps[state["index"]]
        state["remaining"] = int(step.get("seconds") or 0)
        refs: dict[str, Any] = {}
        with body:
            ui.label(f"PASO {state['index'] + 1} DE {len(steps)}").classes("eyebrow")
            ui.label(step["text"]).classes("game-scene")
            refs["counter"] = ui.label(
                f"{state['remaining']} s" if state["remaining"] else "Sin prisa: tómate el tiempo que necesites."
            ).classes("breath-count mt-3")
            _dots(body, state["index"], len(steps))
            with ui.row().classes("gap-2 mt-5"):
                refs["next"] = ui.button(
                    "Siguiente" if state["index"] + 1 < len(steps) else "Terminar",
                    on_click=advance,
                    icon="arrow_forward",
                ).classes("btn-primary")

        if state["remaining"]:
            def tick() -> None:
                state["remaining"] -= 1
                refs["counter"].text = f"{state['remaining']} s"
                if state["remaining"] <= 0:
                    if state["timer"]:
                        state["timer"].cancel()
                        state["timer"] = None
                    refs["counter"].text = "Puedes continuar cuando quieras."

            state["timer"] = ui.timer(1, tick)

    render()


def _fields_tool(dialog, tool: dict, user_id: Any) -> None:
    steps = tool["steps"]
    body = ui.column().classes("w-full mt-4")
    answers: dict[str, str] = {}
    state = {"index": 0}

    def render() -> None:
        body.clear()
        if state["index"] >= len(steps):
            summary = " ".join(value for value in answers.values() if value).strip()
            _completion(dialog, body, tool, user_id, summary or None)
            return
        step = steps[state["index"]]
        refs: dict[str, Any] = {}

        def advance() -> None:
            answers[step["field"]] = (refs["field"].value or "").strip()
            state["index"] += 1
            render()

        def back() -> None:
            answers[step["field"]] = (refs["field"].value or "").strip()
            state["index"] -= 1
            render()

        with body:
            ui.label(f"PASO {state['index'] + 1} DE {len(steps)}").classes("eyebrow")
            ui.label(step["text"]).classes("game-scene")
            refs["field"] = ui.textarea(placeholder=step.get("placeholder", "")).props("outlined autogrow").classes("w-full mt-3")
            if answers.get(step["field"]):
                refs["field"].value = answers[step["field"]]
            _dots(body, state["index"], len(steps))
            with ui.row().classes("gap-2 mt-5"):
                back_btn = ui.button("Atrás", on_click=back, icon="arrow_back").props("flat").classes("text-white")
                if state["index"] == 0:
                    back_btn.disable()
                ui.button(
                    "Siguiente" if state["index"] + 1 < len(steps) else "Ver resumen",
                    on_click=advance,
                    icon="arrow_forward",
                ).classes("btn-primary")

    render()


def open_tool(tool: dict, user_id: Any) -> None:
    dialog = ui.dialog()
    with dialog, ui.card().classes("card game-dialog"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("PRÁCTICA SIN IA").classes("eyebrow")
                ui.label(tool["title"]).classes("text-h5 mt-1")
            ui.label(tool["time"]).classes("pill")
        ui.label(tool["summary"]).classes("muted mt-2")
        container = ui.column().classes("w-full")
        if tool["kind"] == "breathe":
            done = {"value": False}
            with container:
                breathing_holder = ui.column().classes("w-full mt-2")
                finish_area = ui.column().classes("w-full")

            def on_complete() -> None:
                if done["value"]:
                    return
                done["value"] = True
                breathing_holder.clear()
                finish_area.clear()
                with finish_area:
                    _completion(dialog, finish_area, tool, user_id)

            breathing_ui(breathing_holder, int(tool["cycles"]), int(tool["inhale"]), int(tool["exhale"]), on_complete)
        elif tool["kind"] == "fields":
            _fields_tool(dialog, tool, user_id)
        else:
            _steps_tool(dialog, tool, user_id)
        ui.button("Cerrar", on_click=dialog.close).props("flat").classes("text-white mt-4")
    dialog.open()
