import json
from pathlib import Path
from typing import Dict, Any, List


class MotorCampus:
    def __init__(self, caminho_json: str = "data/planta_campus.json"):
        self.caminho_json = Path(caminho_json)
        self.dados_brutos: Dict[str, Any] = {}
        self.modulos: List[Any] = []

    def carregar(self) -> Dict[str, Any]:
        with self.caminho_json.open("r", encoding="utf-8") as f:
            self.dados_brutos = json.load(f)
        return self.dados_brutos

    def obter_paredes(self) -> List[Dict[str, Any]]:
        return self.dados_brutos.get("paredes", [])

    def obter_pisos(self) -> List[Dict[str, Any]]:
        return self.dados_brutos.get("pisos", [])

    def obter_elementos_pontuais(self) -> List[Dict[str, Any]]:
        return self.dados_brutos.get("elementos_pontuais", [])

    def registrar_modulo(self, modulo: Any) -> None:
        self.modulos.append(modulo)

    def construir_cena(self) -> Dict[str, List[Dict[str, Any]]]:
        """Executa cada módulo registrado e consolida os objetos da cena."""
        cena: Dict[str, List[Dict[str, Any]]] = {
            "pisos": [],
            "paredes": [],
            "portas": [],
        }
        for modulo in self.modulos:
            resultado = modulo.gerar(self)
            for chave, itens in resultado.items():
                cena.setdefault(chave, []).extend(itens)
        return cena
