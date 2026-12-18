def gerar_js_modo_criativo(
    velocidade_base: float = 12.0,
    velocidade_corrida: float = 28.0,
    altura_inicial: float = 2.0,
) -> str:
    """Movimentação WASD + voo estilo Minecraft compatível com iframe do Streamlit (sem PointerLock)."""
    return f"""
    // === Módulo: Modo Criativo (WASD + Voo livre sem PointerLock) ===
    const teclas = {{}};
    let modoAtivo = 'orbita';
    let olhando = false;
    let ultimoX = 0;
    let ultimoY = 0;
    let yaw = 0;
    let pitch = 0;
    const sensibilidade = 0.004;

    const btnOrbita = document.getElementById('btn-orbita');
    const btnCriativo = document.getElementById('btn-criativo');
    const infoEl = document.getElementById('info');
    const miraEl = document.getElementById('mira');

    function sincronizarAngulosDaCamera() {{
      const euler = new THREE.Euler(0, 0, 0, 'YXZ');
      euler.setFromQuaternion(camera.quaternion);
      yaw = euler.y;
      pitch = Math.max(-Math.PI / 2 + 0.05, Math.min(Math.PI / 2 - 0.05, euler.x));
    }}

    function aplicarRotacaoCamera() {{
      const euler = new THREE.Euler(pitch, yaw, 0, 'YXZ');
      camera.quaternion.setFromEuler(euler);
    }}

    function atualizarUI() {{
      if (modoAtivo === 'criativo') {{
        btnCriativo.classList.add('ativo');
        btnOrbita.classList.remove('ativo');
        infoEl.innerHTML =
          '<strong>Modo Criativo (WASD)</strong><br/>' +
          'Arraste o mouse: olhar · WASD: mover · Espaço: subir · Shift/C: descer · Ctrl: correr';
        miraEl.style.display = 'block';
        renderer.domElement.style.cursor = olhando ? 'grabbing' : 'grab';
      }} else {{
        btnOrbita.classList.add('ativo');
        btnCriativo.classList.remove('ativo');
        infoEl.innerHTML =
          '<strong>Campus IFCE 3D (Órbita)</strong><br/>' +
          'Arraste para girar · Scroll para zoom · Botão direito para mover';
        miraEl.style.display = 'none';
        renderer.domElement.style.cursor = 'default';
      }}
    }}

    btnOrbita.addEventListener('click', () => {{
      modoAtivo = 'orbita';
      olhando = false;
      controls.enabled = true;
      atualizarUI();
    }});

    btnCriativo.addEventListener('click', () => {{
      modoAtivo = 'criativo';
      controls.enabled = false;
      // Garante foco no iframe para capturar as teclas WASD imediatamente
      window.focus();
      if (camera.position.y > 40) {{
        camera.position.set(center.x, Math.max(center.y + {altura_inicial}, 2.0), center.z + 25);
        camera.lookAt(center.x, Math.max(center.y + {altura_inicial}, 2.0), center.z);
      }}
      sincronizarAngulosDaCamera();
      atualizarUI();
    }});

    renderer.domElement.addEventListener('mousedown', (e) => {{
      if (modoAtivo !== 'criativo') return;
      olhando = true;
      ultimoX = e.clientX;
      ultimoY = e.clientY;
      window.focus();
      atualizarUI();
    }});

    window.addEventListener('mouseup', () => {{
      if (!olhando) return;
      olhando = false;
      if (modoAtivo === 'criativo') atualizarUI();
    }});

    window.addEventListener('mousemove', (e) => {{
      if (modoAtivo !== 'criativo' || !olhando) return;
      const dx = e.clientX - ultimoX;
      const dy = e.clientY - ultimoY;
      ultimoX = e.clientX;
      ultimoY = e.clientY;

      yaw -= dx * sensibilidade;
      pitch = Math.max(-Math.PI / 2 + 0.05, Math.min(Math.PI / 2 - 0.05, pitch - dy * sensibilidade));
      aplicarRotacaoCamera();
    }});

    window.addEventListener('keydown', (e) => {{
      teclas[e.code] = true;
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
      if (modoAtivo !== 'criativo') return;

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

      if (teclas['Space']) camera.position.y += vel * dt;
      if (teclas['ShiftLeft'] || teclas['ShiftRight'] || teclas['KeyC']) {{
        camera.position.y = Math.max(0.5, camera.position.y - vel * dt);
      }}
    }}
    """
