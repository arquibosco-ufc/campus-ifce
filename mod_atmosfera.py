def gerar_js_atmosfera() -> str:
    return r"""
    // =====================================================
    // MÓDULO DE ATMOSFERA (DIA/NOITE, SOMBRAS E LUZES)
    // =====================================================
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    // Habilita sombra em todos os blocos e no terreno
    function ativarSombras(obj, receber = true, projetar = true) {
      obj.traverse((child) => {
        if (child.isMesh) {
          child.castShadow = projetar;
          child.receiveShadow = receber;
        }
      });
    }
    ativarSombras(grupoBaseLimpa, true, false);
    ativarSombras(grupoBlocos, true, true);

    // Sol direcional com sombras dinâmicas
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.set(2048, 2048);
    dirLight.shadow.camera.near = 10;
    dirLight.shadow.camera.far = 350;
    const dShadow = 95;
    dirLight.shadow.camera.left = -dShadow;
    dirLight.shadow.camera.right = dShadow;
    dirLight.shadow.camera.top = dShadow;
    dirLight.shadow.camera.bottom = -dShadow;
    dirLight.shadow.bias = -0.0005;

    // Sol e Lua visíveis no céu (estilo blocky/game)
    const solMesh = new THREE.Mesh(
      new THREE.BoxGeometry(10, 10, 10),
      new THREE.MeshBasicMaterial({ color: 0xffe066 })
    );
    scene.add(solMesh);

    const luaMesh = new THREE.Mesh(
      new THREE.BoxGeometry(8, 8, 8),
      new THREE.MeshBasicMaterial({ color: 0xe6edf3 })
    );
    scene.add(luaMesh);

    // Postes de iluminação do campus (acendem à noite)
    const grupoPostes = new THREE.Group();
    scene.add(grupoPostes);
    const luzesNoturnas = [];
    const lampadasMeshes = [];

    const posPostes = [
      [0, 32], [-14, 18], [14, 18], [-14, 0], [14, 0],
      [-14, -16], [14, -16], [30, -16], [-30, -16], [0, 8],
    ];
    const matPoste = new THREE.MeshStandardMaterial({ color: 0x2d3748, roughness: 0.7 });

    posPostes.forEach(([px, pz]) => {
      const haste = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.24, 6, 6), matPoste);
      haste.position.set(center.x + px, 3, center.z + pz);
      haste.castShadow = true;
      grupoPostes.add(haste);

      const matLamp = new THREE.MeshBasicMaterial({ color: 0x4b5563 });
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.45, 0.8), matLamp);
      lamp.position.set(center.x + px, 6.1, center.z + pz);
      grupoPostes.add(lamp);
      lampadasMeshes.push(lamp);

      const ptLight = new THREE.PointLight(0xffd27d, 0, 28, 1.5);
      ptLight.position.set(center.x + px, 5.8, center.z + pz);
      grupoPostes.add(ptLight);
      luzesNoturnas.push(ptLight);
    });

    // Controle do tempo (0.0 a 1.0 = ciclo completo dia/noite)
    let tempoDia = 0.28; // começa de manhã ensolarada
    const VELOCIDADE_CICLO = 0.00018; // ajuste se quiser mais rápido/lento

    const corDia = new THREE.Color('#87ceeb');
    const corPorDoSol = new THREE.Color('#ff8c42');
    const corNoite = new THREE.Color('#0b1020');
    const corAtual = new THREE.Color();

    function atualizarAtmosfera() {
      tempoDia = (tempoDia + VELOCIDADE_CICLO) % 1.0;
      const angulo = tempoDia * Math.PI * 2;
      const raio = 135;

      // Órbita do Sol e da Lua
      const sx = center.x + Math.cos(angulo) * raio;
      const sy = Math.sin(angulo) * raio;
      const sz = center.z + 45;

      solMesh.position.set(sx, sy, sz);
      luaMesh.position.set(center.x - Math.cos(angulo) * raio, -sy, sz);

      // Sol projeta sombra quando está acima do horizonte
      const alturaSol = Math.sin(angulo); // -1 (meia-noite) até +1 (meio-dia)
      dirLight.position.set(sx, Math.max(20, sy), sz);

      if (alturaSol > 0.2) {
        // Dia
        corAtual.copy(corDia);
        dirLight.intensity = 1.05;
        dirLight.color.setHex(0xffffff);
        hemiLight.intensity = 1.1;
      } else if (alturaSol > -0.1) {
        // Amanhecer / Pôr do sol
        const t = (alturaSol + 0.1) / 0.3;
        corAtual.copy(corNoite).lerp(corPorDoSol, t);
        dirLight.intensity = 0.45 + t * 0.45;
        dirLight.color.setHex(0xffb36b);
        hemiLight.intensity = 0.55 + t * 0.35;
      } else {
        // Noite
        corAtual.copy(corNoite);
        dirLight.intensity = 0.18;
        dirLight.color.setHex(0x88aaff);
        hemiLight.intensity = 0.32;
      }
      scene.background.copy(corAtual);

      // Acende os postes automaticamente quando escurece
      const fatorNoite = alturaSol < 0.05 ? Math.min(1, (0.05 - alturaSol) / 0.2) : 0;
      luzesNoturnas.forEach((l) => { l.intensity = fatorNoite * 18; });
      lampadasMeshes.forEach((m) => {
        m.material.color.setHex(fatorNoite > 0.2 ? 0xffe89e : 0x4b5563);
      });
    }

    // Efeito Raio-X: deixa blocos semitransparentes para ver rotas internas
    function aplicarRaioXBlocos(ativo) {
      grupoBlocos.traverse((child) => {
        if (child.isMesh && child.material) {
          child.material.transparent = ativo;
          child.material.opacity = ativo ? 0.38 : 1.0;
          child.material.depthWrite = !ativo;
        }
      });
    }
    """
