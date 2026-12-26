import json
from typing import Dict, List, Any
from mod_modo_criativo import gerar_js_modo_criativo
from mod_atmosfera import gerar_js_atmosfera
from mod_camera_mobile import get_js_camera_mobile

import base64
from pathlib import Path

def _carregar_mapa_base64() -> str:
    possiveis = [
        Path(__file__).parent / "mapa_campus.png",
        Path("mapa_campus.png"),
        Path.cwd() / "mapa_campus.png",
    ]
    for caminho in possiveis:
        if caminho.exists():
            b64 = base64.b64encode(caminho.read_bytes()).decode("ascii")
            return f"data:image/png;base64,{b64}"
    return ""


def gerar_html_cena_3d(
    cena: Dict[str, List[Dict[str, Any]]],
    altura_px: int = 720,
    velocidade_base: float = 12.0,
    velocidade_corrida: float = 28.0,
    mostrar_paredes_base: bool = False,
    base_mapa: Dict[str, Any] | None = None,
    modelos_glb: Dict[str, str] | None = None,
) -> str:
    cena_json = json.dumps(cena, ensure_ascii=False)
    modelos_glb_json = json.dumps(modelos_glb or {}, ensure_ascii=False)
    js_atmosfera = gerar_js_atmosfera()
    js_mobile = get_js_camera_mobile()
    js_criativo = gerar_js_modo_criativo(
        velocidade_base=velocidade_base,
        velocidade_corrida=velocidade_corrida,
    )
    mostrar_paredes_js = "true" if mostrar_paredes_base else "false"
    mapa_data_url = _carregar_mapa_base64()

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      overflow: hidden;
      background: #11161d;
      font-family: system-ui, -apple-system, sans-serif;
    }}
    #cena-container {{
      width: 100vw;
      height: {altura_px}px;
      position: relative;
    }}
    #info {{
      position: absolute;
      top: 56px;
      left: 12px;
      max-width: 330px;
      background: rgba(17, 22, 29, 0.90);
      color: #e6edf3;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 12px;
      line-height: 1.4;
      pointer-events: none;
      border: 1px solid rgba(255, 255, 255, 0.14);
      z-index: 10;
    }}
    #ficha-bloco {{
      display: none;
      position: absolute;
      top: 122px;
      left: 12px;
      max-width: 290px;
      background: rgba(17, 22, 29, 0.92);
      color: #e6edf3;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 12px;
      line-height: 1.4;
      border: 1px solid rgba(63, 185, 80, 0.5);
      pointer-events: none;
      z-index: 10;
    }}
    #controles-modo {{
      position: absolute;
      top: 12px;
      right: 12px;
      display: flex;
      gap: 6px;
      background: rgba(17, 22, 29, 0.90);
      padding: 6px;
      border-radius: 8px;
      border: 1px solid rgba(255, 255, 255, 0.14);
      z-index: 10;
    }}
    #controles-modo button {{
      background: transparent;
      color: #c9d1d9;
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      transition: background 0.15s, color 0.15s;
    }}
    #controles-modo button.ativo {{
      background: #2f81f7;
      color: #ffffff;
      border-color: #2f81f7;
    }}
    #painel-rotas {{
      display: none;
      position: absolute;
      top: 60px;
      right: 12px;
      width: 290px;
      background: rgba(17, 22, 29, 0.94);
      color: #e6edf3;
      padding: 12px;
      border-radius: 10px;
      border: 1px solid rgba(47, 129, 247, 0.45);
      z-index: 10;
      font-size: 12px;
    }}
    #painel-rotas.visivel {{
      display: block;
    }}
    #painel-rotas label {{
      display: block;
      color: #8b949e;
      margin-top: 8px;
      margin-bottom: 3px;
      font-size: 11px;
    }}
    #painel-rotas select {{
      width: 100%;
      background: #0d1117;
      color: #e6edf3;
      border: 1px solid rgba(255, 255, 255, 0.18);
      border-radius: 6px;
      padding: 6px;
      font-size: 12px;
    }}
    .btn-rota {{
      width: 100%;
      margin-top: 10px;
      padding: 7px 10px;
      border-radius: 6px;
      border: none;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
    }}
    #btn-tracar-rota {{
      background: #2f81f7;
      color: #fff;
    }}
    #btn-walkthrough {{
      background: #238636;
      color: #fff;
    }}
    #btn-parar-walk {{
      background: #5c2124;
      color: #ffdcd7;
      display: none;
    }}
    #resumo-rota {{
      margin-top: 10px;
      padding: 8px;
      border-radius: 6px;
      background: rgba(47, 129, 247, 0.12);
      border: 1px solid rgba(47, 129, 247, 0.35);
      line-height: 1.45;
      display: none;
    }}
    #mira {{
      display: none;
      position: absolute;
      top: 50%;
      left: 50%;
      width: 12px;
      height: 12px;
      transform: translate(-50%, -50%);
      pointer-events: none;
    }}
    #mira::before, #mira::after {{
      content: '';
      position: absolute;
      background: rgba(255, 255, 255, 0.85);
    }}
    #mira::before {{ left: 5px; top: 0; width: 2px; height: 12px; }}
    #mira::after {{ top: 5px; left: 0; height: 2px; width: 12px; }}

    #paleta-blocos {{
      display: none;
      position: absolute;
      bottom: 44px;
      left: 50%;
      transform: translateX(-50%);
      max-width: 96vw;
      overflow-x: auto;
      gap: 6px;
      background: rgba(17, 22, 29, 0.94);
      padding: 8px 10px;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.16);
      align-items: center;
      flex-wrap: nowrap;
      z-index: 10;
    }}
    #paleta-blocos.visivel {{
      display: flex;
    }}
    .btn-bloco {{
      background: #1f2937;
      color: #e6edf3;
      border: 2px solid transparent;
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
    }}
    .btn-bloco.selecionado {{
      border-color: #3fb950;
      background: #243b2a;
    }}
    .btn-acao-paleta {{
      background: #21262d;
      color: #c9d1d9;
      border: 1px solid rgba(255, 255, 255, 0.18);
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      white-space: nowrap;
    }}
    #btn-limpar-blocos {{
      background: #5c2124;
      color: #ffdcd7;
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
    }}
    #contador-blocos {{
      color: #8b949e;
      font-size: 12px;
      white-space: nowrap;
    }}
    #legenda {{
      position: absolute;
      bottom: 8px;
      left: 12px;
      display: flex;
      gap: 10px;
      background: rgba(17, 22, 29, 0.85);
      color: #e6edf3;
      padding: 5px 10px;
      border-radius: 8px;
      font-size: 11px;
      border: 1px solid rgba(255, 255, 255, 0.12);
    }}
    .dot {{
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 2px;
      margin-right: 4px;
      vertical-align: middle;
    }}
    @media (max-width: 768px) {{
      #controles-modo {{
        top: 8px;
        right: 8px;
        left: 8px;
        justify-content: space-between;
        flex-wrap: wrap;
      }}
      #controles-modo button {{
        flex: 1 1 auto;
        padding: 8px 6px;
        font-size: 11px;
      }}
      #info {{
        display: none;
      }}
    }}
  </style>
  <script type="importmap">
    {{
      "imports": {{
        "three": "https://cdn.jsdelivr.net/npm/three@0.169.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.169.0/examples/jsm/"
      }}
    }}
  </script>
</head>
<body>
  <div id="cena-container">
    <div id="info">
      <strong>Campus IFCE 3D (Órbita)</strong><br />
      Arraste para girar · Scroll para zoom · Botão direito para mover
    </div>

    <div id="ficha-bloco"></div>

    <!-- Botão Tela Cheia -->
    <button id="btn-fullscreen" style="
      position: absolute;
      top: 12px;
      left: 12px;
      background: #238636;
      color: #fff;
      border: none;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: bold;
      cursor: pointer;
      z-index: 999;
      display: flex;
      align-items: center;
      gap: 6px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.4);
    ">
      <span>📱</span> <strong>TELA CHEIA</strong>
    </button>

   <!-- Controles de modo (apenas UM bloco) -->
<div id="controles-modo">
  <button id="btn-orbita" class="ativo">Órbita</button>
  <button id="btn-montar">Montar</button>
  <button id="btn-rotas">Rotas &amp; Cutscene</button>
  <button id="btn-criativo">Andar (WASD)</button>
  <button id="btn-visao" style="background: #0284c7; border-color: #38bdf8;">
    📐 Isométrica
  </button>
  <button id="btn-mapa-ac" style="background:#1f2937; color:#fff; border:1px solid #3fb950;">
    🗺️ MAPA (M)
  </button>
</div>

<!-- Modal do Mapa fora de #controles-modo -->
<div id="modal-mapa-ac" style="display:none; position:fixed; inset:0; background:rgba(10,14,20,0.92); z-index:10000; align-items:center; justify-content:center; flex-direction:column;">
  <canvas id="canvas-mapa-ac" width="420" height="420" style="border:2px solid #38bdf8; border-radius:12px; background:#0d1117; cursor:crosshair;"></canvas>
  <div style="color:#e6edf3; font-size:12px; margin-top:10px;">
    Clique no mapa para marcar um destino (Waypoint) · Pressione <strong>M</strong> ou <strong>Esc</strong> para fechar
  </div>
</div>

    <div id="painel-rotas">
      <strong>🗺️ Navegação Interna (Estilo Maps)</strong>
      <label for="sel-origem">Origem</label>
      <select id="sel-origem"></select>

      <label for="sel-destino">Destino</label>
      <select id="sel-destino"></select>

      <label for="sel-andar">Andar do Destino</label>
      <select id="sel-andar">
        <option value="0">Térreo (0º)</option>
        <option value="1">1º Andar (Escada/Elevador)</option>
        <option value="2">2º Andar (Escada/Elevador)</option>
        <option value="3">3º Andar (Escada/Elevador)</option>
        <option value="4">4º Andar (Escada/Elevador)</option>
        <option value="5">5º Andar (Escada/Elevador)</option>
      </select>

      <button id="btn-tracar-rota" class="btn-rota">Traçar Rota</button>
      <button id="btn-walkthrough" class="btn-rota">▶ Reproduzir Walkthrough</button>
      <button id="btn-parar-walk" class="btn-rota">■ Parar Cutscene</button>

      <div id="resumo-rota"></div>
    </div>

    <div id="mira"></div>

    <div id="paleta-blocos">
      <div id="lista-botoes-blocos" style="display:flex; gap:6px; align-items:center;"></div>
      <button id="btn-auto-montar" class="btn-acao-paleta">Auto-Montar Campus</button>
      <button id="btn-limpar-blocos">Limpar</button>
      <span id="contador-blocos">0/24 setores</span>
    </div>

    <div id="legenda">
      <span><i class="dot" style="background:#3fb950"></i>Encaixe sugerido</span>
      <span><i class="dot" style="background:#2f81f7"></i>Rota caminhável</span>
      <span><i class="dot" style="background:#f0b429"></i>Escada / Elevador</span>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
    import {{ PointerLockControls }} from 'three/addons/controls/PointerLockControls.js';

    const cenaDados = {cena_json};
    const mostrarParedesBase = {mostrar_paredes_js};

    const container = document.getElementById('cena-container');
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#1a222d');

    const camera = new THREE.PerspectiveCamera(
      60,
      container.clientWidth / container.clientHeight,
      0.2,
      1500
    );

    import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';
    const modelosGLB = {modelos_glb_json};
    const gltfLoader = new GLTFLoader();

    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.maxPolarAngle = Math.PI / 2 - 0.02;
    renderer.localClippingEnabled = true;
    // Plano apontando para baixo (mantém tudo ABAIXO de y = 3.2m quando ativo)
    const planoCorte = new THREE.Plane(new THREE.Vector3(0, -1, 0), 3.2);

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x3b4856, 1.25);
    hemiLight.position.set(0, 140, 0);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.95);
    dirLight.position.set(90, 160, 80);
    scene.add(dirLight);

    const grid = new THREE.GridHelper(260, 65, 0x3b4856, 0x26303d);
    grid.position.y = -0.02;
    scene.add(grid);

    const grupoCampus = new THREE.Group();
    scene.add(grupoCampus);

    const matPiso = new THREE.MeshStandardMaterial({{ color: 0x3d4d44, roughness: 0.95, side: THREE.DoubleSide }});
    for (const piso of cenaDados.pisos || []) {{
      const pts = piso.contorno || [];
      if (pts.length < 3) continue;
      const shape = new THREE.Shape();
      shape.moveTo(pts[0][0], -pts[0][2]);
      for (let i = 1; i < pts.length; i++) {{
        shape.lineTo(pts[i][0], -pts[i][2]);
      }}
      const geom = new THREE.ShapeGeometry(shape);
      const mesh = new THREE.Mesh(geom, matPiso);
      mesh.rotation.x = -Math.PI / 2;
      mesh.position.y = pts[0][1] + 0.01;
      grupoCampus.add(mesh);
    }}

    if (mostrarParedesBase) {{
      const matParede = new THREE.MeshStandardMaterial({{ color: 0xd9d4c7, roughness: 0.85 }});
      for (const w of cenaDados.paredes || []) {{
        const mesh = new THREE.Mesh(
          new THREE.BoxGeometry(Math.max(w.comprimento || 0, 0.1), Math.max(w.altura || 3.0, 0.2), Math.max(w.espessura || 0.15, 0.05)),
          matParede
        );
        mesh.position.set(w.centro[0], w.centro[1], w.centro[2]);
        mesh.rotation.y = -w.angulo_y;
        grupoCampus.add(mesh);
      }}
    }}

    const box = new THREE.Box3().setFromObject(grupoCampus);
    const center = new THREE.Vector3();
    box.getCenter(center);
    if (!isFinite(center.x)) center.set(0, 0, 0);

    camera.position.set(center.x + 85, 85, center.z + 105);
    controls.target.copy(center);
    controls.update();       

    {js_criativo}

    // =====================================================
    // BASE LIMPA DO CAMPUS (Com mapa_campus.png em Base64)
    // =====================================================
    const grupoBaseLimpa = new THREE.Group();
    scene.add(grupoBaseLimpa);

    const mapaDataUrl = "{mapa_data_url}";
    console.log("Tamanho do mapa Base64:", mapaDataUrl.length);

    const matTerreno = new THREE.MeshBasicMaterial({{
      color: 0xffffff,
      side: THREE.DoubleSide,
    }});

    if (mapaDataUrl && mapaDataUrl.length > 100) {{
      const img = new Image();
      img.onload = () => {{
        const texMapa = new THREE.Texture(img);
        texMapa.colorSpace = THREE.SRGBColorSpace;
        texMapa.needsUpdate = true;
        matTerreno.map = texMapa;
        matTerreno.needsUpdate = true;
        console.log("Mapa do campus carregado com sucesso!", img.width, "x", img.height);
      }};
      img.onerror = (err) => console.error("Erro ao carregar imagem Base64:", err);
      img.src = mapaDataUrl;
    }} else {{
      console.warn("mapa_campus.png NÃO foi encontrado pelo Python! Usando cor sólida.");
      matTerreno.color.setHex(0x26323a);
    }}

    // Ajuste fino de escala e posição
    const MAPA_LARGURA  = 220;
    const MAPA_ALTURA   = 220;
    const MAPA_ROT_Y    = Math.PI; // Mude para 0 se ficar de cabeça para baixo
    const MAPA_OFFSET_X = 0;
    const MAPA_OFFSET_Z = 0;

    const baseTerreno = new THREE.Mesh(
      new THREE.PlaneGeometry(MAPA_LARGURA, MAPA_ALTURA),
      matTerreno
    );
    baseTerreno.rotation.x = -Math.PI / 2;
    baseTerreno.rotation.z = MAPA_ROT_Y;
    baseTerreno.position.set(center.x + MAPA_OFFSET_X, -0.01, center.z + MAPA_OFFSET_Z);
    grupoBaseLimpa.add(baseTerreno);

    // =====================================================
    // 6 PAVIMENTOS (0º Térreo ao 5º Andar) + VIAS ESPECÍFICAS
    // =====================================================
    const P_ANDAR = 3.2;
    const TOTAL_ANDARES = 6; // 0, 1, 2, 3, 4, 5
    const grupoAndaresVias = [];

    const matViaHorizontal = new THREE.MeshStandardMaterial({{ color: 0x6ee7b7, roughness: 0.65 }}); // Verde
    const matViaVertical   = new THREE.MeshStandardMaterial({{ color: 0xef4444, roughness: 0.65 }}); // Vermelho
    const matEscadaAzul    = new THREE.MeshStandardMaterial({{
      color: 0x2563eb, roughness: 0.35, metalness: 0.15, transparent: true, opacity: 0.88
    }});

    const addViaH = (andar, x, z, largura, espessura = 1.4) => {{
      const y = andar * P_ANDAR + 0.10;
      const m = new THREE.Mesh(new THREE.BoxGeometry(largura, 0.12, espessura), matViaHorizontal);
      m.position.set(center.x + x, y, center.z + z);
      grupoAndaresVias[andar].add(m);
    }};

    const addViaV = (andar, x, z, comprimento, espessura = 1.4) => {{
      const y = andar * P_ANDAR + 0.11;
      const m = new THREE.Mesh(new THREE.BoxGeometry(espessura, 0.14, comprimento), matViaVertical);
      m.position.set(center.x + x, y, center.z + z);
      grupoAndaresVias[andar].add(m);
    }};

    for (let a = 0; a < TOTAL_ANDARES; a++) {{
      const g = new THREE.Group();
      g.name = `vias_andar_${{a}}`;
      scene.add(g);
      grupoAndaresVias.push(g);
    }}

    // --- TÉRREO (0º): malha completa ---
    addViaH(0, 29, -32, 38);
    addViaH(0, -1, -22, 22);
    addViaH(0, 36, -24, 12);
    addViaH(0, -19, -11, 106);
    addViaH(0, -11, -6, 74);
    addViaH(0, -29, -1, 38);
    addViaH(0, 24, -1, 20);
    addViaH(0, 18, 16, 72);
    addViaH(0, -40, 26, 12);
    addViaH(0, 6, 34, 132);

    addViaV(0, -48, -5.5, 11);
    addViaV(0, -30, -20.5, 19);
    addViaV(0, -14, -20.5, 19);
    addViaV(0, -12, -3, 78);
    addViaV(0, -32, 24, 20);
    addViaV(0, 12, -8, 48);
    addViaV(0, 34, -10, 52);
    addViaV(0, 52, 4, 24);

    // --- CONSTRUÇÃO CIVIL (b7): linha longitudinal no 0º e 1º ---
    addViaH(0, 30, -38, 34);
    addViaH(1, 30, -38, 34);

    // --- BLOCO AO REDOR DA PISCINA (b1 / b23 / corredores próximos): 0º e 1º ---
    addViaH(1, -10, -6, 74);   // Telemática / Biblioteca (b23)
    addViaH(1, -29, -1, 32);   // Química (b20)
    addViaH(1, 14, 24, 58);    // Auditórios / ADM (b1)
    addViaV(1, -12, 6, 34);    // Ligação lateral oeste da piscina
    addViaV(1, 12, 6, 34);     // Ligação lateral leste da piscina

    // --- ELETROTÉCNICA (b9): via central do 0º ao 3º ---
    for (let a = 0; a <= 3; a++) {{
      addViaH(a, 42, -26, 15);
    }}

    // --- BLOCO VERMELHO / CENTRAL (b6): corredor do 1º ao 4º ---
    for (let a = 1; a <= 4; a++) {{
      addViaH(a, 24, 12, 16);
    }}

    // --- BLOCO DA PESQUISA (b2): linha central do 1º ao 5º ---
    for (let a = 1; a <= 5; a++) {{
      addViaH(a, 22, -26, 15);
    }}

    // --- BLOCO DIDÁTICO EM H (b3): 2 corredores na face interna do H do 2º ao 5º ---
    for (let a = 2; a <= 5; a++) {{
      addViaV(a, -7, -22, 22);  // face interna esquerda do H
      addViaV(a,  3, -22, 22);  // face interna direita do H
      addViaH(a, -2, -22, 10);  // travessa central ligando os dois braços do H
    }}

    // --- CAIXAS DE ESCADA / ELEVADOR (AZUL) ATRAVESSANDO ATÉ O TOPO DE CADA BLOCO ---
    const grupoEscadasElevadores = new THREE.Group();
    grupoEscadasElevadores.name = 'escadas_elevadores_azuis';
    scene.add(grupoEscadasElevadores);

    const addEscadaElevador = (x, z, pavimentos = 6, w = 2.6, d = 2.6) => {{
      const h = pavimentos * P_ANDAR;
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), matEscadaAzul);
      m.position.set(center.x + x, h / 2, center.z + z);
      m.userData = {{ tipo: 'elevador_escada', x: center.x + x, z: center.z + z, maxAndar: pavimentos - 1 }};
      grupoEscadasElevadores.add(m);
    }};

    addEscadaElevador(30, -37, 2);   // Construção Civil (0º–1º)
    addEscadaElevador(-2, -22, 6);   // Bloco em H (0º–5º)
    addEscadaElevador(22, -26, 6);   // Bloco da Pesquisa (0º–5º)
    addEscadaElevador(42, -26, 4);   // Eletrotécnica (0º–3º)
    addEscadaElevador(24, 12, 5);    // Bloco Vermelho / Central (0º–4º)
    addEscadaElevador(-38, -6, 2);   // Telemática oeste (0º–1º)
    addEscadaElevador(-2, -6, 2);    // Telemática centro (0º–1º)
    addEscadaElevador(36, -6, 4);    // Mecânica (0º–3º)
    addEscadaElevador(0, 26, 2);     // Auditório / ADM (0º–1º)
    addEscadaElevador(30, 26, 2);    // Auditório / ADM leste (0º–1º)

   let andarAtual = 0;
   function irParaAndar(novoAndar) {{
     andarAtual = Math.max(0, Math.min(TOTAL_ANDARES - 1, novoAndar));
     grupoEstudante.position.y = andarAtual * P_ANDAR;
     grupoAndaresVias.forEach((g, idx) => {{ g.visible = (idx === andarAtual); }});
     if (modoAtivo === 'criativo') {{
       aplicarCortePredios(true, (andarAtual + 1) * P_ANDAR + 0.25);
     }}
   }}

   // Deixa apenas o Térreo (0º) visível no carregamento inicial, sem tocar no grupoEstudante
   grupoAndaresVias.forEach((g, idx) => {{ g.visible = (idx === 0); }});

    // =====================================================
    // CATÁLOGO OFICIAL — 24 SETORES COM GABARITO E ENCAIXE
    // =====================================================
    const P = 3.2;
    const CATALOGO_BLOCOS = {{
      b1:  {{ num: '1',  nome: 'Auditórios / Setores ADM',        w: 62, d: 24, maxPav: 2, cor: 0x9b9bc7, sx: 14,  sz: 24,  forma: 'h_adm',         desc: '2 pav. em forma de H deslocado' }},
      b2:  {{ num: '2',  nome: 'Bloco da Pesquisa',               w: 16, d: 10, maxPav: 5, cor: 0xa2d49a, sx: 22,  sz: -26, forma: 'pilotis_torre', desc: 'Pilotis + caixa de escada + 5 pavimentos' }},
      b3:  {{ num: '3',  nome: 'Bloco de Salas e Estacionamento', w: 22, d: 24, maxPav: 5, cor: 0xe6a8a3, sx: -2,  sz: -22, forma: 'estac_h',       desc: 'Térreo + 1º estac., do 2º ao 5º salas em H' }},
      b4:  {{ num: '4',  nome: 'Bloco Teatro',                    w: 10, d: 10, maxPav: 2, cor: 0x6dc7e0, sx: -52, sz: 28,  forma: 'parcial_sup',   desc: 'Parte térreo e parte 1º pavimento' }},
      b5:  {{ num: '5',  nome: 'Casa de Artes',                   w: 14, d: 16, maxPav: 2, cor: 0x26b5c4, sx: -42, sz: 18,  forma: 'parcial_sup',   desc: 'Parte térreo e parte 1º andar superior' }},
      b6:  {{ num: '6',  nome: 'Central',                         w: 18, d: 14, maxPav: 4, cor: 0xc93b3b, sx: 24,  sz: 12,  forma: 'padrao',        desc: '4 andares' }},
      b7:  {{ num: '7',  nome: 'Construção Civil',                w: 36, d: 9,  maxPav: 2, cor: 0x6488b8, sx: 30,  sz: -38, forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b8:  {{ num: '8',  nome: 'CSS (Serviço de Saúde)',          w: 16, d: 6,  maxPav: 1, cor: 0x4b8f6a, sx: -42, sz: 6,   forma: 'padrao',        desc: 'Somente térreo' }},
      b9:  {{ num: '9',  nome: 'Eletrotécnica',                   w: 16, d: 10, maxPav: 3, cor: 0xd9d259, sx: 42,  sz: -26, forma: 'padrao',        desc: 'Térreo + 2 pavimentos' }},
      b10: {{ num: '10', nome: 'Ginásio / DEMEL / Patrimônio',    w: 16, d: 24, maxPav: 2, cor: 0x87567d, sx: -24, sz: 18,  forma: 'ginasio_arco',  desc: 'Pé-direito duplo + arco esportivo' }},
      b11: {{ num: '11', nome: 'Incubadora',                      w: 6,  d: 6,  maxPav: 1, cor: 0x709652, sx: 18,  sz: 3,   forma: 'padrao',        desc: 'Somente térreo' }},
      b12: {{ num: '12', nome: 'Lab. Asfalto',                    w: 6,  d: 10, maxPav: 1, cor: 0xc4565e, sx: 53,  sz: -26, forma: 'padrao',        desc: 'Somente térreo' }},
      b13: {{ num: '13', nome: 'Lab. Fotovoltaica',               w: 8,  d: 6,  maxPav: 1, cor: 0xdf9b7a, sx: 26,  sz: -16, forma: 'padrao',        desc: 'Somente térreo' }},
      b14: {{ num: '14', nome: 'Marcenaria / Almoxarifado',       w: 8,  d: 26, maxPav: 2, cor: 0xcbe089, sx: 58,  sz: 4,   forma: 'mezanino',      desc: 'Térreo com mezanino' }},
      b15: {{ num: '15', nome: 'Mecânica',                        w: 18, d: 30, maxPav: 4, cor: 0x0f914f, sx: 44,  sz: -2,  forma: 'mecanica',      desc: 'Térreo + 2 mezaninos + centro 4 andares' }},
      b16: {{ num: '16', nome: 'Mini Refeitório',                 w: 5,  d: 8,  maxPav: 1, cor: 0x9e9e9e, sx: -52, sz: -4,  forma: 'padrao',        desc: 'Somente térreo' }},
      b17: {{ num: '17', nome: 'Multimeios',                      w: 10, d: 6,  maxPav: 1, cor: 0x8c5a4a, sx: 44,  sz: 17,  forma: 'padrao',        desc: 'Somente térreo' }},
      b18: {{ num: '18', nome: 'Piscina',                         w: 14, d: 10, maxPav: 1, cor: 0x008fd5, sx: -2,  sz: 12,  forma: 'piscina',       desc: 'Lâmina d\\'água (térreo)' }},
      b19: {{ num: '19', nome: 'Poliesportivo',                   w: 24, d: 24, maxPav: 2, cor: 0xd4d4d4, sx: -42, sz: -22, forma: 'poli_arco',     desc: 'Quadra em arco + bloco 2 andares' }},
      b20: {{ num: '20', nome: 'Química',                         w: 32, d: 6,  maxPav: 2, cor: 0x8ec441, sx: -32, sz: 0,   forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b21: {{ num: '21', nome: 'Refeitório',                      w: 14, d: 22, maxPav: 1, cor: 0xe6be57, sx: -22, sz: -22, forma: 'arco_alto',     desc: 'Térreo alto com cobertura em arco' }},
      b22: {{ num: '22', nome: 'Relações Empresariais',           w: 6,  d: 6,  maxPav: 2, cor: 0xbf4d4d, sx: 24,  sz: 3,   forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b23: {{ num: '23', nome: 'Telemática / Biblioteca / Tur.',  w: 76, d: 8,  maxPav: 2, cor: 0xe6dbb5, sx: -10, sz: -6,  forma: 'padrao',        desc: 'Térreo + 1º andar superior', 
      
              b24: {{ num: '24', nome: 'Outros Blocos',                   w: 10, d: 10, maxPav: 1, cor: 0x6b4739, sx: -62, sz: -24, forma: 'padrao',        desc: 'Guaritas, depósitos, vestiários e garagem' }},
      arvore: {{ num: '🌳', nome: 'Árvore',                       w: 2.5, d: 2.5, maxPav: 1, cor: 0x2f6b2f, sx: null, sz: null, forma: 'arvore', desc: 'Vegetação para arborizar o pátio' }},
    }};

    // =====================================================
    // FATIADOR AUTOMÁTICO DE SALAS (aprox. 6m x 7m)
    // =====================================================
    function fatiarBlocoEmSalas(spec) {{
      if (spec.forma === 'arvore' || spec.forma === 'piscina') return [];

      // Escolhe a menor dimensão como a "largura fixa" da fatia (entre 6 e 7m)
      // e divide a maior dimensão em N fatias próximas de 7m
      const menorEhD = spec.d <= spec.w;
      const comprimentoMaior = menorEhD ? spec.w : spec.d;
      const larguraMenor = menorEhD ? spec.d : spec.w;

      // Calcula quantas fatias cabem na maior dimensão (alvo ~7m, mínimo 1)
      const alvoFatia = 7.0;
      const nFatias = Math.max(1, Math.round(comprimentoMaior / alvoFatia));
      const tamFatia = comprimentoMaior / nFatias;

      const salasGeradas = [];
      for (let andar = 0; andar < spec.maxPav; andar++) {{
        for (let i = 0; i < nFatias; i++) {{
          // Centro da fatia relativo ao centro do bloco
          const offsetMaior = -comprimentoMaior / 2 + tamFatia * (i + 0.5);
          const ox = menorEhD ? offsetMaior : 0;
          const oz = menorEhD ? 0 : offsetMaior;
          const sw = menorEhD ? tamFatia : larguraMenor;
          const sd = menorEhD ? larguraMenor : tamFatia;

          const prefixo = andar === 0 ? 'T' : `S${{andar}}`;
          const numSala = String(i + 1).padStart(2, '0');

          salasGeradas.push({{
            codigo: `${{prefixo}}-${{numSala}}`,
            andar,
            nome: `Sala ${{prefixo}}-${{numSala}}`,
            acao: 'explorar',
            desc: `${{sw.toFixed(1)}}m × ${{sd.toFixed(1)}}m`,
            // Dimensões e posição local dentro do bloco (pronto para renderizar 3D ou no mapa)
            ox: Number(ox.toFixed(2)),
            oz: Number(oz.toFixed(2)),
            w: Number(sw.toFixed(2)),
            d: Number(sd.toFixed(2)),
          }});
        }}
      }}
      return salasGeradas;
    }}

    // Aplica o fatiamento em todos os blocos que ainda não têm `salas` definidas manualmente
    Object.values(CATALOGO_BLOCOS).forEach((spec) => {{
      if (!spec.salas || spec.salas.length === 0) {{
        spec.salas = fatiarBlocoEmSalas(spec);
      }}
    }});

    // Log para você analisar os resultados no Console do navegador (F12)
    console.table(
      Object.entries(CATALOGO_BLOCOS)
        .filter(([, s]) => s.forma !== 'arvore' && s.forma !== 'piscina')
        .map(([chave, s]) => ({{
          bloco: chave,
          nome: s.nome,
          dimensao: `${{s.w}}×${{s.d}}m`,
          andares: s.maxPav,
          salasPorAndar: Math.round(s.salas.length / s.maxPav),
          totalSalas: s.salas.length,
          exemploSala: s.salas[0] ? `${{s.salas[0].w}}×${{s.salas[0].d}}m` : '-'
        }}))
    );

              
    // =====================================================
    // APROPRIAÇÃO DE NOMES (Sobrescreve só o que você já sabe)
    // =====================================================
    const NOMES_SALAS = {{
      b23: {{
        'T-01': {{ nome: 'Biblioteca Central', acao: 'ler', desc: 'Acervo e mesas de estudo' }},
        'S1-04': {{ nome: 'Lab. de Telemática', acao: 'estudar', desc: 'Computadores e redes' }},
      }},
      b21: {{
        'T-01': {{ nome: 'Refeitório', acao: 'comer', desc: 'Almoço e lanche' }},
      }},
    }};

    Object.entries(NOMES_SALAS).forEach(([blocoId, mapaSalas]) => {{
      const bloco = CATALOGO_BLOCOS[blocoId];
      if (!bloco || !bloco.salas) return;
      bloco.salas.forEach((sala) => {{
        const custom = mapaSalas[sala.codigo];
        if (custom) Object.assign(sala, custom);
      }});
    }});          

    let tipoSelecionado = 'b1';
    let rotacaoAtual = 0;
    const SNAP_GRID = 2;
    const SNAP_RAIO_ALVO = 10;

    const grupoBlocos = new THREE.Group();
    const grupoAlvos = new THREE.Group();
    scene.add(grupoAlvos);
    scene.add(grupoBlocos);

    const planoChao = new THREE.Mesh(
      new THREE.PlaneGeometry(1000, 1000),
      new THREE.MeshBasicMaterial({{ visible: false }})
    );
    planoChao.rotation.x = -Math.PI / 2;
    scene.add(planoChao);

    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    const mapaAlvos = {{}};
    Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{
      if (spec.sx === null || spec.sz === null) return;
      const g = new THREE.PlaneGeometry(spec.w, spec.d);
      const m = new THREE.MeshBasicMaterial({{
        color: spec.cor,
        transparent: true,
        opacity: 0.14,
        side: THREE.DoubleSide,
      }});
      const alvo = new THREE.Mesh(g, m);
      alvo.rotation.x = -Math.PI / 2;
      alvo.position.set(center.x + spec.sx, 0.05, center.z + spec.sz);

      const borda = new THREE.LineSegments(
        new THREE.EdgesGeometry(new THREE.BoxGeometry(spec.w, 0.1, spec.d)),
        new THREE.LineBasicMaterial({{ color: spec.cor, transparent: true, opacity: 0.55 }})
      );
      borda.position.set(center.x + spec.sx, 0.08, center.z + spec.sz);

      grupoAlvos.add(alvo, borda);
      mapaAlvos[chave] = {{ alvo, borda }};
    }});
    grupoAlvos.visible = false;

    function destacarAlvoSelecionado() {{
      Object.entries(mapaAlvos).forEach(([chave, obj]) => {{
        const ativo = chave === tipoSelecionado;
        obj.alvo.material.opacity = ativo ? 0.42 : 0.12;
        obj.alvo.material.color.setHex(ativo ? 0x3fb950 : CATALOGO_BLOCOS[chave].cor);
        obj.borda.material.opacity = ativo ? 1.0 : 0.45;
        obj.borda.material.color.setHex(ativo ? 0x3fb950 : CATALOGO_BLOCOS[chave].cor);
      }});
    }}

    function aplicarCortePredios(ativo, alturaY = 3.2) {{
      planoCorte.constant = alturaY;
      grupoBlocos.traverse((obj) => {{
        if (obj.isMesh && obj.material) {{
          obj.material.clippingPlanes = ativo ? [planoCorte] : [];
          obj.material.side = ativo ? THREE.DoubleSide : THREE.FrontSide;
          obj.material.needsUpdate = true;
        }}
      }});
    }}

    function criarGeometriaBloco(tipo, pavimentos) {{
      const spec = CATALOGO_BLOCOS[tipo];
      const grupo = new THREE.Group();
      if (modelosGLB[tipo]) {{
        gltfLoader.load(modelosGLB[tipo], (gltf) => {{
          const modelo = gltf.scene;
          // Opcional: ajuste fino se o Revit vier rotacionado ou fora de escala
          // modelo.scale.set(1, 1, 1);
          // modelo.rotation.y = 0;
          grupo.add(modelo);
        }});
        grupo.userData = {{ tipo, pavimentos: spec.maxPav, ehRevit: true }};
        return grupo;
      }}      
      const mat = new THREE.MeshStandardMaterial({{ color: spec.cor, roughness: 0.62 }});
      const matConcreto = new THREE.MeshStandardMaterial({{ color: 0xb0b8c1, roughness: 0.85 }});
      const matArco = new THREE.MeshStandardMaterial({{ color: 0xe6edf3, roughness: 0.45, metalness: 0.15 }});
      const pav = Math.max(1, Math.min(pavimentos, spec.maxPav));

      const addBox = (w, h, d, x, y, z, material = mat) => {{
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
        mesh.position.set(x, y + h / 2, z);
        grupo.add(mesh);
      }};

      if (spec.forma === 'arvore') {{
        const tronco = new THREE.Mesh(
          new THREE.CylinderGeometry(0.35, 0.45, 2.2, 8),
          new THREE.MeshStandardMaterial({{ color: 0x6b4423, roughness: 0.9 }})
        );
        tronco.position.y = 1.1;
        const copa = new THREE.Mesh(new THREE.ConeGeometry(2.2, 3.8, 8), mat);
        copa.position.y = 4.1;
        grupo.add(tronco, copa);
      }} else if (spec.forma === 'piscina') {{
        addBox(spec.w + 1.2, 0.3, spec.d + 1.2, 0, 0, 0, matConcreto);
        addBox(spec.w, 0.45, spec.d, 0, 0, 0, mat);
      }} else if (spec.forma === 'pilotis_torre') {{
        for (const px of [-spec.w * 0.38, 0, spec.w * 0.38]) {{
          for (const pz of [-spec.d * 0.35, spec.d * 0.35]) {{
            addBox(0.9, P, 0.9, px, 0, pz, matConcreto);
          }}
        }}
        addBox(3.5, P * pav, 4.0, -spec.w * 0.32, 0, spec.d * 0.2, matConcreto);
        if (pav > 1) addBox(spec.w, P * (pav - 1), spec.d, 0, P, 0, mat);
      }} else if (spec.forma === 'estac_h') {{
        const pavEstac = Math.min(pav, 2);
        addBox(spec.w, P * pavEstac, spec.d, 0, 0, 0, matConcreto);
        if (pav > 2) {{
          const altSalas = P * (pav - 2);
          const yBase = P * 2;
          addBox(6, altSalas, spec.d, -spec.w / 2 + 3, yBase, 0, mat);
          addBox(6, altSalas, spec.d,  spec.w / 2 - 3, yBase, 0, mat);
          addBox(spec.w - 12, altSalas, 5, 0, yBase, 0, mat);
        }}
      }} else if (spec.forma === 'h_adm') {{
        const h = P * pav;
        addBox(spec.w, h, 8, 0, 0, 3, mat);
        addBox(7, h, spec.d, -22, 0, -4, mat);
        addBox(6, h, spec.d * 0.85, 6, 0, -5, mat);
      }} else if (spec.forma === 'parcial_sup') {{
        addBox(spec.w, P, spec.d, 0, 0, 0, mat);
        if (pav >= 2) addBox(spec.w * 0.62, P, spec.d * 0.62, -spec.w * 0.14, P, -spec.d * 0.12, mat);
      }} else if (spec.forma === 'ginasio_arco') {{
        addBox(spec.w, P * 2.1, spec.d * 0.72, 0, 0, 3, mat);
        addBox(spec.w, P * pav, spec.d * 0.28, 0, 0, -spec.d * 0.36, mat);
        const cyl = new THREE.Mesh(
          new THREE.CylinderGeometry(spec.w / 2, spec.w / 2, spec.d * 0.72, 18, 1, false, 0, Math.PI),
          matArco
        );
        cyl.rotation.x = Math.PI / 2;
        cyl.scale.set(1, 0.4, 1);
        cyl.position.set(0, P * 2.1, 3);
        grupo.add(cyl);
      }} else if (spec.forma === 'poli_arco') {{
        addBox(spec.w * 0.65, P * 2.1, spec.d, -spec.w * 0.17, 0, 0, mat);
        const cyl = new THREE.Mesh(
          new THREE.CylinderGeometry(spec.w * 0.33, spec.w * 0.33, spec.d, 18, 1, false, 0, Math.PI),
          matArco
        );
        cyl.rotation.x = Math.PI / 2;
        cyl.scale.set(1, 0.42, 1);
        cyl.position.set(-spec.w * 0.17, P * 2.1, 0);
        grupo.add(cyl);
        addBox(spec.w * 0.32, P * pav, spec.d * 0.85, spec.w * 0.33, 0, 0, mat);
      }} else if (spec.forma === 'arco_alto') {{
        addBox(spec.w, P * 2.0, spec.d, 0, 0, 0, mat);
        const cyl = new THREE.Mesh(
          new THREE.CylinderGeometry(spec.w / 2, spec.w / 2, spec.d, 18, 1, false, 0, Math.PI),
          matArco
        );
        cyl.rotation.x = Math.PI / 2;
        cyl.scale.set(1, 0.42, 1);
        cyl.position.set(0, P * 2.0, 0);
        grupo.add(cyl);
      }} else if (spec.forma === 'mezanino') {{
        addBox(spec.w, P, spec.d, 0, 0, 0, mat);
        if (pav >= 2) addBox(spec.w * 0.85, P * 0.75, spec.d * 0.35, 0, P, -spec.d * 0.25, mat);
      }} else if (spec.forma === 'mecanica') {{
        addBox(spec.w, P, spec.d, 0, 0, 0, mat);
        if (pav >= 2) {{
          addBox(spec.w * 0.45, P * 0.75, 7, -spec.w * 0.22, P, -9, mat);
          addBox(spec.w * 0.45, P * 0.75, 7,  spec.w * 0.22, P,  9, mat);
        }}
        if (pav >= 3) addBox(spec.w * 0.55, P * (pav - 1), 8, 0, P, 0, mat);
      }} else {{
        addBox(spec.w, P * pav, spec.d, 0, 0, 0, mat);
      }}

      // Frisos/lajes sutiles entre pavimentos para aspecto arquitetônico
      for (let i = 1; i < pav; i++) {{
        if (spec.forma === 'padrao' || spec.forma === 'h_adm' || spec.forma === 'pilotis_torre') {{
          const borda = new THREE.LineSegments(
            new THREE.EdgesGeometry(new THREE.BoxGeometry(spec.w + 0.08, 0.12, spec.d + 0.08)),
            new THREE.LineBasicMaterial({{ color: 0xffffff, transparent: true, opacity: 0.22 }})
          );
          borda.position.set(0, i * P, 0);
          grupo.add(borda);
        }}
      }}

      grupo.userData = {{ tipo, pavimentos: pav }};
      return grupo;
    }}

    // Auto-monta os 24 blocos logo na abertura para já exibir o campus completo
    function montarCampusCompleto() {{
      while (grupoBlocos.children.length > 0) grupoBlocos.remove(grupoBlocos.children[0]);
      Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{
        if (spec.sx === null || spec.sz === null) return;
        const bloco = criarGeometriaBloco(chave, spec.maxPav);
        bloco.position.set(center.x + spec.sx, 0, center.z + spec.sz);
        grupoBlocos.add(bloco);
      }});
      atualizarContador();
    }}

    let fantasma = null;
    function criarFantasma() {{
      if (fantasma) scene.remove(fantasma);
      const spec = CATALOGO_BLOCOS[tipoSelecionado];
      fantasma = criarGeometriaBloco(tipoSelecionado, spec.maxPav);
      fantasma.traverse((obj) => {{
        if (obj.isMesh && obj.material) {{
          obj.material = obj.material.clone();
          obj.material.transparent = true;
          obj.material.opacity = 0.45;
        }}
      }});
      fantasma.visible = (modoAtivo === 'montar');
      fantasma.rotation.y = rotacaoAtual;
      scene.add(fantasma);
      destacarAlvoSelecionado();
      mostrarFicha(tipoSelecionado, spec.maxPav, true);
    }}

    const fichaEl = document.getElementById('ficha-bloco');
    function mostrarFicha(tipo, pavAtual, ehPreview = false) {{
      const spec = CATALOGO_BLOCOS[tipo];
      if (!spec) return;
      fichaEl.style.display = 'block';
      fichaEl.innerHTML =
        `<strong>${{spec.num}} · ${{spec.nome}}</strong><br />` +
        `Pavimentos: <strong>${{pavAtual}} / ${{spec.maxPav}}</strong>` +
        (ehPreview ? ' (prévia)' : ' (clique no bloco p/ evoluir)') +
        `<br /><span style="color:#8b949e">${{spec.desc}}</span>`;
    }}

    function atualizarContador() {{
      const colocados = new Set(
        grupoBlocos.children.map(g => g.userData.tipo).filter(t => t && t !== 'arvore')
      );
      document.getElementById('contador-blocos').textContent =
        `${{colocados.size}}/24 setores`;
    }}

    const containerBotoes = document.getElementById('lista-botoes-blocos');
    Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{
      const btn = document.createElement('button');
      btn.className = 'btn-bloco' + (chave === tipoSelecionado ? ' selecionado' : '');
      btn.dataset.tipo = chave;
      const hex = '#' + spec.cor.toString(16).padStart(6, '0');
      btn.innerHTML = `<i class="dot" style="background:${{hex}}"></i><strong>${{spec.num}}</strong> ${{spec.nome}}`;
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.btn-bloco').forEach(b => b.classList.remove('selecionado'));
        btn.classList.add('selecionado');
        tipoSelecionado = chave;
        criarFantasma();
      }});
      containerBotoes.appendChild(btn);
    }});

    montarCampusCompleto();
    criarFantasma();
    {js_atmosfera}
    {js_mobile}

// =====================================================
    // ESTUDANTE NOVATO (Camisa Vermelha, Calça Verde)
    // =====================================================
    const grupoEstudante = new THREE.Group();

    const cabeca = new THREE.Mesh(
      new THREE.BoxGeometry(0.4, 0.4, 0.4),
      new THREE.MeshStandardMaterial({{ color: 0xffdbac }})
    );
    cabeca.position.y = 1.7;

    const cabelo = new THREE.Mesh(
      new THREE.BoxGeometry(0.42, 0.15, 0.42),
      new THREE.MeshStandardMaterial({{ color: 0x4a3728 }})
    );
    cabelo.position.set(0, 1.85, 0.02);

    const camisa = new THREE.Mesh(
      new THREE.BoxGeometry(0.55, 0.65, 0.32),
      new THREE.MeshStandardMaterial({{ color: 0xd9383a }})
    );
    camisa.position.y = 1.25;

    const pernaE = new THREE.Mesh(
      new THREE.BoxGeometry(0.2, 0.6, 0.2),
      new THREE.MeshStandardMaterial({{ color: 0x2e6b3e }})
    );
    pernaE.position.set(-0.13, 0.6, 0);
    const pernaD = pernaE.clone();
    pernaD.position.x = 0.13;

    const tenisE = new THREE.Mesh(
      new THREE.BoxGeometry(0.22, 0.12, 0.32),
      new THREE.MeshStandardMaterial({{ color: 0xeeeeee }})
    );
    tenisE.position.set(-0.13, 0.25, 0.05);
    const tenisD = tenisE.clone();
    tenisD.position.x = 0.13;

    const mochila = new THREE.Mesh(
      new THREE.BoxGeometry(0.38, 0.45, 0.16),
      new THREE.MeshStandardMaterial({{ color: 0x1e3a8a }})
    );
    mochila.position.set(0, 1.3, -0.2);

    grupoEstudante.add(cabeca, cabelo, camisa, pernaE, pernaD, tenisE, tenisD, mochila);
    grupoEstudante.userData = {{ pernaEsq: pernaE, pernaDir: pernaD, bracoEsq: null, bracoDir: null }};
    grupoEstudante.position.set(center.x, 0, center.z + 25);
    grupoEstudante.visible = false;
    scene.add(grupoEstudante);

    // Estado de teclas para mover o Estudante em QUALQUER câmera (Perspectiva ou Isométrica)
    const teclasEstudante = {{ w: false, a: false, s: false, d: false }};
    window.addEventListener('keydown', (e) => {{
      const k = e.key.toLowerCase();
      if (k in teclasEstudante) teclasEstudante[k] = true;
    }});
    window.addEventListener('keyup', (e) => {{
      const k = e.key.toLowerCase();
      if (k in teclasEstudante) teclasEstudante[k] = false;
    }});

    let yawCamera = 0;        // Rotação horizontal da câmera em Perspectiva
    let pitchCamera = 0.45;   // Inclinação vertical
    let arrastandoLook = false;
    let ultimoMouseX = 0, ultimoMouseY = 0;

    renderer.domElement.addEventListener('pointerdown', (e) => {{
      if (modoAtivo === 'criativo' && !visaoIsometrica && e.button === 0) {{
        arrastandoLook = true;
        ultimoMouseX = e.clientX;
        ultimoMouseY = e.clientY;
      }}
    }});
    window.addEventListener('pointerup', () => {{ arrastandoLook = false; }});
    window.addEventListener('pointermove', (e) => {{
      if (!arrastandoLook || visaoIsometrica) return;
      const dx = e.clientX - ultimoMouseX;
      const dy = e.clientY - ultimoMouseY;
      ultimoMouseX = e.clientX;
      ultimoMouseY = e.clientY;
      yawCamera -= dx * 0.006;
      pitchCamera = Math.max(0.15, Math.min(1.2, pitchCamera + dy * 0.005));
    }});

    // Garante que o boneco comece visível na Entrada Principal do térreo
    grupoEstudante.position.set(center.x - 12, 0, center.z + 36);
    grupoEstudante.scale.set(1.3, 1.3, 1.3); // Um pouco maior para ficar bem visível de cima

    // =====================================================
    // BOTÃO TELA CHEIA
    // =====================================================
    const btnFS = document.getElementById('btn-fullscreen');
    btnFS.addEventListener('click', () => {{
      const el = document.getElementById('cena-container');
      if (!document.fullscreenElement) {{
        el.requestFullscreen().catch(() => {{
          el.style.position = 'fixed';
          el.style.top = '0'; el.style.left = '0';
          el.style.width = '100vw'; el.style.height = '100vh';
          el.style.zIndex = '99999';
          btnFS.innerHTML = '<span>✕</span> <strong>SAIR</strong>';
        }});
        btnFS.innerHTML = '<span>✕</span> <strong>SAIR</strong>';
      }} else {{
        document.exitFullscreen();
        btnFS.innerHTML = '<span>📱</span> <strong>TELA CHEIA</strong>';
      }}
    }});

    document.addEventListener('fullscreenchange', () => {{
      const el = document.getElementById('cena-container');
      if (!document.fullscreenElement) {{
        el.style.position = 'relative';
        el.style.width = '100vw'; el.style.height = '{altura_px}px';
        btnFS.innerHTML = '<span>📱</span> <strong>TELA CHEIA</strong>';
      }}
      camera.aspect = el.clientWidth / el.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(el.clientWidth, el.clientHeight);
    }});

    // =====================================================
    // BOTÃO PERSPECTIVA / ISOMÉTRICA
    // =====================================================
    let visaoIsometrica = false;
    const btnVisao = document.getElementById('btn-visao');

    btnVisao.addEventListener('click', () => {
      visaoIsometrica = !visaoIsometrica;
      if (visaoIsometrica) {
        btnVisao.innerHTML = '👁️ Perspectiva';
        btnVisao.style.background = '#2563eb';
        camera.position.set(grupoEstudante.position.x + 18, 16, grupoEstudante.position.z + 18);
        camera.lookAt(grupoEstudante.position);
        controls.target.copy(grupoEstudante.position);
    
        // Ativa o corte apenas na visão isométrica
        aplicarCortePredios(true, (andarAtual + 1) * P_ANDAR + 0.25);
      } else {
        btnVisao.innerHTML = '📐 Isométrica';
        btnVisao.style.background = '#0284c7';
    
        // Desativa o corte na visão imersiva (de costas)
        aplicarCortePredios(false);
      }
    });

    // =====================================================
    // REDE DE ROTAS CAMINHÁVEIS (DIJKSTRA) + CUTSCENE
    // =====================================================
    const NOS_ROTA = {{
      // Acessos e pontos-chave
      entrada:   {{ nome: 'Entrada Principal',            x: -12, z: 36 }},
      c_sul_o:   {{ nome: 'Sul · Eixo Oeste',             x: -12, z: 34 }},
      c_sul_l:   {{ nome: 'Sul · Eixo Leste',             x: 12,  z: 34 }},
      c_adm_o:   {{ nome: 'ADM · Cruzamento Oeste',       x: -12, z: 16 }},
      c_adm_l:   {{ nome: 'ADM · Cruzamento Leste',       x: 12,  z: 16 }},
      c_adm_e:   {{ nome: 'ADM · Cruzamento Mecânica',    x: 34,  z: 16 }},
      c_tel_o:   {{ nome: 'Telemática · Eixo Oeste',      x: -12, z: -11 }},
      c_tel_l:   {{ nome: 'Telemática · Eixo Leste',      x: 12,  z: -11 }},
      c_tel_e:   {{ nome: 'Telemática · Eixo Mecânica',   x: 34,  z: -11 }},
      c_nor_l:   {{ nome: 'Norte · Pesquisa',             x: 12,  z: -32 }},
      c_nor_e:   {{ nome: 'Norte · Eletrotécnica',        x: 34,  z: -32 }},

      // Destinos (ligados às vias e escadas/elevadores azuis)
      b1:        {{ nome: '1 · Auditórios / ADM',         x: 0,   z: 26 }},
      b2:        {{ nome: '2 · Bloco da Pesquisa',        x: 22,  z: -26 }},
      b3:        {{ nome: '3 · Salas e Estacionamento',   x: -2,  z: -22 }},
      b6:        {{ nome: '6 · Central',                  x: 24,  z: 16 }},
      b7:        {{ nome: '7 · Construção Civil',         x: 30,  z: -32 }},
      b9:        {{ nome: '9 · Eletrotécnica',            x: 34,  z: -24 }},
      b10:       {{ nome: '10 · Ginásio / DEMEL',         x: -18, z: 16 }},
      b15:       {{ nome: '15 · Mecânica',                x: 36,  z: -6 }},
      b18:       {{ nome: '18 · Piscina',                 x: -2,  z: 16 }},
      b19:       {{ nome: '19 · Poliesportivo',           x: -48, z: -11 }},
      b20:       {{ nome: '20 · Química',                 x: -29, z: -1 }},
      b21:       {{ nome: '21 · Refeitório',              x: -14, z: -11 }},
      b23:       {{ nome: '23 · Telemática / Biblioteca', x: -2,  z: -6 }},
    }};

    const ARESTAS_ROTA = [
      // Eixo Vertical Principal (x = -12)
      ['entrada', 'c_sul_o'],
      ['c_sul_o', 'c_adm_o'],
      ['c_adm_o', 'c_tel_o'],

      // Eixo Vertical Leste (x = 12)
      ['c_sul_l', 'c_adm_l'],
      ['c_adm_l', 'c_tel_l'],
      ['c_tel_l', 'c_nor_l'],

      // Eixo Vertical Mecânica (x = 34)
      ['c_adm_e', 'c_tel_e'],
      ['c_tel_e', 'b9'],
      ['b9', 'c_nor_e'],

      // Eixo Horizontal Sul (z = 34)
      ['c_sul_o', 'c_sul_l'],
      ['c_sul_o', 'b1'], ['b1', 'c_sul_l'],

      // Eixo Horizontal ADM (z = 16)
      ['b10', 'c_adm_o'],
      ['c_adm_o', 'b18'],
      ['b18', 'c_adm_l'],
      ['c_adm_l', 'b6'],
      ['b6', 'c_adm_e'],

      // Eixo Horizontal Telemática (z = -11)
      ['b19', 'b21'],
      ['b21', 'c_tel_o'],
      ['c_tel_o', 'c_tel_l'],
      ['c_tel_l', 'c_tel_e'],
      ['c_tel_e', 'b15'],

      // Eixo Horizontal Norte (z = -32)
      ['c_nor_l', 'b7'],
      ['b7', 'c_nor_e'],

      // Ligações curtas aos blocos
      ['c_tel_o', 'b23'], ['b23', 'c_tel_l'],
      ['c_tel_o', 'b20'],
      ['c_tel_o', 'b3'], ['b3', 'c_tel_l'],
      ['c_nor_l', 'b2'], ['b2', 'c_tel_e'],
    ];

    const grafo = {{}};
    Object.keys(NOS_ROTA).forEach(k => grafo[k] = []);
    ARESTAS_ROTA.forEach(([a, b]) => {{
      const d = Math.hypot(NOS_ROTA[a].x - NOS_ROTA[b].x, NOS_ROTA[a].z - NOS_ROTA[b].z);
      grafo[a].push({{ no: b, peso: d }});
      grafo[b].push({{ no: a, peso: d }});
    }});

    function calcularMenorCaminho(origem, destino) {{
      const dist = {{}}, ant = {{}}, visitados = new Set();
      Object.keys(NOS_ROTA).forEach(k => dist[k] = Infinity);
      dist[origem] = 0;

      while (visitados.size < Object.keys(NOS_ROTA).length) {{
        let u = null, menor = Infinity;
        for (const k of Object.keys(NOS_ROTA)) {{
          if (!visitados.has(k) && dist[k] < menor) {{ menor = dist[k]; u = k; }}
        }}
        if (!u || u === destino) break;
        visitados.add(u);
        for (const viz of grafo[u]) {{
          const alt = dist[u] + viz.peso;
          if (alt < dist[viz.no]) {{ dist[viz.no] = alt; ant[viz.no] = u; }}
        }}
      }}
      const caminho = [];
      let cur = destino;
      while (cur) {{ caminho.unshift(cur); cur = ant[cur]; }}
      return {{ caminho, distancia: dist[destino] }};
    }}

    const selOrigem = document.getElementById('sel-origem');
    const selDestino = document.getElementById('sel-destino');
    Object.entries(NOS_ROTA).forEach(([id, info]) => {{
      const o1 = new Option(info.nome, id);
      const o2 = new Option(info.nome, id);
      selOrigem.add(o1);
      selDestino.add(o2);
    }});
    selOrigem.value = 'entrada';
    selDestino.value = 'b15';

    const grupoRota = new THREE.Group();
    scene.add(grupoRota);
    let curvaWalk = null;
    let emWalkthrough = false;
    let progressoWalk = 0;

    function tracarRotaAtual() {{
      while (grupoRota.children.length > 0) grupoRota.remove(grupoRota.children[0]);
      const origem = selOrigem.value;
      const destino = selDestino.value;
      const andar = parseInt(document.getElementById('sel-andar').value || '0', 10);

      const {{ caminho, distancia }} = calcularMenorCaminho(origem, destino);
      if (caminho.length < 2) return;

      const pts = caminho.map(id => new THREE.Vector3(
        center.x + NOS_ROTA[id].x,
        1.1,
        center.z + NOS_ROTA[id].z
      ));

      // Se destino tiver andar > 0, adiciona trecho vertical simulando escada/elevador
      if (andar > 0) {{
        const ultimo = pts[pts.length - 1];
        pts.push(new THREE.Vector3(ultimo.x, 1.1 + andar * P, ultimo.z));
        const pilar = new THREE.Mesh(
          new THREE.CylinderGeometry(0.65, 0.65, andar * P, 12),
          new THREE.MeshStandardMaterial({{ color: 0xf0b429, emissive: 0x6b4e00 }})
        );
        pilar.position.set(ultimo.x, (andar * P) / 2, ultimo.z);
        grupoRota.add(pilar);
      }}

      const caminhoLinear = new THREE.CurvePath();
      for (let i = 0; i < pts.length - 1; i++) {{
        caminhoLinear.add(new THREE.LineCurve3(pts[i], pts[i + 1]));
      }}
      curvaWalk = caminhoLinear;
      const tuboGeom = new THREE.TubeGeometry(curvaWalk, 90, 0.48, 8, false);
      const tubo = new THREE.Mesh(
         tuboGeom,
         new THREE.MeshStandardMaterial({{
           color: 0x38bdf8,
           emissive: 0x0284c7,
           depthTest: false,
           transparent: true,
           opacity: 0.95,
         }})
       );
       tubo.renderOrder = 999;
       grupoRota.add(tubo);

      // Marcadores de início e fim
      const mIni = new THREE.Mesh(
        new THREE.SphereGeometry(1.1, 14, 14),
        new THREE.MeshStandardMaterial({{ color: 0x3fb950 }})
      );
      mIni.position.copy(pts[0]);
      const mFim = new THREE.Mesh(
        new THREE.SphereGeometry(1.3, 14, 14),
        new THREE.MeshStandardMaterial({{ color: 0xf85149 }})
      );
      mFim.position.copy(pts[pts.length - 1]);
      grupoRota.add(mIni, mFim);

      const distTotal = Math.round(distancia + andar * 6);
      const min = Math.max(1, Math.round(distTotal / 70));
      const resumo = document.getElementById('resumo-rota');
      resumo.style.display = 'block';
      resumo.innerHTML =
        `<strong>Rota traçada!</strong><br />` +
        `Distância: <strong>${{distTotal}} m</strong> · ~${{min}} min a pé<br />` +
        (andar > 0 ? `🛗 Inclui subida até o <strong>${{andar}}º andar</strong>` : 'Percurso no térreo');
    }}

    document.getElementById('btn-tracar-rota').addEventListener('click', tracarRotaAtual);

    document.getElementById('btn-walkthrough').addEventListener('click', () => {{
      if (!curvaWalk) tracarRotaAtual();
      if (!curvaWalk) return;
      emWalkthrough = true;
      progressoWalk = 0;
      controls.enabled = false;
      document.getElementById('btn-parar-walk').style.display = 'block';
    }});

    document.getElementById('btn-parar-walk').addEventListener('click', () => {{
      emWalkthrough = false;
      controls.enabled = true;
      document.getElementById('btn-parar-walk').style.display = 'none';
    }});

    // =====================================================
    // CONTROLE DOS MODOS
    // =====================================================
    const btnMontar = document.getElementById('btn-montar');
    const btnRotas = document.getElementById('btn-rotas');
    const painelRotas = document.getElementById('painel-rotas');
    const paletaBlocos = document.getElementById('paleta-blocos');
    const _infoEl = document.getElementById('info');
    const _btnOrbita = document.getElementById('btn-orbita');
    const _btnCriativo = document.getElementById('btn-criativo');

    function desativarPaineis() {{
      paletaBlocos.classList.remove('visivel');
      painelRotas.classList.remove('visivel');
      fichaEl.style.display = 'none';
      grupoAlvos.visible = false;
      if (fantasma) fantasma.visible = false;
      emWalkthrough = false;
      document.getElementById('btn-parar-walk').style.display = 'none';
    }}

    btnMontar.addEventListener('click', () => {{
      modoAtivo = 'montar';
      desativarPaineis();
      [btnMontar, _btnOrbita, _btnCriativo, btnRotas].forEach(b => b.classList.remove('ativo'));
      btnMontar.classList.add('ativo');
      paletaBlocos.classList.add('visivel');
      document.getElementById('mira').style.display = 'none';
      controls.enabled = true;
      grupoAlvos.visible = true;
      if (fantasma) fantasma.visible = true;
      destacarAlvoSelecionado();
      _infoEl.innerHTML = '<strong>Modo Montagem</strong><br />Clique p/ encaixar · <strong>Espaço ou R</strong> gira · Shift+Clique apaga';
    }});

    btnRotas.addEventListener('click', () => {{
      modoAtivo = 'orbita';
      desativarPaineis();
      [btnMontar, _btnOrbita, _btnCriativo, btnRotas].forEach(b => b.classList.remove('ativo'));
      btnRotas.classList.add('ativo');
      painelRotas.classList.add('visivel');
      controls.enabled = true;
      tracarRotaAtual();
      _infoEl.innerHTML = '<strong>Modo Rotas &amp; Cutscene</strong><br />Escolha origem/destino e reproduza o Walkthrough';
    }});

    _btnOrbita.addEventListener('click', () => {{
      desativarPaineis();
      aplicarCortePredios(false);
      btnRotas.classList.remove('ativo');
      btnMontar.classList.remove('ativo');
    }});
    _btnCriativo.addEventListener('click', () => {{
      desativarPaineis();
      aplicarCortePredios(true, 3.2);
      btnRotas.classList.remove('ativo');
      btnMontar.classList.remove('ativo');
    }});

    document.getElementById('btn-auto-montar').addEventListener('click', montarCampusCompleto);

    document.getElementById('btn-limpar-blocos').addEventListener('click', () => {{
      while (grupoBlocos.children.length > 0) grupoBlocos.remove(grupoBlocos.children[0]);
      atualizarContador();
    }});

    // Tecla ESPAÇO ou R gira o bloco em 90° no modo Montagem
    window.addEventListener('keydown', (e) => {{
      if (modoAtivo === 'montar' && (e.key === 'r' || e.key === 'R' || e.code === 'Space')) {{
        e.preventDefault();
        rotacaoAtual = (rotacaoAtual + Math.PI / 2) % (Math.PI * 2);
        if (fantasma) fantasma.rotation.y = rotacaoAtual;
      }}
    }});

    function obterPosicaoEncaixe(ponto) {{
      const spec = CATALOGO_BLOCOS[tipoSelecionado];
      if (spec.sx !== null && spec.sz !== null) {{
        const ax = center.x + spec.sx;
        const az = center.z + spec.sz;
        const dist = Math.hypot(ponto.x - ax, ponto.z - az);
        if (dist <= SNAP_RAIO_ALVO) {{
          return {{ x: ax, z: az, grudou: true }};
        }}
      }}
      return {{
        x: Math.round(ponto.x / SNAP_GRID) * SNAP_GRID,
        z: Math.round(ponto.z / SNAP_GRID) * SNAP_GRID,
        grudou: false,
      }};
    }}

    renderer.domElement.addEventListener('pointermove', (e) => {{
      if (modoAtivo !== 'montar' || !fantasma) return;
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);
      const hits = raycaster.intersectObject(planoChao);
      if (hits.length > 0) {{
        const enc = obterPosicaoEncaixe(hits[0].point);
        fantasma.position.set(enc.x, 0, enc.z);
        fantasma.visible = true;
      }}
    }});

    renderer.domElement.addEventListener('pointerdown', (e) => {{
      if (modoAtivo !== 'montar' || e.button !== 0) return;
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);

      const hitsBlocos = raycaster.intersectObjects(grupoBlocos.children, true);

      if (e.shiftKey && hitsBlocos.length > 0) {{
        let obj = hitsBlocos[0].object;
        while (obj.parent && obj.parent !== grupoBlocos) obj = obj.parent;
        grupoBlocos.remove(obj);
        atualizarContador();
        return;
      }}

      if (hitsBlocos.length > 0) {{
        let obj = hitsBlocos[0].object;
        while (obj.parent && obj.parent !== grupoBlocos) obj = obj.parent;
        const tipo = obj.userData.tipo;
        const spec = CATALOGO_BLOCOS[tipo];
        if (spec && spec.maxPav > 1) {{
          const novoPav = obj.userData.pavimentos >= spec.maxPav ? 1 : obj.userData.pavimentos + 1;
          const pos = obj.position.clone();
          const rot = obj.rotation.y;
          grupoBlocos.remove(obj);
          const evoluido = criarGeometriaBloco(tipo, novoPav);
          evoluido.position.copy(pos);
          evoluido.rotation.y = rot;
          grupoBlocos.add(evoluido);
          mostrarFicha(tipo, novoPav, false);
        }} else if (spec) {{
          mostrarFicha(tipo, obj.userData.pavimentos, false);
        }}
        return;
      }}

      const hits = raycaster.intersectObject(planoChao);
      if (hits.length > 0) {{
        const enc = obterPosicaoEncaixe(hits[0].point);
        const novoBloco = criarGeometriaBloco(tipoSelecionado, 1);
        novoBloco.position.set(enc.x, 0, enc.z);
        novoBloco.rotation.y = rotacaoAtual;
        grupoBlocos.add(novoBloco);
        atualizarContador();
        mostrarFicha(tipoSelecionado, 1, false);
      }}
    }});

    // =====================================================
    // PICKING DE BLOCOS (funciona em Órbita, Rotas e Andar)
    // =====================================================
    let blocoDestacado = null;

    function destacarBlocoPicking(grupoBloco) {{
      if (blocoDestacado) {{
        blocoDestacado.traverse((o) => {{
          if (o.isMesh && o.material && o.material.emissive) {{
            o.material.emissive.setHex(0x000000);
          }}
        }});
      }}
      blocoDestacado = grupoBloco;
      if (blocoDestacado) {{
        blocoDestacado.traverse((o) => {{
          if (o.isMesh && o.material && o.material.emissive) {{
            o.material.emissive.setHex(0x1f4b6e);
          }}
        }});
      }}
    }}

    renderer.domElement.addEventListener('pointerdown', (e) => {{
      if (modoAtivo === 'montar' || e.button !== 0) return;

      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);

      const hits = raycaster.intersectObjects(grupoBlocos.children, true);
      if (hits.length > 0) {{
        let obj = hits[0].object;
        while (obj.parent && obj.parent !== grupoBlocos) obj = obj.parent;
        const tipo = obj.userData.tipo;
        const spec = CATALOGO_BLOCOS[tipo];
        if (spec) {{
          destacarBlocoPicking(obj);
          fichaEl.style.display = 'block';
          fichaEl.innerHTML =
            `<strong>${{spec.num}} · ${{spec.nome}}</strong><br />` +
            `Pavimentos: <strong>${{obj.userData.pavimentos}} / ${{spec.maxPav}}</strong><br />` +
            `<span style="color:#8b949e">${{spec.desc}}</span>`;
        }}
      }}
    }});

    window.addEventListener('resize', () => {{
      camera.aspect = container.clientWidth / container.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(container.clientWidth, container.clientHeight);
    }});
    const visitados = new Set();
    const totalQuests = Object.keys(CATALOGO_BLOCOS).filter(k => CATALOGO_BLOCOS[k].sx !== null).length;

    // =====================================================
    // CÂMERA IMERSIVA (AC) + ZOOM (SCROLL E PINÇA)
    // =====================================================
    let distCameraImersiva = 7.5;
    let distanciaPincaAnterior = null;

    // Scroll no PC
    renderer.domElement.addEventListener('wheel', (e) => {{
      if (modoAtivo === 'criativo') {{
        e.preventDefault();
        distCameraImersiva = Math.max(3.5, Math.min(22, distCameraImersiva + e.deltaY * 0.01));
      }}
    }}, {{ passive: false }});

    // Pinça (2 dedos) no Celular
    renderer.domElement.addEventListener('touchmove', (e) => {{
      if (modoAtivo === 'criativo' && e.touches.length === 2) {{
        const dx = e.touches[0].clientX - e.touches[1].clientX;
        const dy = e.touches[0].clientY - e.touches[1].clientY;
        const d = Math.hypot(dx, dy);
        if (distanciaPincaAnterior !== null) {{
          distCameraImersiva = Math.max(3.5, Math.min(22, distCameraImersiva + (distanciaPincaAnterior - d) * 0.04));
        }}
        distanciaPincaAnterior = d;
      }}
    }}, {{ passive: true }});
    renderer.domElement.addEventListener('touchend', () => {{ distanciaPincaAnterior = null; }});

    // =====================================================
    // MAPA TÁTICO COM NÉVOA DE GUERRA + WAYPOINT
    // =====================================================
    const modalMapa = document.getElementById('modal-mapa-ac');
    const canvasMapa = document.getElementById('canvas-mapa-ac');
    const ctxMapa = canvasMapa.getContext('2d');
    const pontosRevelados = [];
    let waypointAtivo = null;

    function mundoParaMapa(wx, wz) {{
      const s = 3.0; // escala
      return {{
        x: canvasMapa.width / 2 + (wx - center.x) * s,
        y: canvasMapa.height / 2 + (wz - center.z) * s
      }};
    }}

    function desenharMapaAC() {{
      ctxMapa.fillStyle = '#0d1117';
      ctxMapa.fillRect(0, 0, canvasMapa.width, canvasMapa.height);

      // Névoa: áreas já visitadas ficam mais claras
      pontosRevelados.forEach((p) => {{
        const mp = mundoParaMapa(p.x, p.z);
        ctxMapa.fillStyle = 'rgba(56, 189, 248, 0.08)';
        ctxMapa.beginPath(); ctxMapa.arc(mp.x, mp.y, 42, 0, Math.PI * 2); ctxMapa.fill();
      }});

      // Blocos descobertos
      Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{
        if (spec.sx === null || !visitados.has(chave)) return;
        const p = mundoParaMapa(center.x + spec.sx, center.z + spec.sz);
        ctxMapa.fillStyle = '#' + spec.cor.toString(16).padStart(6, '0');
        ctxMapa.fillRect(p.x - 10, p.y - 6, 20, 12);
        ctxMapa.fillStyle = '#fff';
        ctxMapa.font = '10px sans-serif';
        ctxMapa.fillText(spec.num, p.x - 4, p.y + 4);
      }});

      // Waypoint marcado pelo jogador
      if (waypointAtivo) {{
        const wp = mundoParaMapa(waypointAtivo.x, waypointAtivo.z);
        const jp = mundoParaMapa(grupoEstudante.position.x, grupoEstudante.position.z);
        ctxMapa.strokeStyle = '#f0b429';
        ctxMapa.setLineDash([5, 5]);
        ctxMapa.beginPath(); ctxMapa.moveTo(jp.x, jp.y); ctxMapa.lineTo(wp.x, wp.y); ctxMapa.stroke();
        ctxMapa.setLineDash([]);
        ctxMapa.fillStyle = '#f0b429';
        ctxMapa.beginPath(); ctxMapa.arc(wp.x, wp.y, 6, 0, Math.PI * 2); ctxMapa.fill();
      }}

      // Jogador
      const jp = mundoParaMapa(grupoEstudante.position.x, grupoEstudante.position.z);
      ctxMapa.fillStyle = '#3fb950';
      ctxMapa.beginPath(); ctxMapa.arc(jp.x, jp.y, 5, 0, Math.PI * 2); ctxMapa.fill();
    }}

    const alternarMapaAC = () => {{
      const abrindo = modalMapa.style.display !== 'flex';
      modalMapa.style.display = abrindo ? 'flex' : 'none';
      if (abrindo) desenharMapaAC();
    }};
    document.getElementById('btn-mapa-ac').addEventListener('click', alternarMapaAC);
    window.addEventListener('keydown', (e) => {{
      if (e.key.toLowerCase() === 'm') alternarMapaAC();
      if (e.key === 'Escape') modalMapa.style.display = 'none';
    }});

    canvasMapa.addEventListener('click', (e) => {{
      const rect = canvasMapa.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      waypointAtivo = {{
        x: center.x + (mx - canvasMapa.width / 2) / 3.0,
        z: center.z + (my - canvasMapa.height / 2) / 3.0
      }};
      desenharMapaAC();
    }});

    // =====================================================
    // AÇÕES DO PERSONAGEM + INTERAÇÃO DE SEGURAR (HOLD F)
    // =====================================================
    let acaoAtual = 'normal'; // 'pular', 'agachar', 'dancar', 'estudar', 'ler', 'comer', 'celular', 'assistir'
    let velY = 0;
    let progressoInspecao = 0;
    let segurandoInspecao = false;

    const ACOES_POR_BLOCO = {{
      b21: 'comer',     // Refeitório
      b16: 'comer',     // Mini Refeitório
      b23: 'ler',       // Biblioteca / Telemática
      b2:  'estudar',   // Pesquisa
      b1:  'assistir',  // Auditório
      b4:  'assistir',  // Teatro
      b18: 'celular',   // Piscina
      b10: 'dancar',    // Ginásio
    }};

    window.addEventListener('keydown', (e) => {{
      if (modoAtivo !== 'criativo') return;
      const k = e.key.toLowerCase();
      if (k === ' ' && grupoEstudante.position.y <= andarAtual * P_ANDAR + 0.05) velY = 0.24;
      if (k === 'c') acaoAtual = (acaoAtual === 'agachar') ? 'normal' : 'agachar';
      if (k === 'f') segurandoInspecao = true;
      if (k === '1') acaoAtual = 'dancar';
      if (k === '2') acaoAtual = 'estudar';
      if (k === '3') acaoAtual = 'ler';
      if (k === '4') acaoAtual = 'comer';
      if (k === '5') acaoAtual = 'celular';
      if (k === '6') acaoAtual = 'assistir';
    }});
    window.addEventListener('keyup', (e) => {{
      if (e.key.toLowerCase() === 'f') {{ segurandoInspecao = false; progressoInspecao = 0; }}
    }});




function animate() {{
      requestAnimationFrame(animate);
      atualizarAtmosfera();
      if (window.atualizarCameraMobile) window.atualizarCameraMobile(0.016);
      if (window.definirModoMobileAndar) {{
        window.definirModoMobileAndar(
          !emWalkthrough && modoAtivo !== 'orbita' && modoAtivo !== 'montar' && modoAtivo !== 'rotas'
        );
      }}

      if (emWalkthrough && curvaWalk) {{
        const t = (typeof tWalkthrough !== 'undefined') ? tWalkthrough : 0;
        const pos = curvaWalk.getPointAt(t);
        const prox = curvaWalk.getPointAt(Math.min(1, t + 0.01));
        grupoEstudante.visible = true;
        grupoEstudante.position.set(pos.x, pos.y, pos.z);
        grupoEstudante.rotation.y = Math.atan2(prox.x - pos.x, prox.z - pos.z);

        // >>> COLE AQUI (com chaves duplas por causa do Python!) <<<
          const ult = pontosRevelados[pontosRevelados.length - 1];
          if (!ult || Math.hypot(grupoEstudante.position.x - ult.x, grupoEstudante.position.z - ult.z) > 3.5) {{
            pontosRevelados.push({{ x: grupoEstudante.position.x, z: grupoEstudante.position.z }});
          }}

          Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{

        // Animação de pernas e braços durante o walkthrough
        const tWalk = performance.now() * 0.012;
        const swing = Math.sin(tWalk) * 0.65;
        if (grupoEstudante.userData.pernaEsq) grupoEstudante.userData.pernaEsq.rotation.x = swing;
        if (grupoEstudante.userData.pernaDir) grupoEstudante.userData.pernaDir.rotation.x = -swing;
        if (grupoEstudante.userData.bracoEsq) grupoEstudante.userData.bracoEsq.rotation.x = -swing * 0.8;
        if (grupoEstudante.userData.bracoDir) grupoEstudante.userData.bracoDir.rotation.x = swing * 0.8;
      }}

      if (modoAtivo === 'criativo') {{
        controls.enabled = false;
        grupoEstudante.visible = true;

        let dx = 0;
        let dz = 0;
        if (teclasEstudante.w) dz -= 1;
        if (teclasEstudante.s) dz += 1;
        if (teclasEstudante.a) dx -= 1;
        if (teclasEstudante.d) dx += 1;

        if (typeof window.joyMoveX !== 'undefined') dx += window.joyMoveX;
        if (typeof window.joyMoveZ !== 'undefined') dz += window.joyMoveZ;

        const andando = Math.abs(dx) > 0.05 || Math.abs(dz) > 0.05;
        const vel = 0.35;

        if (andando) {{
          const len = Math.hypot(dx, dz);
          dx /= len;
          dz /= len;

          // Em Perspectiva, anda em relação à direção que a câmera está olhando
          if (!visaoIsometrica) {{
            const sinY = Math.sin(yawCamera);
            const cosY = Math.cos(yawCamera);
            const rdx = dx * cosY + dz * sinY;
            const rdz = -dx * sinY + dz * cosY;
            dx = rdx;
            dz = rdz;
          }}

          grupoEstudante.position.x += dx * vel;
          grupoEstudante.position.z += dz * vel;
          grupoEstudante.rotation.y = Math.atan2(dx, dz);
          Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{
            if (spec.sx === null || visitados.has(chave)) return;
            const dist = Math.hypot(
              grupoEstudante.position.x - (center.x + spec.sx),
              grupoEstudante.position.z - (center.z + spec.sz)
            );
            if (dist < Math.max(spec.w, spec.d) * 0.55) {{
              visitados.add(chave);
              fichaEl.style.display = 'block';
              fichaEl.innerHTML =
                `🏆 <strong>Descoberto! (${{visitados.size}}/${{totalQuests}})</strong><br />` +
                `${{spec.num}} · ${{spec.nome}}`;
            }}
          }});

          // ANIMAÇÃO DE ANDAR (pernas e braços balançando no PC e no celular)
          const tWalk = performance.now() * 0.012;
          const swing = Math.sin(tWalk) * 0.65;
          if (grupoEstudante.userData.pernaEsq) grupoEstudante.userData.pernaEsq.rotation.x = swing;
          if (grupoEstudante.userData.pernaDir) grupoEstudante.userData.pernaDir.rotation.x = -swing;
          if (grupoEstudante.userData.bracoEsq) grupoEstudante.userData.bracoEsq.rotation.x = -swing * 0.8;
          if (grupoEstudante.userData.bracoDir) grupoEstudante.userData.bracoDir.rotation.x = swing * 0.8;
        }} else {{
          // Volta suave para a postura parada
          ['pernaEsq', 'pernaDir', 'bracoEsq', 'bracoDir'].forEach((p) => {{
            if (grupoEstudante.userData[p]) grupoEstudante.userData[p].rotation.x *= 0.8;
          }});
        }}

        // CÂMERA
        if (visaoIsometrica) {{
          if (camera.fov !== 55) {{ camera.fov = 55; camera.updateProjectionMatrix(); }}
          camera.position.set(
            grupoEstudante.position.x + distCameraImersiva * 1.4,
            distCameraImersiva * 1.5,
            grupoEstudante.position.z + distCameraImersiva * 1.4
          );
          camera.lookAt(grupoEstudante.position.x, grupoEstudante.position.y + 1.2, grupoEstudante.position.z);
        }} else {{
          if (camera.fov !== 70) {{ camera.fov = 70; camera.updateProjectionMatrix(); }}
          const ombroX = Math.cos(yawCamera) * 0.8; // Leve deslocamento de ombro (AC)
          const ombroZ = -Math.sin(yawCamera) * 0.8;
          const alvoPos = new THREE.Vector3(
            grupoEstudante.position.x + ombroX + Math.sin(yawCamera) * Math.cos(pitchCamera) * distCameraImersiva,
            grupoEstudante.position.y + 2.0 + Math.sin(pitchCamera) * distCameraImersiva,
            grupoEstudante.position.z + ombroZ + Math.cos(yawCamera) * Math.cos(pitchCamera) * distCameraImersiva
          );
          camera.position.lerp(alvoPos, 0.14); // Movimento cinematográfico suave
          camera.lookAt(
            grupoEstudante.position.x + ombroX,
            grupoEstudante.position.y + 1.55,
            grupoEstudante.position.z + ombroZ
          );
        }}
      }}

      renderer.render(scene, camera);
    }}
    animate();
  </script>
</body>
</html>
"""
