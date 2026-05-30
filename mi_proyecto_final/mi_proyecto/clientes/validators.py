"""
clientes/validators.py
Validadores de RUT y teléfono chileno con protección XSS.
"""
import re
import logging
from django.core.exceptions import ValidationError

logger = logging.getLogger("clientes.security")

# Patrón que detecta HTML/JS malicioso
_XSS_PATTERN = re.compile(
    r"<[^>]+>|javascript\s*:|on\w+\s*=|expression\s*\(",
    re.IGNORECASE,
)


def sanitizar_texto(valor: str, campo: str = "campo", max_len: int = 255) -> str:
    """Detecta XSS y elimina caracteres de control."""
    if not valor:
        return valor
    if len(valor) > max_len:
        raise ValidationError(f"El {campo} no puede superar {max_len} caracteres.")
    if _XSS_PATTERN.search(valor):
        logger.warning("Intento XSS en campo '%s': %r", campo, valor[:80])
        raise ValidationError(f"El {campo} contiene caracteres no permitidos.")
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", valor).strip()


# ── RUT ────────────────────────────────────────────────────────────────────────

def _calcular_dv(rut_numerico: int) -> str:
    serie  = [2, 3, 4, 5, 6, 7]
    reverso = [int(d) for d in reversed(str(rut_numerico))]
    suma   = sum(d * serie[i % 6] for i, d in enumerate(reverso))
    resto  = 11 - (suma % 11)
    return "0" if resto == 11 else "K" if resto == 10 else str(resto)


def validar_rut(valor: str) -> str:
    """
    Valida y normaliza RUT chileno (módulo 11).
    Acepta: 12.345.678-5 | 12345678-5 | 12.345.678-K
    Retorna: '12345678-5'
    """
    if not valor:
        raise ValidationError("El RUT no puede estar vacío.")
    sanitizar_texto(valor, campo="RUT", max_len=20)
    limpio = valor.upper().strip().replace(".", "")
    if "-" in limpio:
        partes = limpio.split("-")
        if len(partes) != 2:
            raise ValidationError("Formato de RUT inválido.")
        cuerpo, dv = partes
    else:
        cuerpo, dv = limpio[:-1], limpio[-1]
    if not cuerpo.isdigit():
        raise ValidationError("El cuerpo del RUT debe contener solo dígitos.")
    if dv not in "0123456789K":
        raise ValidationError("El dígito verificador del RUT es inválido.")
    dv_esperado = _calcular_dv(int(cuerpo))
    if dv != dv_esperado:
        raise ValidationError(
            f"Dígito verificador '{dv}' incorrecto. Se esperaba '{dv_esperado}'."
        )
    return f"{int(cuerpo)}-{dv_esperado}"


# ── TELÉFONO ───────────────────────────────────────────────────────────────────

def normalizar_telefono_chile(valor: str) -> str:
    """
    Normaliza teléfono chileno a 9 dígitos.
    Acepta: +56 9 8765 4321 | 987654321 | 09 8765 4321
    Retorna: '987654321'
    """
    if not valor:
        raise ValidationError("El teléfono no puede estar vacío.")
    sanitizar_texto(valor, campo="teléfono", max_len=20)
    limpio = re.sub(r"[\s\-]", "", valor.strip())
    if limpio.startswith("+56"):
        limpio = limpio[3:]
    elif limpio.startswith("56") and len(limpio) > 9:
        limpio = limpio[2:]
    if limpio.startswith("0") and len(limpio) == 10:
        limpio = limpio[1:]
    if not limpio.isdigit():
        raise ValidationError("El teléfono solo debe contener dígitos.")
    if len(limpio) != 9:
        raise ValidationError(
            "El teléfono debe tener exactamente 9 dígitos (ej: 987654321 o +56 9 8765 4321)."
        )
    return limpio
