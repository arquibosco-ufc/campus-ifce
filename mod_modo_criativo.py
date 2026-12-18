def gerar_js_modo_criativo(
    velocidade_base: float = 12.0,
    velocidade_corrida: float = 28.0,
    altura_inicial: float = 2.0,
) -> str:
    """Retorna o código JavaScript para movimentação WASD + voo estilo Minecraft."""
    return f"""
    // === Módulo: Modo Criativo (WASD + Voo estilo Minecraft) ===
    const pointerControls = new PointerLockControls(camera, renderer.domElement);
    const teclas = {{}};
    let modoAtivo = 'orbita'; // 'orbita' ou 'criativo'

    const btnOrbita = document.getElementById('btn-orbita');
    const btnCriativo = document.getElementById('btn-criativo');
    const infoEl = document.getElementById('info');
    const miraEl = document.getElementById('mira');

    function atualizarUI() {{
      if (modoAtivo === 'criativo') {{
        btnCriativo.classList.add('ativo');
        btnOrbita.classList.remove('ativo');
        infoEl.innerHTML = pointerControls.isLocked
          ? '<strong>Modo Criativo</strong><br/>WASD: mover · Espaço: subir · Shift/C: descer · Ctrl: correr · ESC: soltar mouse'
          : '<strong>Modo Criativo</strong><br/>Clique na tela para travar o mouse e voar · ESC para sair';
        miraEl.style.display = pointerControls.isLocked ? 'block' : 'none';
      }} else {{
        btnOrbita.classList.add('ativo');
        btnCriativo.classList.remove('ativo');
        infoEl.innerHTML = '<strong>Campus IFCE 3D (Órbita)</strong><br/>Arraste para girar · Scroll para zoom · Botão direito para mover';
        miraEl.style.display = 'none';
      }}
    }}

    btnOrbita.addEventListener('click', () => {{
      modoAtivo = 'orbita';
      if (pointerControls.isLocked) pointerControls.unlock();
      controls.enabled = true;
      atualizarUI();
    }});

    btnCriativo.addEventListener('click', () => {{
      modoAtivo = 'criativo';
      controls.enabled = false;
      // Posiciona em uma altura confortável se estiver muito alto
      if (camera.position.y > 40) {{
        camera.position.set(center.x, Math.max(center.y + {altura_inicial}, 2.0), center.z + 25);
        camera.lookAt(center.x, Math.max(center.y + {altura_inicial}, 2.0), center.z);
      }}
      pointerControls.lock();
      atualizarUI();
    }});

    renderer.domElement.addEventListener('click', () => {{
      if (modoAtivo === 'criativo' && !pointerControls.isLocked) {{
        pointerControls.lock();
      }}
    }});

    pointerControls.addEventListener('lock', atualizarUI);
    pointerControls.addEventListener('unlock', atualizarUI);

    window.addEventListener('keydown', (e) => {{
      teclas[e.code] = true;
      // Evita que Espaço ou setas rolem a página do Streamlit
      if (modoAtivo === 'criativo' && ['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) {{
        e.preventDefault();
      }}
    }});

    window.addEventListener('keyup', (e) => {{
      teclas[e.code] = false;
    }});

    const clock = new THREE.Clock();
    const frente = new THREE.Vector3();
    const direita = new THREE.Vector3();
    const movimento = new THREE.Vector3();

    function atualizarModoCriativo() {{
      const dt = Math.min(clock.getDelta(), 0.1);
      if (modoAtivo !== 'criativo' || !pointerControls.isLocked) return;

      const vel = (teclas['ControlLeft'] || teclas['ControlRight'])
        ? {velocidade_corrida}
        : {velocidade_base};

      camera.getWorldDirection(frente);
      frente.y = 0;
      frente.normalize();
      direita.crossVectors(frente, camera.up).normalize();

      movimento.set(0, 0, 0);
      if (teclas['KeyW'] || teclas['ArrowUp']) movimento.add(frente);
      if (teclas['KeyS'] || teclas['ArrowDown']) movimento.sub(frente);
      if (teclas['KeyD'] || teclas['ArrowRight']) movimento.add(direita);
      if (teclas['KeyA'] || teclas['ArrowLeft']) movimento.sub(direita);

      if (movimento.lengthSq() > 0) {{
        movimento.normalize().multiplyScalar(vel * dt);
        camera.position.add(movimento);
      }}

      // Subir (Espaço) e Descer (Shift ou C)
      if (teclas['Space']) camera.position.y += vel * dt;
      if (teclas['ShiftLeft'] || teclas['ShiftRight'] || teclas['KeyC']) {{
        camera.position.y = Math.max(0.5, camera.position.y - vel * dt);
      }}
    }}
    """
