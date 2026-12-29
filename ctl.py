""" Request controller.

Classes neste módulo:
    - :py:class:`TabuleiroJogador` guarda o estado individual de cada jogador.
    - :py:class:`Facade` interface única entre a GUI e as regras do jogo.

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

from random import shuffle, choice

PECAS = 20
CORES = 5
EXPO = {2: 5, 3: 7, 4: 9}
NOMES_CORES = {
    0: "Azul",
    1: "Amarelo",
    2: "Vermelho",
    3: "Preto",
    4: "Branco",
}


class TabuleiroJogador:
    """Representa o tabuleiro individual de um jogador (linhas de modelo e penalidades)."""
    def __init__(self, nome):
        self.nome = nome
        self.linhas_modelo = [[] for _ in range(5)]
        self.penalidades = []
        self.pontos = 0

    def linha_aceita_cor(self, idx_linha, cor_alvo):
        linha_atual = self.linhas_modelo[idx_linha]
        capacidade = idx_linha + 1
        if len(linha_atual) >= capacidade:
            return False
        if linha_atual and linha_atual[0] != cor_alvo:
            return False
        return True

    def adicionar_pecas_na_linha(self, idx_linha, pecas):
        capacidade = idx_linha + 1
        vagas = capacidade - len(self.linhas_modelo[idx_linha])
        self.linhas_modelo[idx_linha].extend(pecas[:vagas])
        if len(pecas) > vagas:
            self.penalidades.extend(pecas[vagas:])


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
        self.ficha_primeiro_no_centro = True
        self.proximo_primeiro = None

        self.humano = TabuleiroJogador("Você")
        self.computador = TabuleiroJogador("Computador")
        self.ultimo_log = "Sua vez: clique em um azulejo nos expositores ou no centro."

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
        """Retira 4 peças aleatórias da fábrica para cada disco expositor e reinicia o centro."""
        self.centro = []
        self.ficha_primeiro_no_centro = True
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

    def _aplicar_jogada_centro(self, jogador, cor_alvo, idx_linha):
        """Executa a coleta no centro da mesa, mantendo as demais cores no centro."""
        pecas_centro = [int(c) for c in self.centro]
        if not pecas_centro or cor_alvo not in pecas_centro:
            return False
        if not jogador.linha_aceita_cor(idx_linha, cor_alvo):
            return False

        selecionados = [c for c in pecas_centro if c == cor_alvo]
        restantes_centro = [c for c in pecas_centro if c != cor_alvo]

        if self.ficha_primeiro_no_centro:
            self.ficha_primeiro_no_centro = False
            self.proximo_primeiro = jogador
            jogador.penalidades.append("primeiro")

        self.centro = restantes_centro
        jogador.adicionar_pecas_na_linha(idx_linha, selecionados)
        return len(selecionados)

    def executar_jogada_humano(self, origem, idx_disco, cor_escolhida, idx_linha):
        """Executa a jogada do humano (de disco ou do centro) e prepara o turno do PC."""
        cor_alvo = int(cor_escolhida)
        if origem == "disco":
            qtd_humano = self._aplicar_jogada_disco(self.humano, idx_disco, cor_alvo, idx_linha)
            local_txt = f"do disco {idx_disco + 1}"
        else:
            qtd_humano = self._aplicar_jogada_centro(self.humano, cor_alvo, idx_linha)
            local_txt = "do centro da mesa"

        if not qtd_humano:
            return False

        self.ultimo_log = (
            f"Você pegou {qtd_humano}x {NOMES_CORES[cor_alvo]} {local_txt} (linha {idx_linha + 1}). "
            "Computador pensando..."
        )
        return True

    def executar_turno_computador(self):
        """Executa a jogada do computador após o tempo de espera."""
        msg_pc = self.jogar_turno_computador()
        self.ultimo_log = f"{msg_pc} Sua vez!"

    def jogar_turno_computador(self):
        """IA: escolhe entre os discos ativos e o centro da mesa e preenche a melhor linha."""
        fontes = [("disco", idx, pecas) for idx, pecas in enumerate(self.discos) if pecas]
        if self.centro:
            fontes.append(("centro", None, self.centro))

        if not fontes:
            return "Fim da rodada! Todas as peças da mesa foram coletadas."

        origem, idx_disco, pecas_fonte = choice(fontes)
        cor_pc = int(choice(pecas_fonte))
        qtd_pc = sum(1 for c in pecas_fonte if int(c) == cor_pc)

        linhas_validas = [
            i for i in range(5) if self.computador.linha_aceita_cor(i, cor_pc)
        ]

        if linhas_validas:
            melhor_linha = min(
                linhas_validas,
                key=lambda i: abs((i + 1 - len(self.computador.linhas_modelo[i])) - qtd_pc),
            )
            if origem == "disco":
                self._aplicar_jogada_disco(self.computador, idx_disco, cor_pc, melhor_linha)
                return f"Computador pegou {qtd_pc}x {NOMES_CORES[cor_pc]} do disco {idx_disco + 1} para a linha {melhor_linha + 1}."
            else:
                self._aplicar_jogada_centro(self.computador, cor_pc, melhor_linha)
                return f"Computador pegou {qtd_pc}x {NOMES_CORES[cor_pc]} do centro para a linha {melhor_linha + 1}."

        pecas_norm = [int(c) for c in pecas_fonte]
        selecionados = [c for c in pecas_norm if c == cor_pc]
        restantes = [c for c in pecas_norm if c != cor_pc]

        if origem == "disco":
            self.discos[idx_disco] = []
            self.centro.extend(restantes)
        else:
            if self.ficha_primeiro_no_centro:
                self.ficha_primeiro_no_centro = False
                self.proximo_primeiro = self.computador
                self.computador.penalidades.append("primeiro")
            self.centro = restantes

        self.computador.penalidades.extend(selecionados)
        return f"Computador pegou {qtd_pc}x {NOMES_CORES[cor_pc]} e enviou para as penalidades."

