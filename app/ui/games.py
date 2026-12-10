"""Minijuegos jugables.

Cada modo tiene mecánicas propias y guarda una puntuación real:

* radar  · preguntas con retroalimentación (identificación, hechos, empatía)
* match  · unir señales con necesidades
* steps  · elegir el siguiente paso en un conflicto
* build  · ordenar las piezas de una frase asertiva o un límite
* breathe· respiración guiada con ancla sensorial
* arcade · recorrido libre de Bruma por el mapa
"""
from __future__ import annotations

import random
from typing import Any

from nicegui import ui

from app import services
from app.content import ARCADE
from app.ui.theme import reward_feedback
from app.ui.tools import breathing_ui


def _save(dialog: ui.dialog, user_id: Any, game: dict, score: int) -> None:
    data, newly, achievements = services.complete_activity(
        user_id, game["id"], "minigame", game.get("xp", 30), score=score
    )
    reward_feedback(newly, achievements, game.get("xp", 30), game["title"])
    dialog.close()
    ui.navigate.reload()


def _result(dialog, container, game: dict, user_id: Any, score: int, total: int, retry) -> None:
    container.clear()
    ratio = score / total if total else 0
    message = (
        "Lectura precisa. Puedes llevarte esta idea al mundo real."
        if ratio >= 0.99
        else "Buen repaso: cada acierto refuerza una habilidad, y los errores también enseñan."
        if ratio >= 0.5
        else "Cada intento abre más perspectiva. Prueba otra vez sin presión."
    )
    with container:
        ui.label("PARTIDA COMPLETADA").classes("eyebrow")
        ui.label(f"{score}/{total}").classes("score-big")
        ui.label(message).classes("muted")
        with ui.element("div").classes("quote mt-4"):
            ui.label(game["explain"])
        with ui.row().classes("gap-2 mt-5"):
            ui.button("Guardar y volver", on_click=lambda: _save(dialog, user_id, game, score), icon="check").classes("btn-primary")
            ui.button("Jugar otra vez", on_click=retry, icon="replay").props("flat").classes("text-white")
            ui.button("Cerrar", on_click=dialog.close).props("flat").classes("text-white")


def _header(game: dict, tag: str) -> None:
    with ui.element("div").classes("row-between"):
        with ui.column().classes("gap-0"):
            ui.label(tag).classes("eyebrow")
            ui.label(game["title"]).classes("text-h5 mt-1")
        ui.label(game["icon"]).classes("game-icon")


def _hud(container, label: str, index: int, total: int, score: int, score_label: str = "ACIERTOS") -> None:
    with container:
        with ui.element("div").classes("game-hud"):
            ui.html(f"<span>{label}</span>")
            with ui.row().classes("items-center gap-3"):
                score_html = ui.html(f"<span>{score_label} <b>{score}</b>/{total}</span>")
                with ui.element("div").classes("step-dots"):
                    for i in range(total):
                        cls = "step-dot done" if i < index else "step-dot active" if i == index else "step-dot"
                        ui.element("div").classes(cls)
    return score_html


# ---------------------------------------------------------------------------
# radar · pregunta y retroalimentación
# ---------------------------------------------------------------------------
def radar_dialog(game: dict, user_id: Any) -> None:
    rounds = game["rounds"]
    dialog = ui.dialog()
    state = {"index": 0, "score": 0, "answered": False}
    with dialog, ui.card().classes("card game-dialog"):
        _header(game, "MUNDO INTERIOR · MINIJUEGO")
        ui.label(game["description"]).classes("muted mt-2")
        stage = ui.element("div").classes("game-stage w-full")

    def restart() -> None:
        state.update({"index": 0, "score": 0, "answered": False})
        render()

    def advance() -> None:
        state["index"] += 1
        render()

    def render() -> None:
        stage.clear()
        state["answered"] = False
        if state["index"] >= len(rounds):
            _result(dialog, stage, game, user_id, state["score"], len(rounds), restart)
            return
        item = rounds[state["index"]]
        buttons: list[Any] = []
        refs: dict[str, Any] = {}

        def answer(choice: int) -> None:
            if state["answered"]:
                return
            state["answered"] = True
            correct = choice == item["answer"]
            if correct:
                state["score"] += 1
            refs["score"].set_content(f"<span>ACIERTOS <b>{state['score']}</b>/{len(rounds)}</span>")
            for idx, button in enumerate(buttons):
                button.disable()
                if idx == item["answer"]:
                    button.classes(add="correct")
                elif idx == choice:
                    button.classes(add="wrong")
            refs["feedback"].clear()
            with refs["feedback"]:
                with ui.element("div").classes(f"feedback {'ok' if correct else 'no'}"):
                    ui.label("Correcto. " if correct else "Casi. ").classes("font-bold")
                    ui.label(item["explain"])
                ui.button(
                    "Siguiente" if state["index"] + 1 < len(rounds) else "Ver resultado",
                    on_click=advance,
                    icon="arrow_forward",
                ).classes("btn-primary mt-3")

        with stage:
            refs["score"] = _hud(stage, f"RONDA {state['index'] + 1}/{len(rounds)}", state["index"], len(rounds), state["score"])
            ui.label(item["scene"]).classes("game-scene")
            ui.label(item["signal"]).classes("game-signal")
            with ui.element("div").classes("choice-list"):
                for idx, option in enumerate(item["options"]):
                    buttons.append(ui.button(option, on_click=lambda i=idx: answer(i)).classes("choice-btn"))
            refs["feedback"] = ui.element("div").classes("w-full")

    render()
    dialog.open()


# ---------------------------------------------------------------------------
# match · señales y necesidades
# ---------------------------------------------------------------------------
def match_dialog(game: dict, user_id: Any) -> None:
    pairs = game["pairs"]
    needs = [pair["need"] for pair in pairs]
    random.shuffle(needs)
    dialog = ui.dialog()
    state = {"selected": None, "matched": [], "errors": 0}
    with dialog, ui.card().classes("card game-dialog"):
        _header(game, "MUNDO INTERIOR · MINIJUEGO")
        ui.label(game["description"]).classes("muted mt-2")
        stage = ui.element("div").classes("game-stage w-full")

    def restart() -> None:
        state.update({"selected": None, "matched": [], "errors": 0})
        random.shuffle(needs)
        render()

    def select_signal(index: int) -> None:
        if index in state["matched"]:
            return
        state["selected"] = index
        render()

    def select_need(need: str) -> None:
        if state["selected"] is None:
            ui.notify("Primero toca una señal", type="info")
            return
        pair = pairs[state["selected"]]
        if pair["need"] == need:
            state["matched"].append(state["selected"])
            state["selected"] = None
            if len(state["matched"]) == len(pairs):
                _result(dialog, stage, game, user_id, max(1, len(pairs) - state["errors"]), len(pairs), restart)
            else:
                render()
        else:
            state["errors"] += 1
            ui.notify("Esa necesidad no encaja con esta señal. Prueba otra.", type="warning")

    def render() -> None:
        stage.clear()
        with stage:
            _hud(stage, "UNE CADA SEÑAL CON SU NECESIDAD", len(state["matched"]), len(pairs), len(state["matched"]))
            ui.label(game["prompt"]).classes("game-signal")
            with ui.element("div").classes("match-grid"):
                with ui.column().classes("gap-2"):
                    ui.label("SEÑALES").classes("stat-label")
                    for index, pair in enumerate(pairs):
                        cls = "match-btn"
                        if index in state["matched"]:
                            cls += " matched"
                        elif state["selected"] == index:
                            cls += " selected"
                        btn = ui.button(pair["signal"], on_click=lambda i=index: select_signal(i)).classes(cls)
                        if index in state["matched"]:
                            btn.disable()
                with ui.column().classes("gap-2"):
                    ui.label("NECESIDADES").classes("stat-label")
                    for need in needs:
                        matched = any(pairs[i]["need"] == need for i in state["matched"])
                        btn = ui.button(need, on_click=lambda n=need: select_need(n)).classes("match-btn" + (" matched" if matched else ""))
                        if matched:
                            btn.disable()
            if state["selected"] is None:
                ui.label("Empieza tocando una señal de la izquierda.").classes("small mt-3")

    render()
    dialog.open()


# ---------------------------------------------------------------------------
# steps · decisiones en un conflicto
# ---------------------------------------------------------------------------
def steps_dialog(game: dict, user_id: Any) -> None:
    steps = game["steps"]
    dialog = ui.dialog()
    state = {"index": 0, "score": 0, "locked": False}
    with dialog, ui.card().classes("card game-dialog"):
        _header(game, "MUNDO INTERIOR · MINIJUEGO")
        ui.label(game["description"]).classes("muted mt-2")
        stage = ui.element("div").classes("game-stage w-full")

    def restart() -> None:
        state.update({"index": 0, "score": 0, "locked": False})
        render()

    def advance() -> None:
        state["index"] += 1
        render()

    def render() -> None:
        stage.clear()
        state["locked"] = False
        if state["index"] >= len(steps):
            _result(dialog, stage, game, user_id, state["score"], len(steps), restart)
            return
        item = steps[state["index"]]
        buttons: list[Any] = []
        refs: dict[str, Any] = {}

        def choose(choice: int) -> None:
            if state["locked"]:
                return
            correct = choice == item["answer"]
            if not correct:
                buttons[choice].classes(add="wrong")
                buttons[choice].disable()
                refs["feedback"].clear()
                with refs["feedback"]:
                    with ui.element("div").classes("feedback no"):
                        ui.label("Ese paso puede subir la tensión. Prueba otra opción.").classes("font-bold")
                return
            state["locked"] = True
            state["score"] += 1
            buttons[choice].classes(add="correct")
            for button in buttons:
                button.disable()
            refs["feedback"].clear()
            with refs["feedback"]:
                with ui.element("div").classes("feedback ok"):
                    ui.label(item["explain"])
                ui.button(
                    "Siguiente" if state["index"] + 1 < len(steps) else "Ver resultado",
                    on_click=advance,
                    icon="arrow_forward",
                ).classes("btn-primary mt-3")

        with stage:
            _hud(stage, f"DECISIÓN {state['index'] + 1}/{len(steps)}", state["index"], len(steps), state["score"])
            ui.label(item["scene"]).classes("game-scene")
            with ui.element("div").classes("choice-list"):
                for idx, option in enumerate(item["options"]):
                    buttons.append(ui.button(option, on_click=lambda i=idx: choose(i)).classes("choice-btn"))
            refs["feedback"] = ui.element("div").classes("w-full")

    render()
    dialog.open()


# ---------------------------------------------------------------------------
# build · frase asertiva / límite
# ---------------------------------------------------------------------------
def build_dialog(game: dict, user_id: Any) -> None:
    pieces = list(game["sentence"]) + list(game.get("distractors", []))
    random.shuffle(pieces)
    dialog = ui.dialog()
    state = {"line": [], "used": [], "attempts": 0}
    with dialog, ui.card().classes("card game-dialog"):
        _header(game, "MUNDO INTERIOR · MINIJUEGO")
        ui.label(game["description"]).classes("muted mt-2")
        stage = ui.element("div").classes("game-stage w-full")

    def restart() -> None:
        state.update({"line": [], "used": [], "attempts": 0})
        random.shuffle(pieces)
        render()

    def render() -> None:
        stage.clear()
        refs: dict[str, Any] = {}

        def add(index: int) -> None:
            if index in state["used"]:
                return
            state["used"].append(index)
            state["line"].append(pieces[index])
            render()

        def remove(position: int) -> None:
            piece = state["line"].pop(position)
            state["used"].remove(pieces.index(piece))
            render()

        def clear() -> None:
            state.update({"line": [], "used": []})
            render()

        def check() -> None:
            state["attempts"] += 1
            refs["feedback"].clear()
            if state["line"] == game["sentence"]:
                _result(dialog, stage, game, user_id, 1, 1, restart)
                return
            with refs["feedback"]:
                with ui.element("div").classes("feedback no"):
                    ui.label("Todavía no suena como una frase que cuide el vínculo. Revisa el orden: hecho, impacto y petición.")

        with stage:
            _hud(stage, "ORDENA LAS PIEZAS", min(len(state["line"]), len(game["sentence"])), len(game["sentence"]), len(state["line"]), score_label="PIEZAS")
            ui.label(game["prompt"]).classes("game-signal")
            ui.label("TU FRASE").classes("stat-label mt-4")
            line_box = ui.element("div").classes("build-line")
            with line_box:
                if not state["line"]:
                    ui.label("Toca las piezas de abajo en el orden correcto.").classes("small")
                for position, piece in enumerate(state["line"]):
                    ui.button(piece, on_click=lambda p=position: remove(p)).classes("build-piece")
            ui.label("PIEZAS DISPONIBLES").classes("stat-label mt-4")
            with ui.element("div").classes("flex flex-wrap gap-2"):
                for index, piece in enumerate(pieces):
                    if index in state["used"]:
                        continue
                    ui.button(piece, on_click=lambda i=index: add(i)).classes("build-piece")
            with ui.row().classes("gap-2 mt-5"):
                ui.button("Comprobar frase", on_click=check, icon="fact_check").classes("btn-primary")
                ui.button("Borrar", on_click=clear, icon="backspace").props("flat").classes("text-white")
            refs["feedback"] = ui.element("div").classes("w-full mt-2")

    render()
    dialog.open()


# ---------------------------------------------------------------------------
# breathe · respiración guiada
# ---------------------------------------------------------------------------
def breathe_dialog(game: dict, user_id: Any) -> None:
    cycles = int(game.get("cycles", 3))
    inhale = int(game.get("inhale", 4))
    exhale = int(game.get("exhale", 6))
    dialog = ui.dialog()
    finished = {"value": False}
    with dialog, ui.card().classes("card game-dialog"):
        _header(game, "MUNDO INTERIOR · MINIJUEGO")
        ui.label(game["description"]).classes("muted mt-2")
        stage = ui.element("div").classes("game-stage w-full")
        with stage:
            breathing_holder = ui.column().classes("w-full mt-2")
        anchors = ui.column().classes("w-full")

        def complete() -> None:
            if not anchors.value:
                ui.notify("Elige un ancla para terminar", type="info")
                return
            _save(dialog, user_id, game, 1)

        def on_complete() -> None:
            if finished["value"]:
                return
            finished["value"] = True
            anchors.clear()
            with anchors:
                ui.label("ELIGE UN ANCLA PARA VOLVER").classes("eyebrow mt-4")
                ui.toggle(game["anchor_options"], value=None).classes("anchor-list mt-2")
                ui.button("Terminar práctica", on_click=complete, icon="check").classes("btn-primary mt-3")

        breathing_ui(breathing_holder, cycles, inhale, exhale, on_complete)
    dialog.open()


# ---------------------------------------------------------------------------
# arcade · recorrido libre (canvas)
# ---------------------------------------------------------------------------
def arcade_dialog(user_id: Any) -> None:
    game = ARCADE
    dialog = ui.dialog()
    key = f"emotia-arcade-{user_id}"
    with dialog, ui.card().classes("card game-dialog"):
        with ui.element("div").classes("row-between"):
            with ui.column().classes("gap-0"):
                ui.label("EXPLORACIÓN LIBRE").classes("eyebrow")
                ui.label(game["title"]).classes("text-h5 mt-1")
            ui.label("✦").classes("game-icon")
        ui.label("Mueve a Bruma con las flechas o WASD. Recoge las cuatro luces y alcanza el portal. Puedes reiniciar cuando quieras.").classes("muted mt-2")
        game_html = f'''
        <div id="{key}" class="playfield" tabindex="0" aria-label="Partida visual de EMOTIA">
          <canvas class="playfield-canvas" width="640" height="390"></canvas>
          <div class="playfield-hud"><span class="hud-round">LUCES <b class="hud-score">0</b>/4</span><span class="hud-hearts">● ● ●</span><span class="hud-state">EXPLORA</span></div>
          <div class="playfield-message"></div>
        </div>
        <div class="game-controls" aria-label="Controles táctiles">
          <button data-key="ArrowLeft">◀</button><button data-key="ArrowUp">▲</button><button data-key="ArrowDown">▼</button><button data-key="ArrowRight">▶</button>
        </div>
        <script>
        (() => {{
          const root = document.getElementById('{key}'); if (!root || root.dataset.ready) return; root.dataset.ready = '1';
          const canvas = root.querySelector('canvas'), ctx = canvas.getContext('2d'), scoreEl = root.querySelector('.hud-score'), heartsEl = root.querySelector('.hud-hearts'), stateEl = root.querySelector('.hud-state'), messageEl = root.querySelector('.playfield-message');
          const W = canvas.width, H = canvas.height, colors = ['#71e5d0','#a78bfa','#f6b86a','#fb7185'];
          const player = {{x:52,y:H-54,r:17,speed:4.2}}, portal = {{x:W-55,y:52,r:25}}, keys = {{}};
          const orbs = [{{x:128,y:78,r:13,c:colors[0],got:false}},{{x:285,y:285,r:13,c:colors[1],got:false}},{{x:445,y:105,r:13,c:colors[2],got:false}},{{x:535,y:300,r:13,c:colors[3],got:false}}];
          const clouds = [{{x:205,y:125,w:72,h:34,dx:1.1}},{{x:380,y:215,w:88,h:38,dx:-1.0}},{{x:510,y:170,w:66,h:30,dx:.8}}];
          let hearts = 3, won = false, started = false, last = 0;
          window.emotiaGameState = window.emotiaGameState || {{}}; window.emotiaGameState['{key}'] = {{won:false,score:0}};
          function start() {{ if (!started) {{ started = true; root.focus(); stateEl.textContent = 'MUEVE A BRUMA'; }} }}
          function hit(a,b) {{ return Math.hypot(a.x-b.x,a.y-b.y) < a.r+b.r; }}
          function drawOrb(o) {{ if(o.got)return; ctx.save(); const bob=Math.sin(Date.now()/250+o.x)*2; ctx.shadowBlur=24; ctx.shadowColor=o.c; ctx.fillStyle=o.c; ctx.beginPath(); ctx.arc(o.x,o.y,o.r+bob,0,Math.PI*2); ctx.fill(); ctx.shadowBlur=0; ctx.strokeStyle='#0b1025'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(o.x-5,o.y-3,2,0,Math.PI*2); ctx.arc(o.x+5,o.y-3,2,0,Math.PI*2); ctx.stroke(); ctx.beginPath(); if(o.c==='#fb7185'){{ctx.arc(o.x,o.y+6,6,Math.PI,Math.PI*2)}} else if(o.c==='#a78bfa'){{ctx.moveTo(o.x-5,o.y+6);ctx.lineTo(o.x+5,o.y+6)}} else {{ctx.arc(o.x,o.y+1,6,0,Math.PI)}} ctx.stroke(); ctx.restore(); }}
          function draw() {{
            const g=ctx.createLinearGradient(0,0,W,H); g.addColorStop(0,'#151d3b'); g.addColorStop(1,'#0b1025'); ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
            ctx.strokeStyle='rgba(113,229,208,.10)'; ctx.lineWidth=1; for(let x=20;x<W;x+=40){{ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,H);ctx.stroke()}} for(let y=20;y<H;y+=40){{ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke()}}
            ctx.save(); ctx.shadowBlur=28; ctx.shadowColor='#c084fc'; ctx.strokeStyle='#c084fc'; ctx.lineWidth=4; ctx.beginPath(); ctx.arc(portal.x,portal.y,portal.r+Math.sin(Date.now()/260)*3,0,Math.PI*2); ctx.stroke(); ctx.fillStyle='rgba(192,132,252,.18)'; ctx.fill(); ctx.restore();
            clouds.forEach(c=>{{c.x+=c.dx*.12;if(c.x<55||c.x>W-55)c.dx*=-1;ctx.fillStyle='rgba(251,113,133,.23)';ctx.beginPath();ctx.ellipse(c.x,c.y,c.w/2,c.h/2,0,0,Math.PI*2);ctx.fill();ctx.beginPath();ctx.ellipse(c.x-18,c.y+2,c.w/3,c.h/2.3,0,0,Math.PI*2);ctx.fill();}});
            orbs.forEach(drawOrb); ctx.save(); ctx.shadowBlur=22; ctx.shadowColor='#71e5d0'; ctx.fillStyle='#71e5d0'; ctx.beginPath(); ctx.arc(player.x,player.y,player.r,0,Math.PI*2); ctx.fill(); ctx.fillStyle='#0b1025'; ctx.beginPath(); ctx.arc(player.x-6,player.y-3,3,0,Math.PI*2); ctx.arc(player.x+6,player.y-3,3,0,Math.PI*2); ctx.fill(); ctx.restore();
          }}
          function step(t) {{ const dt=Math.min(32,t-last||16); last=t; if(started&&!won){{ let dx=(keys.ArrowRight||keys.d?1:0)-(keys.ArrowLeft||keys.a?1:0),dy=(keys.ArrowDown||keys.s?1:0)-(keys.ArrowUp||keys.w?1:0); const n=Math.hypot(dx,dy)||1; player.x=Math.max(20,Math.min(W-20,player.x+dx/n*player.speed*dt/16));player.y=Math.max(20,Math.min(H-20,player.y+dy/n*player.speed*dt/16)); orbs.forEach(o=>{{if(!o.got&&hit(player,o)){{o.got=true;scoreEl.textContent=orbs.filter(q=>q.got).length;stateEl.textContent='LUZ ENCONTRADA';}}}}); clouds.forEach(c=>{{if(Math.abs(player.x-c.x)<c.w/2+player.r&&Math.abs(player.y-c.y)<c.h/2+player.r){{hearts--;heartsEl.textContent='● '.repeat(hearts)+'○ '.repeat(3-hearts);player.x=52;player.y=H-54;stateEl.textContent=hearts?'CAMBIA DE RUTA':'VUELVE A INTENTARLO';if(!hearts){{orbs.forEach(o=>o.got=false);scoreEl.textContent='0';hearts=3;heartsEl.textContent='● ● ●';}}}}}});if(orbs.every(o=>o.got)&&hit(player,portal)){{won=true;stateEl.textContent='PORTAL ABIERTO';messageEl.textContent='✦ PARTIDA COMPLETADA ✦';window.emotiaGameState['{key}'].won=true;window.emotiaGameState['{key}'].score=orbs.length;}}}} draw(); requestAnimationFrame(step); }}
          root.addEventListener('keydown',e=>{{if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','w','a','s','d'].includes(e.key)){{e.preventDefault();keys[e.key]=true;start();}}}}); root.addEventListener('keyup',e=>{{keys[e.key]=false;}}); root.addEventListener('pointerdown',start); root.parentElement.querySelectorAll('.game-controls button').forEach(btn=>{{const k=btn.dataset.key;btn.addEventListener('pointerdown',e=>{{e.preventDefault();keys[k]=true;start();}});btn.addEventListener('pointerup',()=>keys[k]=false);btn.addEventListener('pointerleave',()=>keys[k]=false);}}); requestAnimationFrame(step);
        }})();
        </script>'''
        game_script = game_html.split("<script>", 1)[1].rsplit("</script>", 1)[0]
        game_markup = game_html.split("<script>", 1)[0] + game_html.rsplit("</script>", 1)[1]
        ui.html(game_markup)
        result = ui.label("Recoge las 4 luces y toca el portal para cerrar la partida.").classes("small mt-3")

        async def save_game() -> None:
            state = await ui.run_javascript(f"window.emotiaGameState && window.emotiaGameState['{key}']")
            if state and state.get("won"):
                data, newly, achievements = services.complete_activity(user_id, game["id"], "minigame", game["xp"], score=4)
                reward_feedback(newly, achievements, game["xp"], game["title"])
                dialog.close()
                ui.navigate.reload()
            else:
                result.text = "Primero completa el recorrido: recoge las luces y llega al portal."
                ui.notify("El portal todavía está cerrado", type="info")

        with ui.row().classes("items-center gap-2 mt-4"):
            ui.button("Guardar partida", on_click=save_game, icon="save").classes("btn-primary")
            ui.button("Cerrar", on_click=dialog.close).props("flat").classes("text-white")
    dialog.open()

    async def boot() -> None:
        await ui.run_javascript(game_script)

    ui.timer(0.35, boot, once=True)


MODES = {
    "radar": radar_dialog,
    "match": match_dialog,
    "steps": steps_dialog,
    "build": build_dialog,
    "breathe": breathe_dialog,
}


def open_game(game: dict, user_id: Any) -> None:
    MODES[game["mode"]](game, user_id)
