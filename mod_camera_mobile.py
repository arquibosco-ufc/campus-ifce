# mod_camera_mobile.py
# Controles Mobile adaptados para o Campus IFCE 3D (Manivela dinâmica estilo Roblox)

def get_js_camera_mobile() -> str:
    return r"""
    // =====================================================
    // MÓDULO MOBILE (CAMPUS IFCE 3D)
    // Manivela dinâmica estilo Roblox (aparece ao tocar e some ao soltar)
    // =====================================================
    (function initIFCEMobileControls() {
      const domCanvas = renderer.domElement;
      domCanvas.style.touchAction = 'none';
      domCanvas.style.userSelect = 'none';
      domCanvas.style.webkitUserSelect = 'none';
      domCanvas.style.webkitTouchCallout = 'none';
      document.body.style.overscrollBehavior = 'none';

      // Cria a área invisível no canto inferior esquerdo (fica acima da legenda)
      const zonaJoy = document.createElement('div');
      zonaJoy.id = 'zona-joy-roblox';
      zonaJoy.style.cssText = `
        pointer-events: auto;
        position: absolute;
        left: 0;
        bottom: 48px;
        width: 48%;
        height: 45%;
        z-index: 99999;
        touch-action: none;
        display: none;
      `;

      // Base translúcida (começa invisível)
      const baseJoy = document.createElement('div');
      baseJoy.style.cssText = `
        position: absolute;
        width: 110px;
        height: 110px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.14);
        border: 2px solid rgba(255, 255, 255, 0.35);
        transform: translate(-50%, -50%);
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.12s ease;
      `;

      // Bolinha interna (thumb)
      const pinoJoy = document.createElement('div');
      pinoJoy.style.cssText = `
        position: absolute;
        left: 50%;
        top: 50%;
        width: 46px;
        height: 46px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.45);
        transform: translate(-50%, -50%);
        pointer-events: none;
      `;

      baseJoy.appendChild(pinoJoy);
      zonaJoy.appendChild(baseJoy);

      // Coloca DENTRO do #cena-container para continuar visível em Tela Cheia
      const containerCena = document.getElementById('cena-container') || document.body;
      containerCena.appendChild(zonaJoy);

      // Variáveis globais lidas no animate() do mod_visualizador_3d.py
      window.joyMoveX = 0;
      window.joyMoveZ = 0;

      let touchIdJoy = null;
      let centroX = 0;
      let centroY = 0;
      const raioMax = 45;

      zonaJoy.addEventListener('touchstart', (e) => {
        if (touchIdJoy !== null) return;
        if (e.cancelable) e.preventDefault();
        const t = e.changedTouches[0];
        touchIdJoy = t.identifier;

        const rect = zonaJoy.getBoundingClientRect();
        centroX = t.clientX - rect.left;
        centroY = t.clientY - rect.top;

        baseJoy.style.left = centroX + 'px';
        baseJoy.style.top = centroY + 'px';
        baseJoy.style.opacity = '1';
        pinoJoy.style.transform = 'translate(-50%, -50%)';
      }, { passive: false });

      zonaJoy.addEventListener('touchmove', (e) => {
        if (touchIdJoy === null) return;
        for (const t of e.changedTouches) {
          if (t.identifier === touchIdJoy) {
            if (e.cancelable) e.preventDefault();
            const rect = zonaJoy.getBoundingClientRect();
            let dx = (t.clientX - rect.left) - centroX;
            let dy = (t.clientY - rect.top) - centroY;

            const dist = Math.hypot(dx, dy);
            if (dist > raioMax) {
              dx = (dx / dist) * raioMax;
              dy = (dy / dist) * raioMax;
            }

            pinoJoy.style.transform = `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px))`;
            window.joyMoveX = dx / raioMax;
            window.joyMoveZ = dy / raioMax;
          }
        }
      }, { passive: false });

      function finalizarToqueJoy(e) {
        for (const t of e.changedTouches) {
          if (t.identifier === touchIdJoy) {
            touchIdJoy = null;
            window.joyMoveX = 0;
            window.joyMoveZ = 0;
            baseJoy.style.opacity = '0';
            pinoJoy.style.transform = 'translate(-50%, -50%)';
          }
        }
      }

      zonaJoy.addEventListener('touchend', finalizarToqueJoy, { passive: true });
      zonaJoy.addEventListener('touchcancel', finalizarToqueJoy, { passive: true });

      // Compatibilidade com as chamadas do mod_visualizador_3d.py
      window.atualizarCameraMobile = function() {};
      window.definirModoMobileAndar = function(ativo) {
        zonaJoy.style.display = ativo ? 'block' : 'none';
        if (!ativo) {
          window.joyMoveX = 0;
          window.joyMoveZ = 0;
          baseJoy.style.opacity = '0';
        }
      };
    })();
    """
