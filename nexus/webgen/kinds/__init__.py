"""nexus/webgen/kinds — tür anahtarı -> sayfa üretici eşlemesi."""

from __future__ import annotations

from typing import Any, Callable, Dict

from ..theme import Page
from . import apps, commerce, games, info, scene, sites, tools

BUILDERS: Dict[str, Callable[[Any], Page]] = {
    "landing": sites.build_landing,
    "portfolio": sites.build_portfolio,
    "cv": sites.build_cv,
    "blog": sites.build_blog,
    "restaurant": commerce.build_restaurant,
    "event": commerce.build_event,
    "shop": commerce.build_shop,
    "pricing": commerce.build_pricing,
    "faq": info.build_faq,
    "docs": info.build_docs,
    "contact": info.build_contact,
    "login": info.build_login,
    "page404": info.build_page404,
    "gallery": info.build_gallery,
    "todo": apps.build_todo,
    "notes": apps.build_notes,
    "calculator": apps.build_calculator,
    "clock": apps.build_clock,
    "countdown": apps.build_countdown,
    "stopwatch": apps.build_stopwatch,
    "pomodoro": apps.build_pomodoro,
    "quiz": apps.build_quiz,
    "markdown": tools.build_markdown,
    "color_palette": tools.build_color_palette,
    "drawing": tools.build_drawing,
    "piano": tools.build_piano,
    "dashboard": tools.build_dashboard,
    "game_snake": games.build_game_snake,
    "game_tictactoe": games.build_game_tictactoe,
    "game_guess": games.build_game_guess,
    "game_memory": games.build_game_memory,
    "game_breakout": games.build_game_breakout,
    "scene3d": scene.build_scene3d,
}
