# =====================================================
# APROPRIAÇÃO DE NOMES DAS SALAS E LABORATÓRIOS
# Sobrescreve apenas as salas geradas automaticamente
# pelo fatiarBlocoEmSalas() no visualizador 3D.
#
# Formato do código da sala:
#   T-01, T-02...  -> Térreo
#   S1-01, S1-02... -> 1º Andar Superior
#   S2-01, S2-02... -> 2º Andar Superior (e assim por diante)
#
# Ações suportadas pelo personagem:
#   'explorar', 'estudar', 'ler', 'comer', 'celular', 'assistir', 'dancar'
# =====================================================

NOMES_SALAS = {
    "b1": {
        "T-01": {
            "nome": "Auditório Principal",
            "acao": "assistir",
            "desc": "Palestras, seminários e eventos",
        },
    },
    "b2": {
        "T-01": {
            "nome": "Bloco da Pesquisa",
            "acao": "estudar",
            "desc": "Projetos de pesquisa e extensão",
        },
    },
    "b4": {
        "T-01": {
            "nome": "Teatro",
            "acao": "assistir",
            "desc": "Apresentações culturais e ensaios",
        },
    },
    "b10": {
        "T-01": {
            "nome": "Ginásio / DEMEL",
            "acao": "dancar",
            "desc": "Atividades esportivas e eventos",
        },
    },
    "b16": {
        "T-01": {
            "nome": "Mini Refeitório",
            "acao": "comer",
            "desc": "Lanches rápidos",
        },
    },
    "b18": {
        "T-01": {
            "nome": "Piscina",
            "acao": "celular",
            "desc": "Área aquática e convivência",
        },
    },
    "b21": {
        "T-01": {
            "nome": "Refeitório",
            "acao": "comer",
            "desc": "Almoço e lanche",
        },
    },
    "b23": {
        "T-01": {
            "nome": "Biblioteca Central",
            "acao": "ler",
            "desc": "Acervo e mesas de estudo",
        },
        "S1-04": {
            "nome": "Lab. de Telemática",
            "acao": "estudar",
            "desc": "Computadores e redes",
        },
    },
}
