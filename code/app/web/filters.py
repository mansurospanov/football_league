"""Фильтры и константы для шаблонов."""
import re

TIER_GOLD = 78    # рейтинг (OVR) от этого значения: золотая карточка
TIER_SILVER = 73  # от этого значения: серебряная, ниже: бронзовая

POSITIONS = {"GK": "Вратарь", "DF": "Защитник", "MF": "Полузащитник", "FW": "Нападающий"}
ROLES = {"admin": "админ", "referee": "судья", "viewer": "зритель"}

_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")


def init_filters(app):
    @app.template_filter("dt")
    def dt(value, fmt="%d.%m %H:%M"):
        return value.strftime(fmt) if value else "—"

    @app.template_filter("tier")
    def tier(overall):
        if overall is None:
            return "b"
        return "g" if overall >= TIER_GOLD else "s" if overall >= TIER_SILVER else "b"

    @app.template_filter("safe_color")
    def safe_color(value):
        value = (value or "").strip()
        return value if _COLOR.match(value) else "#6b7a70"

    @app.template_filter("pos_ru")
    def pos_ru(value):
        return POSITIONS.get((value or "").strip(), value)

    @app.template_filter("role_ru")
    def role_ru(value):
        return ROLES.get(value, value)

    app.jinja_env.globals.update(TIER_GOLD=TIER_GOLD, TIER_SILVER=TIER_SILVER, POSITIONS=POSITIONS)
