import json
from typing import Dict, List, Any
from mod_modo_criativo import gerar_js_modo_criativo


def gerar_html_cena_3d(
    cena: Dict[str, List[Dict[str, Any]]],
    altura_px: int = 620,
    velocidade_base: float = 12.0,
    velocidade_corrida: float = 28.0,
    mostrar_paredes_base: bool = True,
) -> str:
    """Gera uma página HTML autônoma com Three.js + Modo Criativo + Jogo de Blocos."""
    cena_json = json.dumps(cena, ensure_ascii=False)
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
      background: rgba(17, 22, 29, 0.88);
      color: #e6edf3;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 13px;
      line-height: 1.4;
      pointer-events: none;
      border: 1px solid rgba(255, 255, 255, 0.12);
    }}
    #controles-modo {{
      position: absolute;
      top: 12px;
      right: 12px;
      display: flex;
      gap: 6px;
      background: rgba(17, 22, 29, 0.88);
      padding: 6px;
      border-radius: 8px;
      border: 1px solid rgba(255, 255, 255, 0.12);
    }}
    #controles-modo button {{
      background: transparent;
      color: #c9d1d9;
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 6px 12px;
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

    /* Paleta de Blocos do Jogo */
    #paleta-blocos {{
        #paleta-blocos {{
      display: none;
      position: absolute;
      bottom: 48px;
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
    #btn-limpar-blocos {{
      background: #5c2124;
      color: #ffdcd7;
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 6px 10px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      margin-left: 6px;
    }}
    #contador-blocos {{
      color: #8b949e;
      font-size: 12px;
      margin-left: 6px;
      white-space: nowrap;
    }}

    #legenda {{
      position: absolute;
      bottom: 12px;
      left: 12px;
      display: flex;
      gap: 12px;
      background: rgba(17, 22, 29, 0.85);
      color: #e6edf3;
      padding: 6px 12px;
      border-radius: 8px;
      font-size: 12px;
      border: 1px solid rgba(255, 255, 255, 0.12);
    }}
    .dot {{
      display: inline-block;
      width: 10px;
      height: 10px;
      border-radius: 2px;
      margin-right: 5px;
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
    <div id="controles-modo">
      <button id="btn-orbita" class="ativo">Órbita</button>
      <button id="btn-montar">Montar Blocos</button>
      <button id="btn-criativo">Andar (WASD)</button>
    </div>
    <div id="mira"></div>

    <div id="paleta-blocos">
      <div id="lista-botoes-blocos" style="display:flex; gap:6px; align-items:center;"></div>
      <button id="btn-limpar-blocos">Limpar</button>
      <span id="contador-blocos">0 blocos</span>
    </div>


    <div id="legenda">
      <span><i class="dot" style="background:#d9d4c7"></i>Paredes Externas</span>
      <span><i class="dot" style="background:#8aa1b1"></i>Paredes Internas</span>
      <span><i class="dot" style="background:#c97b3e"></i>Portas</span>
      <span><i class="dot" style="background:#556b5d"></i>Pisos</span>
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

    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.maxPolarAngle = Math.PI / 2 - 0.02;

    const hemiLight = new THREE.HemisphereLight(0xffffff, 0x3b4856, 1.2);
    hemiLight.position.set(0, 120, 0);
    scene.add(hemiLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
    dirLight.position.set(80, 140, 60);
    scene.add(dirLight);

    const grid = new THREE.GridHelper(300, 60, 0x3b4856, 0x26303d);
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

        const geom = new THREE.BoxGeometry(comp, alt, esp);
        const mesh = new THREE.Mesh(geom, mat);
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

    const maxDim = Math.max(size.x, size.y, size.z, 20);
    camera.position.set(
      center.x + maxDim * 0.65,
      center.y + maxDim * 0.55,
      center.z + maxDim * 0.75
    );
    controls.target.copy(center);
    controls.update();

    {js_criativo}

        // =====================================================
    // CATÁLOGO OFICIAL — 24 SETORES DO MAPA TÉRREO DO IFCE
    // =====================================================
    const CATALOGO_BLOCOS = {{
      b1:  {{ num: '1',  nome: 'Auditórios / Setores ADM',         w: 26, h: 6.0, d: 10, cor: 0x9b9bc7 }},
      b2:  {{ num: '2',  nome: 'Bloco da Pesquisa',                w: 14, h: 5.5, d: 8,  cor: 0xa2d49a }},
      b3:  {{ num: '3',  nome: 'Bloco de Salas e Estacionamento',  w: 22, h: 8.0, d: 22, cor: 0xe6a8a3 }},
      b4:  {{ num: '4',  nome: 'Bloco Teatro',                     w: 10, h: 6.0, d: 10, cor: 0x6dc7e0 }},
      b5:  {{ num: '5',  nome: 'Casa de Artes',                    w: 12, h: 5.0, d: 14, cor: 0x26b5c4 }},
      b6:  {{ num: '6',  nome: 'Central',                          w: 14, h: 6.0, d: 10, cor: 0xc93b3b }},
      b7:  {{ num: '7',  nome: 'Construção Civil',                 w: 24, h: 6.0, d: 8,  cor: 0x6488b8 }},
      b8:  {{ num: '8',  nome: 'CSS',                              w: 12, h: 4.5, d: 6,  cor: 0x4b8f6a }},
      b9:  {{ num: '9',  nome: 'Eletrotécnica',                    w: 14, h: 5.5, d: 10, cor: 0xd9d259 }},
      b10: {{ num: '10', nome: 'Ginásio / DEMEL / Patrimônio',     w: 16, h: 9.0, d: 20, cor: 0x87567d }},
      b11: {{ num: '11', nome: 'Incubadora',                       w: 6,  h: 4.0, d: 6,  cor: 0x709652 }},
      b12: {{ num: '12', nome: 'Lab. Asfalto',                     w: 6,  h: 4.0, d: 8,  cor: 0xc4565e }},
      b13: {{ num: '13', nome: 'Lab. Fotovoltaica',                w: 6,  h: 4.0, d: 6,  cor: 0xdf9b7a }},
      b14: {{ num: '14', nome: 'Marcenaria / Almoxarifado',        w: 8,  h: 5.0, d: 18, cor: 0xcbe089 }},
      b15: {{ num: '15', nome: 'Mecânica',                         w: 16, h: 6.0, d: 22, cor: 0x0f914f }},
      b16: {{ num: '16', nome: 'Mini Refeitório',                  w: 6,  h: 4.0, d: 8,  cor: 0x9e9e9e }},
      b17: {{ num: '17', nome: 'Multimeios',                       w: 8,  h: 4.5, d: 6,  cor: 0x8c5a4a }},
      b18: {{ num: '18', nome: 'Piscina',                          w: 12, h: 0.5, d: 8,  cor: 0x008fd5 }},
      b19: {{ num: '19', nome: 'Poliesportivo',                    w: 22, h: 1.0, d: 20, cor: 0xd4d4d4 }},
      b20: {{ num: '20', nome: 'Química',                          w: 22, h: 5.0, d: 6,  cor: 0x8ec441 }},
      b21: {{ num: '21', nome: 'Refeitório',                       w: 14, h: 5.5, d: 20, cor: 0xe6be57 }},
      b22: {{ num: '22', nome: 'Relações Empresariais',            w: 6,  h: 4.0, d: 6,  cor: 0xbf4d4d }},
      b23: {{ num: '23', nome: 'Telemática / Biblioteca / Tur.',   w: 36, h: 6.5, d: 8,  cor: 0xe6dbb5 }},
      b24: {{ num: '24', nome: 'Outros Blocos',                    w: 10, h: 4.5, d: 8,  cor: 0x6b4739 }},
      arvore: {{ num: '🌳', nome: 'Árvore',                        w: 2.5, h: 5.0, d: 2.5, cor: 0x2f6b2f }},
    }};

    let tipoSelecionado = 'b1';
    let rotacaoAtual = 0;
    const SNAP_GRID = 2;

    // Gera automaticamente os botões coloridos com número + nome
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
    
    const grupoBlocos = new THREE.Group();
    scene.add(grupoBlocos);

    const planoChao = new THREE.Mesh(
      new THREE.PlaneGeometry(1000, 1000),
      new THREE.MeshBasicMaterial({{ visible: false }})
    );
    planoChao.rotation.x = -Math.PI / 2;
    scene.add(planoChao);

    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    let fantasma = null;
    function criarFantasma() {{
      if (fantasma) scene.remove(fantasma);
      const spec = CATALOGO_BLOCOS[tipoSelecionado];
      if (tipoSelecionado === 'arvore') {{
        const g = new THREE.ConeGeometry(spec.w * 0.9, spec.h, 8);
        fantasma = new THREE.Mesh(g, new THREE.MeshStandardMaterial({{
          color: spec.cor, transparent: true, opacity: 0.55
        }}));
      }} else {{
        const g = new THREE.BoxGeometry(spec.w, spec.h, spec.d);
        fantasma = new THREE.Mesh(g, new THREE.MeshStandardMaterial({{
          color: spec.cor, transparent: true, opacity: 0.55
        }}));
      }}
      fantasma.visible = (modoAtivo === 'montar');
      fantasma.rotation.y = rotacaoAtual;
      scene.add(fantasma);
    }}
    criarFantasma();

    function atualizarContador() {{
      document.getElementById('contador-blocos').textContent =
        `${{grupoBlocos.children.length}} bloco${{grupoBlocos.children.length === 1 ? '' : 's'}}`;
    }}

    function criarMeshBloco(tipo, pos, rotY) {{
      const spec = CATALOGO_BLOCOS[tipo];
      let mesh;
      if (tipo === 'arvore') {{
        mesh = new THREE.Group();
        const tronco = new THREE.Mesh(
          new THREE.CylinderGeometry(0.35, 0.45, 2.2, 8),
          new THREE.MeshStandardMaterial({{ color: 0x6b4423, roughness: 0.9 }})
        );
        tronco.position.y = 1.1;
        const copa = new THREE.Mesh(
          new THREE.ConeGeometry(spec.w * 0.9, spec.h - 1.2, 8),
          new THREE.MeshStandardMaterial({{ color: spec.cor, roughness: 0.8 }})
        );
        copa.position.y = 2.2 + (spec.h - 1.2) / 2;
        mesh.add(tronco, copa);
        mesh.position.set(pos.x, 0, pos.z);
      }} else {{
        const geom = new THREE.BoxGeometry(spec.w, spec.h, spec.d);
        const mat = new THREE.MeshStandardMaterial({{ color: spec.cor, roughness: 0.6 }});
        mesh = new THREE.Mesh(geom, mat);
        mesh.position.set(pos.x, spec.h / 2, pos.z);
        mesh.rotation.y = rotY;
      }}
      return mesh;
    }}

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
      if (fantasma) fantasma.visible = true;
      _infoEl.innerHTML = '<strong>Modo Montagem</strong><br />Clique para colocar · R para girar · Shift+Clique para apagar';
    }});

    _btnOrbita.addEventListener('click', () => {{
      paletaBlocos.classList.remove('visivel');
      if (fantasma) fantasma.visible = false;
    }});
    _btnCriativo.addEventListener('click', () => {{
      paletaBlocos.classList.remove('visivel');
      if (fantasma) fantasma.visible = false;
    }});

    document.querySelectorAll('.btn-bloco').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.btn-bloco').forEach(b => b.classList.remove('selecionado'));
        btn.classList.add('selecionado');
        tipoSelecionado = btn.dataset.tipo;
        criarFantasma();
      }});
    }});

    document.getElementById('btn-limpar-blocos').addEventListener('click', () => {{
      while (grupoBlocos.children.length > 0) {{
        grupoBlocos.remove(grupoBlocos.children[0]);
      }}
      atualizarContador();
    }});

    window.addEventListener('keydown', (e) => {{
      if (modoAtivo === 'montar' && (e.key === 'r' || e.key === 'R')) {{
        rotacaoAtual = (rotacaoAtual + Math.PI / 2) % (Math.PI * 2);
        if (fantasma) fantasma.rotation.y = rotacaoAtual;
      }}
    }});

    renderer.domElement.addEventListener('pointermove', (e) => {{
      if (modoAtivo !== 'montar' || !fantasma) return;
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);
      const hits = raycaster.intersectObject(planoChao);
      if (hits.length > 0) {{
        const p = hits[0].point;
        const spec = CATALOGO_BLOCOS[tipoSelecionado];
        const sx = Math.round(p.x / SNAP_GRID) * SNAP_GRID;
        const sz = Math.round(p.z / SNAP_GRID) * SNAP_GRID;
        fantasma.position.set(sx, spec.h / 2, sz);
        fantasma.visible = true;
      }}
    }});

    renderer.domElement.addEventListener('pointerdown', (e) => {{
      if (modoAtivo !== 'montar' || e.button !== 0) return;
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);

      // Shift + Clique remove o bloco clicado
      if (e.shiftKey) {{
        const hitsBlocos = raycaster.intersectObjects(grupoBlocos.children, true);
        if (hitsBlocos.length > 0) {{
          let obj = hitsBlocos[0].object;
          while (obj.parent && obj.parent !== grupoBlocos) obj = obj.parent;
          grupoBlocos.remove(obj);
          atualizarContador();
        }}
        return;
      }}

      const hits = raycaster.intersectObject(planoChao);
      if (hits.length > 0) {{
        const p = hits[0].point;
        const sx = Math.round(p.x / SNAP_GRID) * SNAP_GRID;
        const sz = Math.round(p.z / SNAP_GRID) * SNAP_GRID;
        const novoBloco = criarMeshBloco(tipoSelecionado, {{ x: sx, z: sz }}, rotacaoAtual);
        grupoBlocos.add(novoBloco);
        atualizarContador();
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
