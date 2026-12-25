# mod_camera_mobile.py
# Controles Mobile adaptados para o Campus IFCE 3D (OrbitControls + Modo Andar)

def get_js_camera_mobile() -> str:
    return r"""
    // =====================================================
    // MÓDULO MOBILE (CAMPUS IFCE 3D)
    // 1. Destrava toque nativo (touch-action: none) no canvas
    // 2. Analógico virtual (esquerdo) + Look touch (direito) no modo Andar
    // =====================================================
    (function initIFCEMobileControls() {
      const domCanvas = renderer.domElement;
      domCanvas.style.touchAction = 'none';
      domCanvas.style.userSelect = 'none';
      domCanvas.style.webkitUserSelect = 'none';
      domCanvas.style.webkitTouchCallout = 'none';
      document.body.style.overscrollBehavior = 'none';

      // Cria o analógico virtual (oculto por padrão; aparece só no modo Andar)
      const padContainer = document.createElement('div');
      padContainer.id = 'mobile-walk-pad';
      padContainer.style.cssText = `
        position: fixed;
        bottom: 28px;
        left: 24px;
        width: 112px;
        height: 112px;
        border-radius: 50%;
        background: rgba(15, 23, 42, 0.55);
        border: 2px solid rgba(56, 189, 248, 0.65);
        display: none;
        align-items: center;
        justify-content: center;
        z-index: 9999;
        touch-action: none;
      `;

      const knob = document.createElement('div');
      knob.style.cssText = `
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: rgba(56, 189, 248, 0.85);
        box-shadow: 0 2px 10px rgba(0,0,0,0.4);
        transform: translate(0px, 0px);
        pointer-events: none;
      `;
      padContainer.appendChild(knob);
      const containerCena = document.getElementById('cena-container') || document.body;
      containerCena.appendChild(zonaJoy); // coloca dentro do #cena-container!

      // Vetor de movimento do analógico (-1 a 1)
      const walkJoy = { active: false, id: null, dx: 0, dy: 0 };
      const maxRadius = 36;
      let padCenter = { x: 0, y: 0 };

      padContainer.addEventListener('touchstart', (e) => {
        if (e.cancelable) e.preventDefault();
        const t = e.changedTouches[0];
        walkJoy.active = true;
        walkJoy.id = t.identifier;
        const rect = padContainer.getBoundingClientRect();
        padCenter = { x: rect.left + rect.width / 2, y: rect.top + rect.height / 2 };
      }, { passive: false });

      padContainer.addEventListener('touchmove', (e) => {
        if (!walkJoy.active) return;
        if (e.cancelable) e.preventDefault();
        for (let i = 0; i < e.changedTouches.length; i++) {
          const t = e.changedTouches[i];
          if (t.identifier === walkJoy.id) {
            let rx = t.clientX - padCenter.x;
            let ry = t.clientY - padCenter.y;
            const dist = Math.hypot(rx, ry);
            if (dist > maxRadius) {
              rx = (rx / dist) * maxRadius;
              ry = (ry / dist) * maxRadius;
            }
            knob.style.transform = `translate(${rx}px, ${ry}px)`;
            walkJoy.dx = rx / maxRadius;
            walkJoy.dy = ry / maxRadius;
            break;
          }
        }
      }, { passive: false });

      function resetJoy(e) {
        for (let i = 0; i < e.changedTouches.length; i++) {
          if (e.changedTouches[i].identifier === walkJoy.id) {
            walkJoy.active = false;
            walkJoy.id = null;
            walkJoy.dx = 0;
            walkJoy.dy = 0;
            knob.style.transform = 'translate(0px, 0px)';
            break;
          }
        }
      }
      padContainer.addEventListener('touchend', resetJoy, { passive: true });
      padContainer.addEventListener('touchcancel', resetJoy, { passive: true });

      // Cria a área invisível no canto inferior esquerdo (fica acima da legenda)
const zonaJoy = document.createElement('div');
zonaJoy.id = 'zona-joy-roblox';
zonaJoy.style.cssText = `
  position: absolute;
  left: 0;
  bottom: 48px;
  width: 48%;
  height: 45%;
  z-index: 950;
  touch-action: none;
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

// Garante que fique DENTRO do #cena-container para aparecer em Tela Cheia
const alvoFS = document.getElementById('cena-container') || document.body;
alvoFS.appendChild(zonaJoy);

// Variáveis globais lidas no animate() do mod_visualizador_3d.py
window.joyMoveX = 0;
window.joyMoveZ = 0;

let touchIdJoy = null;
let centroX = 0, centroY = 0;
const raioMax = 45;

zonaJoy.addEventListener('touchstart', (e) => {{
  if (touchIdJoy !== null) return;
  const t = e.changedTouches[0];
  touchIdJoy = t.identifier;

  const rect = zonaJoy.getBoundingClientRect();
  centroX = t.clientX - rect.left;
  centroY = t.clientY - rect.top;

  baseJoy.style.left = centroX + 'px';
  baseJoy.style.top = centroY + 'px';
  baseJoy.style.opacity = '1';
  pinoJoy.style.transform = 'translate(-50%, -50%)';
}}, {{ passive: false }});

zonaJoy.addEventListener('touchmove', (e) => {{
  if (touchIdJoy === null) return;
  for (const t of e.changedTouches) {{
    if (t.identifier === touchIdJoy) {{
      e.preventDefault();
      const rect = zonaJoy.getBoundingClientRect();
      let dx = (t.clientX - rect.left) - centroX;
      let dy = (t.clientY - rect.top) - centroY;

      const dist = Math.hypot(dx, dy);
      if (dist > raioMax) {{
        dx = (dx / dist) * raioMax;
        dy = (dy / dist) * raioMax;
      }}

      pinoJoy.style.transform = `translate(calc(-50% + ${{dx}}px), calc(-50% + ${{dy}}px))`;
      window.joyMoveX = dx / raioMax;
      window.joyMoveZ = dy / raioMax;
    }}
  }}
}}, {{ passive: false }});

function finalizarToqueJoy(e) {{
  for (const t of e.changedTouches) {{
    if (t.identifier === touchIdJoy) {{
      touchIdJoy = null;
      window.joyMoveX = 0;
      window.joyMoveZ = 0;
      baseJoy.style.opacity = '0';
      pinoJoy.style.transform = 'translate(-50%, -50%)';
    }}
  }}
}}

zonaJoy.addEventListener('touchend', finalizarToqueJoy);
zonaJoy.addEventListener('touchcancel', finalizarToqueJoy);




      // Olhar em volta no modo Andar arrastando fora do analógico
      let lookId = null;
      let lastX = 0;
      let lastY = 0;
      const euler = new THREE.Euler(0, 0, 0, 'YXZ');

      function isModoAndarAtivo() {
        return padContainer.style.display === 'flex';
      }

      domCanvas.addEventListener('touchstart', (e) => {
        if (!isModoAndarAtivo()) return;
        const t = e.changedTouches[0];
        if (lookId === null && t.identifier !== walkJoy.id) {
          lookId = t.identifier;
          lastX = t.clientX;
          lastY = t.clientY;
        }
      }, { passive: true });

      domCanvas.addEventListener('touchmove', (e) => {
        if (!isModoAndarAtivo() || lookId === null) return;
        if (e.cancelable) e.preventDefault();
        for (let i = 0; i < e.changedTouches.length; i++) {
          const t = e.changedTouches[i];
          if (t.identifier === lookId) {
            const dx = t.clientX - lastX;
            const dy = t.clientY - lastY;
            lastX = t.clientX;
            lastY = t.clientY;

            euler.setFromQuaternion(camera.quaternion);
            euler.y -= dx * 0.0055;
            euler.x -= dy * 0.0055;
            euler.x = Math.max(-Math.PI / 2.2, Math.min(Math.PI / 2.2, euler.x));
            camera.quaternion.setFromEuler(euler);
            break;
          }
        }
      }, { passive: false });

      function endLook(e) {
        for (let i = 0; i < e.changedTouches.length; i++) {
          if (e.changedTouches[i].identifier === lookId) {
            lookId = null;
            break;
          }
        }
      }
      domCanvas.addEventListener('touchend', endLook, { passive: true });
      domCanvas.addEventListener('touchcancel', endLook, { passive: true });

      // Atualiza o movimento do modo Andar a cada frame
      const _forward = new THREE.Vector3();
      const _right = new THREE.Vector3();

      window.atualizarCameraMobile = function(dt = 0.016) {
        if (!isModoAndarAtivo()) return;
        if (Math.abs(walkJoy.dx) < 0.05 && Math.abs(walkJoy.dy) < 0.05) return;

        const vel = 14.0 * dt;
        camera.getWorldDirection(_forward);
        _forward.y = 0;
        _forward.normalize();
        _right.crossVectors(_forward, camera.up).normalize();

        camera.position.addScaledVector(_forward, -walkJoy.dy * vel);
        camera.position.addScaledVector(_right, walkJoy.dx * vel);
      };

      // mover o estudante
      window.atualizarCameraMobile = function(dt = 0.016) {
        if (!isModoAndarAtivo()) return;
        if (Math.abs(walkJoy.dx) < 0.05 && Math.abs(walkJoy.dy) < 0.05) return;

        const vel = 12.0 * dt;
        
        // Direção baseada na câmera
        const forward = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
        forward.y = 0;
        forward.normalize();
        const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);
        right.y = 0;
        right.normalize();

        const moveDir = new THREE.Vector3()
          .addScaledVector(forward, -walkJoy.dy)
          .addScaledVector(right, walkJoy.dx)
          .normalize();

        grupoEstudante.position.addScaledVector(moveDir, vel);
        
        // Rotaciona o estudante na direção que ele está andando
        const angulo = Math.atan2(moveDir.x, moveDir.z);
        grupoEstudante.rotation.y = angulo;

        // Animação simples de passos (balanço das pernas)
        const tempo = Date.now() * 0.012;
        pernaE.rotation.x = Math.sin(tempo) * 0.5;
        pernaD.rotation.x = -Math.sin(tempo) * 0.5;
      };

      // Exibe ou oculta o analógico conforme o botão ativo
      window.definirModoMobileAndar = function(ativo) {
        padContainer.style.display = ativo ? 'flex' : 'none';
      };
    })();
    """
  
