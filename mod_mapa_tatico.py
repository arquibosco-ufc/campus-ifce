def gerar_js_mapa_tatico() -> str:
    return """
    // =====================================================
    // MAPA TÁTICO COM NÉVOA DE GUERRA + WAYPOINT
    // =====================================================
    const modalMapa = document.getElementById('modal-mapa-ac');
    const canvasMapa = document.getElementById('canvas-mapa-ac');
    const ctxMapa = canvasMapa.getContext('2d');
    const pontosRevelados = [];
    let waypointAtivo = null;

    function mundoParaMapa(wx, wz) {
      const s = 3.0; // escala
      return {
        x: canvasMapa.width / 2 + (wx - center.x) * s,
        y: canvasMapa.height / 2 + (wz - center.z) * s
      };
    }

    function desenharMapaAC() {
      ctxMapa.fillStyle = '#0d1117';
      ctxMapa.fillRect(0, 0, canvasMapa.width, canvasMapa.height);

      // Névoa: áreas já visitadas ficam mais claras
      pontosRevelados.forEach((p) => {
        const mp = mundoParaMapa(p.x, p.z);
        ctxMapa.fillStyle = 'rgba(56, 189, 248, 0.08)';
        ctxMapa.beginPath();
        ctxMapa.arc(mp.x, mp.y, 42, 0, Math.PI * 2);
        ctxMapa.fill();
      });

      // Blocos descobertos
      Object.entries(CATALOGO_BLOCOS).forEach(([chave, spec]) => {
        if (spec.sx === null || !visitados.has(chave)) return;
        const p = mundoParaMapa(center.x + spec.sx, center.z + spec.sz);
        ctxMapa.fillStyle = '#' + spec.cor.toString(16).padStart(6, '0');
        ctxMapa.fillRect(p.x - 10, p.y - 6, 20, 12);
        ctxMapa.fillStyle = '#fff';
        ctxMapa.font = '10px sans-serif';
        ctxMapa.fillText(spec.num, p.x - 4, p.y + 4);
      });

      // Waypoint marcado pelo jogador
      if (waypointAtivo) {
        const wp = mundoParaMapa(waypointAtivo.x, waypointAtivo.z);
        const jp = mundoParaMapa(grupoEstudante.position.x, grupoEstudante.position.z);
        ctxMapa.strokeStyle = '#f0b429';
        ctxMapa.setLineDash([5, 5]);
        ctxMapa.beginPath();
        ctxMapa.moveTo(jp.x, jp.y);
        ctxMapa.lineTo(wp.x, wp.y);
        ctxMapa.stroke();
        ctxMapa.setLineDash([]);
        ctxMapa.fillStyle = '#f0b429';
        ctxMapa.beginPath();
        ctxMapa.arc(wp.x, wp.y, 6, 0, Math.PI * 2);
        ctxMapa.fill();
      }

      // Jogador
      const jp = mundoParaMapa(grupoEstudante.position.x, grupoEstudante.position.z);
      ctxMapa.fillStyle = '#3fb950';
      ctxMapa.beginPath();
      ctxMapa.arc(jp.x, jp.y, 5, 0, Math.PI * 2);
      ctxMapa.fill();
    }

    const alternarMapaAC = () => {
      const abrindo = modalMapa.style.display !== 'flex';
      modalMapa.style.display = abrindo ? 'flex' : 'none';
      if (abrindo) desenharMapaAC();
    };

    document.getElementById('btn-mapa-ac').addEventListener('click', alternarMapaAC);
    window.addEventListener('keydown', (e) => {
      if (e.key.toLowerCase() === 'm') alternarMapaAC();
      if (e.key === 'Escape') modalMapa.style.display = 'none';
    });

    canvasMapa.addEventListener('click', (e) => {
      const rect = canvasMapa.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      waypointAtivo = {
        x: center.x + (mx - canvasMapa.width / 2) / 3.0,
        z: center.z + (my - canvasMapa.height / 2) / 3.0
      };
      desenharMapaAC();
    });
    """
