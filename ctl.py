""" Request controller.

Classes neste módulo:
    - :py:class:`TabuleiroJogador` guarda o estado individual de cada jogador.
    - :py:class:`Facade` handle gui requests.

.. codeauthor:: Carlo Oliveira <carlo@nce.ufrj.br>

Changelog
---------
.. versionadded::    26.11
   |br| Initial class implementation (30).

|   **Open Source Notification:** This file is part of open source program **Azul**
|   **Copyright © 2026  Carlo Oliveira** <carlo@nce.ufrj.br>,
|   **SPDX-License-Identifier:** `GNU General Public License v3.0 or later <https://is.gd/3Udt>`_.
|   `Labase <https://labase.github.io/>`_ - `NCE <https://portal.nce.ufrj.br>`_ - `UFRJ <https://ufrj.br/>`_.
"""
import unittest
from random import choice, shuffle

PECAS = 20
CORES = 5
EXPO = {2: 5, 3: 7, 4: 9}
NOMES_CORES = {
    0: "Cinza-azulado",
    1: "Amarelo",
    2: "Salmão",
    3: "Marrom",
    4: "Verde-água",
}


class TabuleiroJogador:
    """Representa o estado individual de um jogador (linhas de modelo, penalidades e pontos)."""
    def __init__(self, nome):
        self.nome = nome
        self.linhas_modelo = [[] for _ in range(5)]
        self.penalidades = []
        self.pontos = 0

    def linha_aceita_cor(self, idx_linha, cor):
        linha = self.linhas_modelo[idx_linha]
        capacidade = idx_linha + 1
        if len(linha) >= capacidade:
            return False
        if linha and linha[0] != cor:
            return False
        return True

    def adicionar_pecas_na_linha(self, idx_linha, pecas):
        capacidade = idx_linha + 1
        espaco_livre = capacidade - len(self.linhas_modelo[idx_linha])
        self.linhas_modelo[idx_linha].extend(pecas[:espaco_livre])
        self.penalidades.extend(pecas[espaco_livre:])


class Facade:
    """handle gui requests"""
    def __init__(self, azul_gui, jogadores=2):
        self.azul_gui = azul_gui
        self.fabrica = self.inicia_fabrica()
        self.expo = EXPO[jogadores]
        self.expositores = self.inicia_expositores()
        self.centro = []
        self.conjunto = []
        self.discos = []

        self.humano = TabuleiroJogador("Você")
        self.computador = TabuleiroJogador("Computador")
        self.ultimo_log = "Sua vez: clique em um azulejo nos expositores."

    # Propriedades de compatibilidade para manter acesso direto ao tabuleiro do humano
    @property
    def linhas_modelo(self):
        return self.humano.linhas_modelo

    @property
    def penalidades(self):
        return self.humano.penalidades

    def inicia_fabrica(self):
        """ Embaralha os ladrilhos e adiciona na fábrica. """
        fabrica = [f"{peca}_{cor}" for peca in range(PECAS) for cor in range(CORES)]
        shuffle(fabrica)
        return fabrica

    def inicia_expositores(self):
        """ Posiciona cada ladrilhos nos expositores e embaralha os mesmos."""
        expo = [f"expo{self.fabrica.pop()}#{pos}_{expo}" for pos in range(4) for expo in range(self.expo)]
        shuffle(expo)
        return expo

    def escolhe_ladrilho_exposto(self, ladrilho, expositor):
        self.conjunto = [exposto for exposto in expositor if ladrilho in exposto]
        pass

    def escolhe_linha_do_modelo(self, linha):
        pass

    def sortear_para_expositores(self):
        """Retira 4 peças aleatórias da fábrica para cada disco expositor e salva o estado."""
        self.discos = [
            [int(self.fabrica.pop().split("_")[1]) for _ in range(4)]
            for _ in range(self.expo)
        ]
        return self.discos

    def _aplicar_jogada_disco(self, jogador, idx_disco, cor_alvo, idx_linha):
        """Executa a coleta em um disco para qualquer jogador (humano ou computador)."""
        pecas_disco = [int(c) for c in self.discos[idx_disco]]
        if not pecas_disco or cor_alvo not in pecas_disco:
            return False
        if not jogador.linha_aceita_cor(idx_linha, cor_alvo):
            return False

        selecionados = [c for c in pecas_disco if c == cor_alvo]
        excedentes_centro = [c for c in pecas_disco if c != cor_alvo]

        self.discos[idx_disco] = []
        self.centro.extend(excedentes_centro)
        jogador.adicionar_pecas_na_linha(idx_linha, selecionados)
        return len(selecionados)

    def executar_jogada_humano(self, idx_disco, cor_escolhida, idx_linha):
        """Executa apenas a jogada do humano e prepara o turno do computador."""
        cor_alvo = int(cor_escolhida)
        qtd_humano = self._aplicar_jogada_disco(self.humano, idx_disco, cor_alvo, idx_linha)
        if not qtd_humano:
            return False

        self.ultimo_log = (
            f"Você pegou {qtd_humano}x {NOMES_CORES[cor_alvo]} (linha {idx_linha + 1}). "
            "Computador pensando..."
        )
        return True

    def executar_turno_computador(self):
        """Executa a jogada do computador após o tempo de espera."""
        msg_pc = self.jogar_turno_computador()
        self.ultimo_log = f"{msg_pc} Sua vez!"

    def jogar_turno_computador(self):
        """IA simples: escolhe um disco com peças, uma cor disponível e a melhor linha válida."""
        discos_ativos = [
            (idx, pecas) for idx, pecas in enumerate(self.discos) if pecas
        ]
        if not discos_ativos:
            return "Todos os expositores estão vazios!"

        idx_disco, pecas_disco = choice(discos_ativos)
        cor_pc = int(choice(pecas_disco))
        qtd_pc = sum(1 for c in pecas_disco if int(c) == cor_pc)

        # Tenta encontrar uma linha válida cujo tamanho seja próximo da quantidade coletada
        linhas_validas = [
            i for i in range(5) if self.computador.linha_aceita_cor(i, cor_pc)
        ]

        if linhas_validas:
            # Prioriza a linha válida mais próxima da quantidade de peças para evitar sobras
            melhor_linha = min(linhas_validas, key=lambda i: abs((i + 1 - len(self.computador.linhas_modelo[i])) - qtd_pc))
            self._aplicar_jogada_disco(self.computador, idx_disco, cor_pc, melhor_linha)
            return f"Computador pegou {qtd_pc}x {NOMES_CORES[cor_pc]} do disco {idx_disco + 1} para a linha {melhor_linha + 1}."

        # Se nenhuma linha aceitar a cor, o computador joga diretamente nas próprias penalidades
        pecas_norm = [int(c) for c in pecas_disco]
        selecionados = [c for c in pecas_norm if c == cor_pc]
        excedentes = [c for c in pecas_norm if c != cor_pc]
        self.discos[idx_disco] = []
        self.centro.extend(excedentes)
        self.computador.penalidades.extend(selecionados)
        return f"Computador pegou {qtd_pc}x {NOMES_CORES[cor_pc]} e enviou para as penalidades."


from unittest import TestCase


class FacadeTestCase(TestCase):
    def setUp(self):
        self.fx = Facade

    def tearDown(self):
        pass

    def test_fabricantes(self):
        fb = self.fx.inicia_fabrica(None)
        self.assertIn('1_4', fb)
        self.assertEqual(len(fb), 100)

    def test_expositores(self):
        fbr = self.fx(None)
        xp = fbr.inicia_expositores()
        self.assertIn('1_1', [xpu[-3:] for xpu in xp])
        self.assertEqual(len(xp), 20)


if __name__ == '__main__':
    unittest.main()
