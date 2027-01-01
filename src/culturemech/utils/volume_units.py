"""Translate source amounts to CultureMech quantities, respecting their denominator."""

from collections.abc import Mapping
from decimal import ROUND_HALF_UP, Decimal, Inexact, InvalidOperation, localcontext
from html import unescape

# Absolute volume factors are expressed in mL.
_VOLUME_ML = {"ul": Decimal("0.001"), "ml": Decimal(1), "l": Decimal(1000)}
_MASS = {"g": "G_PER_L", "mg": "MG_PER_L", "ug": "MICROG_PER_L", "ng": "NG_PER_L"}
_RATIOS = {
    **{f"{unit}/l": target for unit, target in _MASS.items()},
    "mg/ml": "G_PER_L",
    "ug/ml": "MICROG_PER_ML",
    "m": "MOLAR",
    "mm": "MILLIMOLAR",
    "um": "MICROMOLAR",
    "%": "PERCENT_W_V",
    "%w/v": "PERCENT_W_V",
    "%v/v": "PERCENT_V_V",
    "%w/w": "PERCENT_W_W",
}


def unsupported_volume_fraction(quantity: Mapping) -> bool:
    """Retain impossible legacy volume percentages only as source text (#855)."""
    if quantity.get("unit") != "PERCENT_V_V":
        return False
    try:
        return Decimal(str(quantity.get("value"))) > 100
    except InvalidOperation:
        return False


def positive_batch_ml(value) -> Decimal | None:
    """Return a usable source batch size, or None when its basis is unknown."""
    if value is None:
        return None
    try:
        batch = Decimal(str(value))
    except InvalidOperation:
        return None
    return batch if batch.is_finite() and batch > 0 else None


def concentration(amount, unit: str | None, batch_volume_ml=None) -> dict[str, str]:
    """Scale a bare amount once. An explicit ratio already has its basis."""
    key = unescape(str(unit or "")).casefold().replace("μ", "u").replace(" ", "")
    key = key.replace("(", "").replace(")", "").replace("/liter", "/l")
    numerator, _, denominator = key.partition("/")
    factor = Decimal(1)
    batch = None
    if key in _VOLUME_ML or key in _MASS:
        batch = positive_batch_ml(batch_volume_ml)
        if key in _MASS:
            target = _MASS[key]
        else:
            factor = _VOLUME_ML[key]
            target = "ML_PER_L" if batch else "L"
            if not batch:
                factor /= 1000
    elif numerator in _VOLUME_ML and denominator == "l":
        factor, target = _VOLUME_ML[numerator], "ML_PER_L"
    elif key == "g/ml":
        factor, target = Decimal(1000), "G_PER_L"
    elif key in _RATIOS:
        target = _RATIOS[key]
    else:
        return {"value": f"{amount} {unit or ''}".strip(), "unit": "VARIABLE"}

    try:
        if factor != 1:
            amount = Decimal(str(amount)) * factor
        if batch and batch != 1000:
            if isinstance(amount, (float, int)):
                # Keep the existing JSON numeric representation of stock amounts.
                amount *= 1000.0 / float(batch)
            else:
                with localcontext() as ctx:
                    ctx.clear_flags()
                    amount = Decimal(amount) * 1000 / batch
                    if ctx.flags[Inexact] and abs(amount) >= Decimal("1e-9"):
                        amount = amount.quantize(Decimal("1e-9"), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return {"value": f"{amount} {unit or ''}".strip(), "unit": "VARIABLE"}

    value = format(amount.normalize(), "f") if isinstance(amount, Decimal) else str(amount)
    return {"value": value, "unit": target}
