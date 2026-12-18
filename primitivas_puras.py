import math
from typing import Tuple, Dict, Any

Vec3 = Tuple[float, float, float]


def zup_para_yup(ponto: Dict[str, float]) -> Vec3:
    """Converte coordenadas do Revit (Z para cima) para engines 3D (Y para cima)."""
    return (float(ponto["x"]), float(ponto["z"]), -float(ponto["y"]))


def extrair_segmento_parede(
    p1: Dict[str, float],
    p2: Dict[str, float],
    altura_padrao: float = 3.0,
) -> Dict[str, Any]:
    """Calcula centro, comprimento e ângulo (em radianos) de uma parede no plano XZ."""
    x1, y1, z1 = zup_para_yup(p1)
    x2, y2, z2 = zup_para_yup(p2)

    dx = x2 - x1
    dz = z2 - z1
    comprimento = math.hypot(dx, dz)
    angulo_y = math.atan2(dz, dx)

    centro = (
        (x1 + x2) / 2.0,
        y1 + (altura_padrao / 2.0),
        (z1 + z2) / 2.0,
    )

    return {
        "centro": centro,
        "comprimento": comprimento,
        "altura": altura_padrao,
        "angulo_y": angulo_y,
        "piso_y": y1,
    }
