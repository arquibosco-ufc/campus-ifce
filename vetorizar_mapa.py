import json
import cv2
import numpy as np
import fitz  # PyMuPDF

# ==========================================
# CONFIGURAÇÕES
# ==========================================
ARQUIVO_PDF = "mapa google ifce.pdf"
ARQUIVO_SAIDA = "base_mapa_google.json"

# Escala real: no seu PDF a barra de "20 m" no canto inferior direito
# tem aproximadamente ~105 pixels em zoom 2x.
# Ajuste se quiser aumentar ou diminuir a escala total no 3D.
PIXELS_POR_METRO = 5.2

# Faixa de tons de cinza dos PRÉDIOS no Google Maps (0 = preto, 255 = branco)
# No mapa enviado: fundo ~245, prédios ~218-236, ruas ~160-200
CINZA_MIN = 212
CINZA_MAX = 238

# Área mínima em pixels para ignorar ruídos, letras e ícones pequenos
AREA_MINIMA_PX = 250


def pdf_para_imagem(caminho_pdf: str, zoom: float = 2.0) -> np.ndarray:
    doc = fitz.open(caminho_pdf)
    pagina = doc[0]
    mat = fitz.Matrix(zoom, zoom)
    pix = pagina.get_pixmap(matrix=mat, alpha=False)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
    return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)


def vetorizar_predios(gray: np.ndarray):
    altura, largura = gray.shape
    centro_x = largura / 2.0
    centro_y = altura / 2.0

    # Mascara apenas os tons de cinza típicos de edificações
    mascara = cv2.inRange(gray, CINZA_MIN, CINZA_MAX)

    # Limpa ruídos finos e fecha pequenos furos de texto
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, kernel)
    mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, kernel)

    contornos, _ = cv2.findContours(
        mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    poligonos = []
    for cnt in contornos:
        area = cv2.contourArea(cnt)
        if area < AREA_MINIMA_PX:
            continue

        # Simplifica o contorno em um polígono reto (poucos vértices)
        epsilon = 0.015 * cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, epsilon, True)
        if len(approx) < 3:
            continue

        pontos_3d = []
        for pt in approx:
            px, py = pt[0]
            x_m = round((px - centro_x) / PIXELS_POR_METRO, 2)
            z_m = round((py - centro_y) / PIXELS_POR_METRO, 2)
            pontos_3d.append([x_m, z_m])

        poligonos.append({
            "pontos": pontos_3d,
            "area_m2": round(area / (PIXELS_POR_METRO ** 2), 1),
        })

    return poligonos, mascara


if __name__ == "__main__":
    print(f"Lendo {ARQUIVO_PDF}...")
    cinza = pdf_para_imagem(ARQUIVO_PDF, zoom=2.0)

    print("Vetorizando tons de cinza em polígonos...")
    poligonos, mascara = vetorizar_predios(cinza)

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        json.dump(
            {
                "origem": ARQUIVO_PDF,
                "pixels_por_metro": PIXELS_POR_METRO,
                "total_poligonos": len(poligonos),
                "poligonos": poligonos,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    # Salva uma imagem de conferência para você ver o que foi capturado
    cv2.imwrite("debug_mascara_predios.png", mascara)
    print(f"Concluído! {len(poligonos)} polígonos salvos em {ARQUIVO_SAIDA}.")
    print("Confira o resultado visual em debug_mascara_predios.png")
