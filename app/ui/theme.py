"""Tema visual, navegación y componentes compartidos."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from nicegui import app, ui

from app import services
from app.content import REGIONS, THEMES

CSS_PATH = Path(__file__).parent.parent / "static" / "styles.css"

NAV = [
    ("Explorar", [("Inicio", "/inicio", "⌂"), ("Mapa", "/mapa", "✧"), ("Misiones", "/misiones", "⚑"), ("Minijuegos", "/minijuegos", "◉")]),
    ("Aprender", [("Biblioteca", "/biblioteca", "▤"), ("Diario", "/diario", "✎"), ("Asistente", "/asistente", "✳"), ("Herramientas", "/herramientas", "≈")]),
    ("Tu viaje", [("Logros", "/logros", "★"), ("Perfil", "/perfil", "◈"), ("Mascota", "/mascota", "☾")]),
]

MOBILE_NAV = [
    ("Inicio", "/inicio", "⌂"),
    ("Mapa", "/mapa", "✧"),
    ("Juegos", "/minijuegos", "◉"),
    ("Diario", "/diario", "✎"),
    ("Perfil", "/perfil", "◈"),
]

SESSION_KEY = "uid"


def load_css() -> None:
    """Enlaza la hoja de estilos como archivo estático con versión por mtime.

    Así los cambios de diseño se ven al recargar, sin reiniciar el servidor ni
    pelear con la caché del navegador.
    """
    try:
        version = int(CSS_PATH.stat().st_mtime)
    except OSError:
        version = 0
    ui.add_head_html(f'<link rel="stylesheet" href="/styles.css?v={version}">')


def current_user() -> dict | None:
    return services.get_user(app.storage.user.get(SESSION_KEY))


def signed_in() -> bool:
    return bool(app.storage.user.get(SESSION_KEY))


def sign_in_session(user: dict) -> None:
    app.storage.user[SESSION_KEY] = user["id"]


def sign_out() -> None:
    app.storage.user.clear()


def go(path: str) -> None:
    ui.navigate.to(path)


def theme_of(user: dict | None) -> str:
    if not user:
        return "aurora"
    try:
        return services.stats(user["id"]).get("avatar_theme", "aurora")
    except Exception:  # noqa: BLE001 - la preferencia nunca debe romper la página
        return "aurora"


def logo() -> None:
    with ui.link(target="/").classes("brand"):
        ui.html('<div class="brand-mark"><span>✦</span></div>')
        with ui.column().classes("gap-0"):
            ui.label("EMOTIA").classes("brand-name")
            ui.label("Mundo Interior").classes("brand-sub")


def nav_link(label: str, path: str, active: str, icon: str) -> None:
    classes = "nav-link active" if active == path else "nav-link"
    with ui.link(target=path).classes(classes):
        ui.html(f'<span class="nav-ico">{icon}</span>')
        ui.label(label).classes("nav-label")


def _sidebar(user: dict | None, active: str) -> None:
    with ui.element("aside").classes("sidebar"):
        logo()
        with ui.element("nav").classes("nav"):
            for section, links in NAV:
                ui.label(section).classes("nav-section")
                for label, path, icon in links:
                    nav_link(label, path, active, icon)
        ui.html(
            '<div class="music-dock"><div class="music-dock-title"><span class="music-orb"></span>Ambiente opcional</div>'
            '<audio controls loop preload="metadata" src="/audio/emotia-atlas-ambient.mp3" aria-label="Música ambiental de EMOTIA"></audio>'
            '<div class="music-dock-note">Actívala solo si te ayuda a concentrarte.</div></div>'
        )
        with ui.element("div").classes("sidebar-footer"):
            if user:
                data = services.stats(user["id"])
                with ui.element("div").classes("user-chip"):
                    ui.html(f'<div class="avatar">{user["display_name"][:1].upper()}</div>')
                    with ui.column().classes("gap-0"):
                        ui.label(user["display_name"]).classes("user-name")
                        ui.label(f"Nivel {data['level']} · {data['xp']} XP").classes("user-meta")
                with ui.row().classes("items-center justify-between w-full mt-3"):
                    ui.link("Configuración", target="/configuracion").classes("small")
                    ui.link("Privacidad", target="/privacidad").classes("small")


def _mobile_drawer(user: dict | None, active: str):
    drawer = ui.right_drawer(value=False, fixed=False, bordered=True).classes("bg-[#0b1128]")
    with drawer:
        with ui.column().classes("drawer-nav gap-1 w-full"):
            logo()
            for section, links in NAV:
                ui.label(section).classes("nav-section")
                for label, path, icon in links:
                    nav_link(label, path, active, icon)
            if user:
                ui.button("Cerrar sesión", on_click=logout, icon="logout").props("flat").classes("btn-danger mt-4")
    return drawer


def _mobile_top(active: str, drawer) -> None:
    with ui.element("div").classes("mobile-top"):
        logo()
        button = ui.button(icon="menu").props("flat round").classes("text-white")
        button.on("click", drawer.toggle)


def _bottom_nav(active: str) -> None:
    with ui.element("nav").classes("bottom-nav"):
        for label, path, icon in MOBILE_NAV:
            classes = "active" if path == active else ""
            ui.html(f'<a href="{path}" class="{classes}"><span>{icon}</span>{label}</a>')


def shell(active: str, title: str, subtitle: str, view: Callable[[], None], pill: str | None = None) -> None:
    load_css()
    user = current_user() if signed_in() else None
    theme = theme_of(user)
    drawer = _mobile_drawer(user, active)
    with ui.element("div").classes(f"app-shell theme-{theme}"):
        _sidebar(user, active)
        with ui.element("main").classes("main-content"):
            _mobile_top(active, drawer)
            with ui.element("div").classes("content-wrap"):
                with ui.element("div").classes("topbar"):
                    with ui.column().classes("gap-0"):
                        ui.label("EMOTIA / MUNDO INTERIOR").classes("eyebrow")
                        ui.label(title).classes("page-title")
                        ui.label(subtitle).classes("page-subtitle")
                    with ui.element("div").classes("topbar-actions"):
                        if pill:
                            ui.label(pill).classes("pill")
                        if user:
                            data = services.stats(user["id"])
                            with ui.element("div").classes("pill ghost"):
                                ui.label(f"Nivel {data['level']}")
                                ui.element("span").classes("dot")
                                ui.label(f"{data['xp']} XP")
                view()
    _bottom_nav(active)


def require_user() -> dict | None:
    user = current_user()
    if user:
        return user
    with ui.card().classes("card form-card"):
        ui.label("TU VIAJE EMPIEZA CON UNA CUENTA").classes("eyebrow")
        ui.label("Guarda tu progreso y tu diario").classes("text-h5 mt-2")
        ui.label(
            "Regístrate o inicia sesión para guardar XP, logros, colección y diario privado. "
            "Puedes explorar la biblioteca y las herramientas sin cuenta."
        ).classes("muted mt-3")
        with ui.row().classes("gap-2 mt-5"):
            ui.button("Crear cuenta", on_click=lambda: go("/registro")).classes("btn-primary")
            ui.button("Iniciar sesión", on_click=lambda: go("/acceso")).classes("btn-ghost")
    return None


def section_heading(title: str, subtitle: str, action_label: str | None = None, action_path: str | None = None) -> None:
    with ui.element("div").classes("section-heading"):
        with ui.column().classes("gap-0"):
            ui.label(title).classes("text-h6")
            ui.label(subtitle).classes("muted")
        if action_label and action_path:
            ui.link(action_label, target=action_path).classes("pill")


def stat_card(label: str, value: Any, hint: str | None = None) -> None:
    with ui.card().classes("card"):
        ui.label(label).classes("stat-label")
        ui.label(str(value)).classes("stat")
        if hint:
            ui.label(hint).classes("small mt-1")


def progress_bar(percent: int) -> None:
    with ui.element("div").classes("progress-track"):
        ui.element("div").classes("progress-fill").style(f"width:{max(0, min(100, percent))}%")


def ring(percent: int, caption: str) -> None:
    with ui.element("div").classes("ring").style(f"--p:{max(0, min(100, percent))}"):
        ui.label(caption)


def region_status(region: dict, data: dict[str, Any] | None) -> tuple[bool, bool]:
    if not data:
        return True, False
    unlocked = data["xp"] >= region["xp_required"]
    mission = region.get("mission_id")
    game = region.get("game_id")
    done = bool(mission and mission in data["completed"]) and bool(game and game in data["completed"])
    return unlocked, done


def region_card(region: dict, data: dict[str, Any] | None, compact: bool = False) -> None:
    unlocked, done = region_status(region, data)
    style = f"--region:{region['color']}"
    with ui.card().classes("card region-card reveal").style(style):
        with ui.element("div").classes("region-head"):
            ui.label(region["icon"]).classes("region-icon")
            if done:
                ui.label("Explorada").classes("tag teal")
            elif unlocked:
                ui.label("Disponible").classes("tag")
            else:
                ui.label(f"{region['xp_required']} XP").classes("tag grey")
        ui.label(region["name"]).classes("title")
        ui.label(region["eyebrow"]).classes("eyebrow mt-2")
        ui.label(region["description"] if not compact else region["story"]).classes("muted mt-2")
        with ui.element("div").classes("region-meta"):
            ui.label(region["focus"]).classes("tag grey")
            ui.label(f"Guía · {region['guide']}").classes("tag grey")
        with ui.element("div").classes("row-between mt-4"):
            ui.label(region["reward"]).classes("small")
            if unlocked:
                ui.button(
                    "Explorar" if not done else "Volver",
                    on_click=lambda _, r=region: go(f"/region/{r['id']}"),
                    icon="arrow_forward",
                ).props("flat").classes("text-white")
            else:
                ui.label(f"Faltan {region['xp_required'] - (data or {'xp': 0})['xp']} XP").classes("small")


def reward_feedback(newly: bool, achievements: list[dict], xp: int, title: str) -> None:
    if newly:
        ui.notify(f"+{xp} XP · {title}", type="positive", icon="bolt")
    else:
        ui.notify("Repaso registrado: no suma XP nuevo, pero queda en tu historial.", type="info", icon="replay")
    for item in achievements:
        ui.notify(f"Logro desbloqueado: {item['title']}", type="positive", icon="emoji_events")


def theme_options() -> dict[str, str]:
    return {key: value["label"] for key, value in THEMES.items()}


def logout() -> None:
    sign_out()
    go("/")
