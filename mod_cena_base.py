from typing import Dict, List, Any
from primitivas_puras import zup_para_yup, extrair_segmento_parede


class ModuloCenaBase:
    def __init__(self, altura_parede_padrao: float = 3.0):
        self.altura_parede_padrao = altura_parede_padrao

    def gerar(self, motor) -> Dict[str, List[Dict[str, Any]]]:
        paredes_3d = []
        for p in motor.obter_paredes():
            pontos = p.get("pontos", [])
            if len(pontos) < 2:
                continue
            altura = p.get("altura_m", 0.0) or self.altura_parede_padrao
            seg = extrair_segmento_parede(pontos[0], pontos[1], altura_padrao=altura)
            paredes_3d.append({
                "id": p.get("id"),
                "tipo": p.get("tipo", "parede"),
                "espessura": p.get("espessura_m", 0.15),
                **seg,
            })

        pisos_3d = []
        for piso in motor.obter_pisos():
            for contorno_bruto in piso.get("contornos", []):
                contorno = [zup_para_yup(pt) for pt in contorno_bruto]
                if contorno:
                    pisos_3d.append({
                        "id": piso.get("id"),
                        "tipo": piso.get("tipo", "piso"),
                        "contorno": contorno,
                    })

        portas_3d = []
        for el in motor.obter_elementos_pontuais():
            pos = el.get("posicao")
            if pos:
                portas_3d.append({
                    "id": el.get("id"),
                    "tipo": el.get("tipo", "porta"),
                    "posicao": zup_para_yup(pos),
                    "rotacao_graus": el.get("rotacao_graus", 0.0),
                })

        return {
            "pisos": pisos_3d,
            "paredes": paredes_3d,
            "portas": portas_3d,
        }
