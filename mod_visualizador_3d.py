import json
from typing import Dict, List, Any
from mod_modo_criativo import gerar_js_modo_criativo


def gerar_html_cena_3d(
    cena: Dict[str, List[Dict[str, Any]]],
    altura_px: int = 620,
    velocidade_base: float = 12.0,
    velocidade_corrida: float = 28.0,
    mostrar_paredes_base: bool = True,
    base_mapa: Dict[str, Any] | None = None,
) -> str:
    cena_json = json.dumps(cena, ensure_ascii=False)
    base_mapa_json = json.dumps(base_mapa or {}, ensure_ascii=False)
    js_criativo = gerar_js_modo_criativo(
        velocidade_base=velocidade_base,
        velocidade_corrida=velocidade_corrida,
    )
    mostrar_paredes_js = "true" if mostrar_paredes_base else "false"

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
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
      top: 12px;
      left: 12px;
      max-width: 320px;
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
      top: 76px;
      left: 12px;
      max-width: 280px;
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
    <div id="controles-modo">
      <button id="btn-orbita" class="ativo">Órbita</button>
      <button id="btn-montar">Montar Blocos</button>
      <button id="btn-criativo">Andar (WASD)</button>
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
      <span><i class="dot" style="background:#d9d4c7"></i>Paredes Base</span>
      <span><i class="dot" style="background:#556b5d"></i>Pisos</span>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'three';
    import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
    import {{ PointerLockControls }} from 'three/addons/controls/PointerLockControls.js';

    const cenaDados = {cena_json};
    const mostrarParedesBase = {mostrar_paredes_js};
    const baseMapaDados = {base_mapa_json};

    const container = document.getElementById('cena-container');
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#1a222d');

    const camera = new THREE.PerspectiveCamera(
      60,
      container.clientWidth / container.clientHeight,
      0.2,
      1500
    );

    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.maxPolarAngle = Math.PI / 2 - 0.02;

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x3b4856, 1.25);
    hemiLight.position.set(0, 140, 0);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.95);
    dirLight.position.set(90, 160, 80);
    scene.add(dirLight);

    const grid = new THREE.GridHelper(300, 75, 0x3b4856, 0x26303d);
    grid.position.y = -0.02;
    scene.add(grid);

    const grupoCampus = new THREE.Group();
    scene.add(grupoCampus);

    const matParedeExt = new THREE.MeshStandardMaterial({{ color: 0xd9d4c7, roughness: 0.85 }});
    const matParedeInt = new THREE.MeshStandardMaterial({{ color: 0x8aa1b1, roughness: 0.8 }});
    const matDivisoria = new THREE.MeshStandardMaterial({{ color: 0xaab7c4, roughness: 0.7 }});
    const matPiso = new THREE.MeshStandardMaterial({{ color: 0x556b5d, roughness: 0.9, side: THREE.DoubleSide }});
    const matPorta = new THREE.MeshStandardMaterial({{ color: 0xc97b3e, roughness: 0.6 }});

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
      mesh.position.y = pts[0][1] + 0.02;
      grupoCampus.add(mesh);
    }}

    if (mostrarParedesBase) {{
      for (const w of cenaDados.paredes || []) {{
        const comp = Math.max(w.comprimento || 0, 0.1);
        const alt = Math.max(w.altura || 3.0, 0.2);
        const esp = Math.max(w.espessura || 0.15, 0.05);
        const tipo = (w.tipo || '').toLowerCase();
        let mat = matParedeInt;
        if (tipo.includes('exterior')) mat = matParedeExt;
        if (tipo.includes('divis')) mat = matDivisoria;
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(comp, alt, esp), mat);
        mesh.position.set(w.centro[0], w.centro[1], w.centro[2]);
        mesh.rotation.y = -w.angulo_y;
        grupoCampus.add(mesh);
      }}

      const geomPorta = new THREE.BoxGeometry(0.9, 2.1, 0.18);
      for (const p of cenaDados.portas || []) {{
        const mesh = new THREE.Mesh(geomPorta, matPorta);
        mesh.position.set(p.posicao[0], p.posicao[1] + 1.05, p.posicao[2]);
        mesh.rotation.y = THREE.MathUtils.degToRad(p.rotacao_graus || 0);
        grupoCampus.add(mesh);
      }}
    }}

    const box = new THREE.Box3().setFromObject(grupoCampus);
    const center = new THREE.Vector3();
    const size = new THREE.Vector3();
    box.getCenter(center);
    box.getSize(size);
    if (!isFinite(center.x)) center.set(0, 0, 0);

    camera.position.set(center.x + 90, 95, center.z + 115);
    controls.target.copy(center);
    controls.update();

    {js_criativo}

    // =====================================================
    // BASE VETORIZADA DO GOOGLE MAPS (77 polígonos)
    // =====================================================
    const grupoMapaGoogle = new THREE.Group();
    scene.add(grupoMapaGoogle);

    const matBaseMapa = new THREE.MeshStandardMaterial({{
      color: 0x3b4856,
      roughness: 0.9,
      transparent: true,
      opacity: 0.45,
      side: THREE.DoubleSide,
    }});
    const matBordaMapa = new THREE.LineBasicMaterial({{
      color: 0x6e7f91,
      transparent: true,
      opacity: 0.5,
    }});

    for (const poly of baseMapaDados.poligonos || []) {{
      const pts = poly.pontos || [];
      if (pts.length < 3) continue;

      const shape = new THREE.Shape();
      shape.moveTo(pts[0][0], -pts[0][1]);
      for (let i = 1; i < pts.length; i++) {{
        shape.lineTo(pts[i][0], -pts[i][1]);
      }}
      shape.closePath();

      const geom = new THREE.ShapeGeometry(shape);
      const mesh = new THREE.Mesh(geom, matBaseMapa);
      mesh.rotation.x = -Math.PI / 2;
      mesh.position.y = 0.01;
      grupoMapaGoogle.add(mesh);

      const borda = new THREE.LineSegments(
        new THREE.EdgesGeometry(geom),
        matBordaMapa
      );
      borda.rotation.x = -Math.PI / 2;
      borda.position.y = 0.03;
      grupoMapaGoogle.add(borda);
    }}

    // =====================================================
    // CATÁLOGO OFICIAL — 24 SETORES COM GABARITO E ENCAIXE
    // Coordenadas (sx, sz) baseadas no mapa físico Térreo
    // =====================================================
    const P = 3.2; // altura padrão por pavimento (m)
    const CATALOGO_BLOCOS = {{
      b1:  {{ num: '1',  nome: 'Auditórios / Setores ADM',        w: 62, d: 24, maxPav: 2, cor: 0x9b9bc7, sx: 14,  sz: 24,  forma: 'h_adm',         desc: '2 pav. em forma de H deslocado (clique p/ subir 2º andar)' }},
      b2:  {{ num: '2',  nome: 'Bloco da Pesquisa',               w: 16, d: 10, maxPav: 5, cor: 0xa2d49a, sx: 22,  sz: -26, forma: 'pilotis_torre', desc: 'Pilotis + caixa de escada + 5 pavimentos' }},
      b3:  {{ num: '3',  nome: 'Bloco de Salas e Estacionamento', w: 22, d: 24, maxPav: 5, cor: 0xe6a8a3, sx: -2,  sz: -22, forma: 'estac_h',       desc: 'Térreo + 1º estac., do 2º ao 5º salas em H' }},
      b4:  {{ num: '4',  nome: 'Bloco Teatro',                    w: 10, d: 10, maxPav: 2, cor: 0x6dc7e0, sx: -52, sz: 28,  forma: 'parcial_sup',   desc: 'Parte térreo e parte 1º pavimento' }},
      b5:  {{ num: '5',  nome: 'Casa de Artes',                   w: 14, d: 16, maxPav: 2, cor: 0x26b5c4, sx: -42, sz: 18,  forma: 'parcial_sup',   desc: 'Parte térreo e parte 1º andar superior' }},
      b6:  {{ num: '6',  nome: 'Central',                         w: 18, d: 14, maxPav: 4, cor: 0xc93b3b, sx: 24,  sz: 12,  forma: 'padrao',        desc: '4 andares (clique no bloco p/ evoluir)' }},
      b7:  {{ num: '7',  nome: 'Construção Civil',                w: 36, d: 9,  maxPav: 2, cor: 0x6488b8, sx: 30,  sz: -38, forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b8:  {{ num: '8',  nome: 'CSS (Serviço de Saúde)',          w: 16, d: 6,  maxPav: 1, cor: 0x4b8f6a, sx: -42, sz: 6,   forma: 'padrao',        desc: 'Somente térreo' }},
      b9:  {{ num: '9',  nome: 'Eletrotécnica',                   w: 16, d: 10, maxPav: 3, cor: 0xd9d259, sx: 42,  sz: -26, forma: 'padrao',        desc: 'Térreo + 2 pavimentos' }},
      b10: {{ num: '10', nome: 'Ginásio / DEMEL / Patrimônio',    w: 16, d: 24, maxPav: 2, cor: 0x87567d, sx: -24, sz: 18,  forma: 'ginasio_arco',  desc: 'Pé-direito duplo + arco esportivo + bloco 2 pav. ao fundo' }},
      b11: {{ num: '11', nome: 'Incubadora',                      w: 6,  d: 6,  maxPav: 1, cor: 0x709652, sx: 18,  sz: 3,   forma: 'padrao',        desc: 'Somente térreo' }},
      b12: {{ num: '12', nome: 'Lab. Asfalto',                    w: 6,  d: 10, maxPav: 1, cor: 0xc4565e, sx: 53,  sz: -26, forma: 'padrao',        desc: 'Somente térreo' }},
      b13: {{ num: '13', nome: 'Lab. Fotovoltaica',               w: 8,  d: 6,  maxPav: 1, cor: 0xdf9b7a, sx: 26,  sz: -16, forma: 'padrao',        desc: 'Somente térreo' }},
      b14: {{ num: '14', nome: 'Marcenaria / Almoxarifado',       w: 8,  d: 26, maxPav: 2, cor: 0xcbe089, sx: 58,  sz: 4,   forma: 'mezanino',      desc: 'Maior parte térreo com mezanino' }},
      b15: {{ num: '15', nome: 'Mecânica',                        w: 18, d: 30, maxPav: 4, cor: 0x0f914f, sx: 44,  sz: -2,  forma: 'mecanica',      desc: 'Térreo + 2 mezaninos + trecho central 4 andares' }},
      b16: {{ num: '16', nome: 'Mini Refeitório',                 w: 5,  d: 8,  maxPav: 1, cor: 0x9e9e9e, sx: -52, sz: -4,  forma: 'padrao',        desc: 'Somente térreo' }},
      b17: {{ num: '17', nome: 'Multimeios',                      w: 10, d: 6,  maxPav: 1, cor: 0x8c5a4a, sx: 44,  sz: 17,  forma: 'padrao',        desc: 'Somente térreo' }},
      b18: {{ num: '18', nome: 'Piscina',                         w: 14, d: 10, maxPav: 1, cor: 0x008fd5, sx: -2,  sz: 12,  forma: 'piscina',       desc: 'Lâmina d\\'água (térreo)' }},
      b19: {{ num: '19', nome: 'Poliesportivo',                   w: 24, d: 24, maxPav: 2, cor: 0xd4d4d4, sx: -42, sz: -22, forma: 'poli_arco',     desc: 'Quadra pé-direito duplo em arco + bloco 2 andares' }},
      b20: {{ num: '20', nome: 'Química',                         w: 32, d: 6,  maxPav: 2, cor: 0x8ec441, sx: -32, sz: 0,   forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b21: {{ num: '21', nome: 'Refeitório',                      w: 14, d: 22, maxPav: 1, cor: 0xe6be57, sx: -22, sz: -22, forma: 'arco_alto',     desc: 'Térreo bem alto com cobertura em arco esportivo' }},
      b22: {{ num: '22', nome: 'Relações Empresariais',           w: 6,  d: 6,  maxPav: 2, cor: 0xbf4d4d, sx: 24,  sz: 3,   forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b23: {{ num: '23', nome: 'Telemática / Biblioteca / Tur.',  w: 76, d: 8,  maxPav: 2, cor: 0xe6dbb5, sx: -10, sz: -6,  forma: 'padrao',        desc: 'Térreo + 1º andar superior' }},
      b24: {{ num: '24', nome: 'Outros Blocos',                   w: 10, d: 10, maxPav: 1, cor: 0x6b4739, sx: -62, sz: -24, forma: 'padrao',        desc: 'Guaritas, depósitos, vestiários e garagem de ônibus' }},
      arvore: {{ num: '🌳', nome: 'Árvore',                       w: 2.5, d: 2.5, maxPav: 1, cor: 0x2f6b2f, sx: null, sz: null, forma: 'arvore', desc: 'Vegetação para arborizar o pátio' }},
    }};

    let tipoSelecionado = 'b1';
    let rotacaoAtual = 0;
    const SNAP_GRID = 2;
    const SNAP_RAIO_ALVO = 10; // distância (m) para grudar no encaixe do mapa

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

    // Cria as marcas/encaixes no chão com base no mapa do IFCE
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
      alvo.position.set(center.x + spec.sx, 0.04, center.z + spec.sz);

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

    // Constrói a geometria arquitetônica detalhada de cada setor com N pavimentos
    function criarGeometriaBloco(tipo, pavimentos) {{
      const spec = CATALOGO_BLOCOS[tipo];
      const grupo = new THREE.Group();
      const mat = new THREE.MeshStandardMaterial({{ color: spec.cor, roughness: 0.62 }});
      const matConcreto = new THREE.MeshStandardMaterial({{ color: 0xb0b8c1, roughness: 0.85 }});
      const matArco = new THREE.MeshStandardMaterial({{ color: 0xe6edf3, roughness: 0.45, metalness: 0.15 }});
      const pav = Math.max(1, Math.min(pavimentos, spec.maxPav));

      const addBox = (w, h, d, x, y, z, material = mat) => {{
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
        mesh.position.set(x, y + h / 2, z);
        grupo.add(mesh);
      }};

      const addArco = (largura, comprimento, yBase, alturaArco = 4.2) => {{
        const geom = new THREE.CylinderGeometry(
          largura / 2, largura / 2, comprimento, 20, 1, false, 0, Math.PI
        );
        const mesh = new THREE.Mesh(geom, matArco);
        mesh.rotation.z = Math.PI / 2;
        mesh.rotation.y = Math.PI / 2;
        mesh.scale.set(1, 1, alturaArco / (largura / 2));
        mesh.position.set(0, yBase, 0);
        grupo.add(mesh);
      }};

      if (spec.forma === 'arvore') {{
        const tronco = new THREE.Mesh(
          new THREE.CylinderGeometry(0.35, 0.45, 2.2, 8),
          new THREE.MeshStandardMaterial({{ color: 0x6b4423, roughness: 0.9 }})
        );
        tronco.position.y = 1.1;
        const copa = new THREE.Mesh(
          new THREE.ConeGeometry(2.2, 3.8, 8),
          mat
        );
        copa.position.y = 4.1;
        grupo.add(tronco, copa);
      }} else if (spec.forma === 'piscina') {{
        addBox(spec.w + 1.2, 0.3, spec.d + 1.2, 0, 0, 0, matConcreto);
        addBox(spec.w, 0.45, spec.d, 0, 0, 0, mat);
      }} else if (spec.forma === 'pilotis_torre') {{
        // Bloco 2: Pilotis + caixa de escada + até 5 pavimentos
        for (const px of [-spec.w * 0.38, 0, spec.w * 0.38]) {{
          for (const pz of [-spec.d * 0.35, spec.d * 0.35]) {{
            addBox(0.9, P, 0.9, px, 0, pz, matConcreto);
          }}
        }}
        addBox(3.5, P * pav, 4.0, -spec.w * 0.32, 0, spec.d * 0.2, matConcreto); // caixa de escada
        if (pav > 1) {{
          addBox(spec.w, P * (pav - 1), spec.d, 0, P, 0, mat);
        }}
      }} else if (spec.forma === 'estac_h') {{
        // Bloco 3: Térreo + 1º estacionamento, 2º ao 5º salas em H
        const pavEstac = Math.min(pav, 2);
        addBox(spec.w, P * pavEstac, spec.d, 0, 0, 0, matConcreto);
        if (pav > 2) {{
          const altSalas = P * (pav - 2);
          const yBase = P * 2;
          addBox(6, altSalas, spec.d, -spec.w / 2 + 3, yBase, 0, mat); // asa esquerda
          addBox(6, altSalas, spec.d,  spec.w / 2 - 3, yBase, 0, mat); // asa direita
          addBox(spec.w - 12, altSalas, 5, 0, yBase, 0, mat);          // barra central do H
        }}
      }} else if (spec.forma === 'h_adm') {{
        // Bloco 1: H deslocado com 2 pavimentos
        const h = P * pav;
        addBox(spec.w, h, 8, 0, 0, 3, mat);          // barra horizontal principal
        addBox(7, h, spec.d, -22, 0, -4, mat);       // perna esquerda
        addBox(6, h, spec.d * 0.85, 6, 0, -5, mat);  // perna central deslocada
      }} else if (spec.forma === 'parcial_sup') {{
        // Blocos 4 e 5: parte térreo e parte superior
        addBox(spec.w, P, spec.d, 0, 0, 0, mat);
        if (pav >= 2) {{
          addBox(spec.w * 0.62, P, spec.d * 0.62, -spec.w * 0.14, P, -spec.d * 0.12, mat);
        }}
      }} else if (spec.forma === 'ginasio_arco') {{
        // Bloco 10: Ginásio pé-direito duplo + arco + bloco 2 andares ao fundo
        addBox(spec.w, P * 2.1, spec.d * 0.72, 0, 0, 3, mat);
        const arcoG = new THREE.Group();
        addBox(spec.w, P * pav, spec.d * 0.28, 0, 0, -spec.d * 0.36, mat);
        const cyl = new THREE.Mesh(
          new THREE.CylinderGeometry(spec.w / 2, spec.w / 2, spec.d * 0.72, 18, 1, false, 0, Math.PI),
          matArco
        );
        cyl.rotation.x = Math.PI / 2;
        cyl.scale.set(1, 0.4, 1);
        cyl.position.set(0, P * 2.1, 3);
        arcoG.add(cyl);
        grupo.add(arcoG);
      }} else if (spec.forma === 'poli_arco') {{
        // Bloco 19: Quadra pé-direito duplo em arco + bloco 2 pavimentos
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
        // Bloco 21 (Refeitório): térreo bem alto com cobertura em arco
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
        // Bloco 14: maior parte térreo com mezanino
        addBox(spec.w, P, spec.d, 0, 0, 0, mat);
        if (pav >= 2) {{
          addBox(spec.w * 0.85, P * 0.75, spec.d * 0.35, 0, P, -spec.d * 0.25, mat);
        }}
      }} else if (spec.forma === 'mecanica') {{
        // Bloco 15: maior parte térreo, 2 trechos mezanino e 1 trecho central 4 andares
        addBox(spec.w, P, spec.d, 0, 0, 0, mat);
        if (pav >= 2) {{
          addBox(spec.w * 0.45, P * 0.75, 7, -spec.w * 0.22, P, -9, mat);
          addBox(spec.w * 0.45, P * 0.75, 7,  spec.w * 0.22, P,  9, mat);
        }}
        if (pav >= 3) {{
          addBox(spec.w * 0.55, P * (pav - 1), 8, 0, P, 0, mat);
        }}
      }} else {{
        addBox(spec.w, P * pav, spec.d, 0, 0, 0, mat);
      }}

      grupo.userData = {{ tipo, pavimentos: pav }};
      return grupo;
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

    // Gera os 24 botões coloridos na barra inferior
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

    criarFantasma();

    const btnMontar = document.getElementById('btn-montar');
    const paletaBlocos = document.getElementById('paleta-blocos');
    const _infoEl = document.getElementById('info');
    const _btnOrbita = document.getElementById('btn-orbita');
    const _btnCriativo = document.getElementById('btn-criativo');

    btnMontar.addEventListener('click', () => {{
      modoAtivo = 'montar';
      btnMontar.classList.add('ativo');
      _btnOrbita.classList.remove('ativo');
      _btnCriativo.classList.remove('ativo');
      paletaBlocos.classList.add('visivel');
      document.getElementById('mira').style.display = 'none';
      controls.enabled = true;
      grupoAlvos.visible = true;
      if (fantasma) fantasma.visible = true;
      destacarAlvoSelecionado();
      _infoEl.innerHTML = '<strong>Modo Montagem</strong><br />Clique p/ encaixar ou evoluir andar · R gira · Shift+Clique apaga';
    }});

    _btnOrbita.addEventListener('click', () => {{
      paletaBlocos.classList.remove('visivel');
      fichaEl.style.display = 'none';
      grupoAlvos.visible = false;
      if (fantasma) fantasma.visible = false;
    }});
    _btnCriativo.addEventListener('click', () => {{
      paletaBlocos.classList.remove('visivel');
      fichaEl.style.display = 'none';
      grupoAlvos.visible = false;
      if (fantasma) fantasma.visible = false;
    }});

    // Botão Auto-Montar Campus (carrega todos os 24 setores em sua posição e altura final)
    document.getElementById('btn-auto-montar').addEventListener('click', () => {{
      while (grupoBlocos.children.length > 0) grupoBlocos.remove(grupoBlocos.children[0]);
      Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {{
        if (spec.sx === null || spec.sz === null) return;
        const bloco = criarGeometriaBloco(chave, spec.maxPav);
        bloco.position.set(center.x + spec.sx, 0, center.z + spec.sz);
        grupoBlocos.add(bloco);
      }});
      atualizarContador();
    }});

    document.getElementById('btn-limpar-blocos').addEventListener('click', () => {{
      while (grupoBlocos.children.length > 0) grupoBlocos.remove(grupoBlocos.children[0]);
      atualizarContador();
    }});

    window.addEventListener('keydown', (e) => {{
      if (modoAtivo === 'montar' && (e.key === 'r' || e.key === 'R')) {{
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

      // Shift + Clique remove o bloco
      if (e.shiftKey && hitsBlocos.length > 0) {{
        let obj = hitsBlocos[0].object;
        while (obj.parent && obj.parent !== grupoBlocos) obj = obj.parent;
        grupoBlocos.remove(obj);
        atualizarContador();
        return;
      }}

      // Clique em bloco já existente: evolui pavimentos (até maxPav, depois volta p/ 1)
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

      // Clique no chão: coloca o bloco (começa no 1º pavimento para evoluir clicando!)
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

    window.addEventListener('resize', () => {{
      camera.aspect = container.clientWidth / container.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(container.clientWidth, container.clientHeight);
    }});

    function animate() {{
      requestAnimationFrame(animate);
      if (modoAtivo === 'orbita' || modoAtivo === 'montar') {{
        controls.update();
      }} else {{
        atualizarModoCriativo();
      }}
      renderer.render(scene, camera);
    }}
    animate();
  </script>
</body>
</html>
"""
