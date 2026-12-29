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
VALORES_PENALIDADE = [-1, -1, -2, -2, -2, -3, -3]
NOMES_CORES = {
    0: "Azul",
    1: "Amarelo",
    2: "Vermelho",
    3: "Preto",
    4: "Branco",
}


class TabuleiroJogador:
    """Representa o tabuleiro individual de um jogador (linhas de modelo, parede e penalidades)."""
    def __init__(self, nome):
        self.nome = nome
        self.linhas_modelo = [[] for _ in range(5)]
        self.parede = [[False] * 5 for _ in range(5)]
        self.penalidades = []
        self.descarte = []
        self.pontos = 0

    def coluna_da_cor(self, idx_linha, cor_alvo):
        """Retorna a coluna (0..4) correspondente à cor na linha da parede."""
        return (idx_linha + cor_alvo) % 5

    def linha_aceita_cor(self, idx_linha, cor_alvo):
        linha_atual = self.linhas_modelo[idx_linha]
        capacidade = idx_linha + 1
        if len(linha_atual) >= capacidade:
            return False
        if linha_atual and linha_atual[0] != cor_alvo:
            return False
        col_parede = self.coluna_da_cor(idx_linha, cor_alvo)
        if self.parede[idx_linha][col_parede]:
            return False
        return True

    def adicionar_pecas_na_linha(self, idx_linha, pecas):
        capacidade = idx_linha + 1
        vagas = capacidade - len(self.linhas_modelo[idx_linha])
        self.linhas_modelo[idx_linha].extend(pecas[:vagas])
        if len(pecas) > vagas:
            self.penalidades.extend(pecas[vagas:])

    def _pontuar_azulejo(self, linha, col):
        """Calcula os pontos de adjacência horizontal e vertical de um azulejo recém-assentado."""
        horiz = 1
        c = col - 1
        while c >= 0 and self.parede[linha][c]:
            horiz += 1
            c -= 1
        c = col + 1
        while c < 5 and self.parede[linha][c]:
            horiz += 1
            c += 1

        vert = 1
        r = linha - 1
        while r >= 0 and self.parede[r][col]:
            vert += 1
            r -= 1
        r = linha + 1
        while r < 5 and self.parede[r][col]:
            vert += 1
            r += 1

        if horiz > 1 and vert > 1:
            return horiz + vert
        return max(horiz, vert)

    def assentar_uma_linha(self, idx_linha):
        """Assenta 1 linha específica na parede, atualiza os pontos e retorna o ganho."""
        capacidade = idx_linha + 1
        linha = self.linhas_modelo[idx_linha]
        if len(linha) != capacidade:
            return 0, None
        cor = linha[0]
        col = self.coluna_da_cor(idx_linha, cor)
        self.parede[idx_linha][col] = True
        ganho = self._pontuar_azulejo(idx_linha, col)
        if capacidade > 1:
            self.descarte.extend(linha[1:])
        self.linhas_modelo[idx_linha] = []
        self.pontos += ganho
        return ganho, cor

    def aplicar_penalidades_rodada(self):
        """Desconta as penalidades da trilha do chão e limpa a trilha."""
        qtd_penalidades = min(len(self.penalidades), len(VALORES_PENALIDADE))
        perda = sum(abs(VALORES_PENALIDADE[i]) for i in range(qtd_penalidades))
        for item in self.penalidades:
            if item != "primeiro":
                self.descarte.append(item)
        self.penalidades = []
        self.pontos = max(0, self.pontos - perda)
        return perda

    def tem_linha_horizontal_completa(self):
        """Verifica condição de encerramento da partida (ao menos 1 linha cheia na parede)."""
        return any(all(linha) for linha in self.parede)

    def calcular_bonus_finais(self):
        """Calcula bônus de fim de jogo: +2 linha completa, +7 coluna completa, +10 cor completa."""
        linhas_comp = sum(1 for r in range(5) if all(self.parede[r]))
        colunas_comp = sum(1 for c in range(5) if all(self.parede[r][c] for r in range(5)))
        cores_comp = 0
        for cor in range(5):
            if all(self.parede[r][self.coluna_da_cor(r, cor)] for r in range(5)):
                cores_comp += 1
        bonus = linhas_comp * 2 + colunas_comp * 7 + cores_comp * 10
        self.pontos += bonus
        return {
            "linhas": linhas_comp,
            "colunas": colunas_comp,
            "cores": cores_comp,
            "bonus": bonus,
        }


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
        self.rodada = 1
        self.jogo_encerrado = False
        self.fila_apuracao = []

        self.humano = TabuleiroJogador("Você")
        self.computador = TabuleiroJogador("Computador")
        self.ultimo_log = "Rodada 1 — Sua vez: clique em um azulejo nos expositores ou no centro."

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

    def _puxar_peca_fabrica(self):
        """Retira 1 peça da fábrica; se acabar, reembaralha os descartes dos jogadores."""
        if not self.fabrica:
            reaproveitadas = []
            for jogador in (self.humano, self.computador):
                for idx, cor in enumerate(jogador.descarte):
                    reaproveitadas.append(f"re{idx}_{cor}")
                jogador.descarte = []
            if reaproveitadas:
                shuffle(reaproveitadas)
                self.fabrica = reaproveitadas
        if not self.fabrica:
            return None
        return int(self.fabrica.pop().split("_")[1])

    def sortear_para_expositores(self):
        """Retira 4 peças aleatórias da fábrica para cada disco expositor e reinicia o centro."""
        self.centro = []
        self.ficha_primeiro_no_centro = True
        novos_discos = []
        for _ in range(self.expo):
            disco = []
            for _ in range(4):
                peca = self._puxar_peca_fabrica()
                if peca is not None:
                    disco.append(peca)
            novos_discos.append(disco)
        self.discos = novos_discos
        return self.discos

    def mesa_vazia(self):
        """Verifica se todos os discos expositores e o centro da mesa estão vazios."""
        return not self.centro and all(len(disco) == 0 for disco in self.discos)

    def preparar_apuracao_rodada(self):
        """Monta a fila passo a passo (peça por peça) para animar a ida à parede."""
        fila = []
        for jogador in (self.humano, self.computador):
            for idx_linha in range(5):
                if len(jogador.linhas_modelo[idx_linha]) == idx_linha + 1:
                    fila.append(("assentar", jogador, idx_linha))
            if jogador.penalidades:
                fila.append(("penalidade", jogador, None))
        fila.append(("concluir_rodada", None, None))
        self.fila_apuracao = fila
        self.ultimo_log = f"Fim da coleta da Rodada {self.rodada}! Iniciando contagem da parede..."

    def executar_proximo_passo_apuracao(self):
        """Executa 1 passo da apuração e retorna 'continuar', 'pc_inicia', 'humano_inicia' ou 'fim_jogo'."""
        if not self.fila_apuracao:
            return self._finalizar_rodada_e_avancar()

        acao, jogador, idx_linha = self.fila_apuracao.pop(0)

        if acao == "assentar":
            ganho, cor = jogador.assentar_uma_linha(idx_linha)
            nome_cor = NOMES_CORES[cor] if cor is not None else ""
            self.ultimo_log = (
                f"{jogador.nome} assentou {nome_cor} na linha {idx_linha + 1} da parede (+{ganho} pt{'s' if ganho != 1 else ''})."
            )
            return "continuar"

        if acao == "penalidade":
            perda = jogador.aplicar_penalidades_rodada()
            self.ultimo_log = f"{jogador.nome} descontou -{perda} pt{'s' if perda != 1 else ''} de penalidades."
            return "continuar"

        return self._finalizar_rodada_e_avancar()

    def _finalizar_rodada_e_avancar(self):
        """Verifica se alguém completou linha horizontal; caso contrário, inicia a próxima rodada."""
        if self.humano.tem_linha_horizontal_completa() or self.computador.tem_linha_horizontal_completa():
            self.jogo_encerrado = True
            bh = self.humano.calcular_bonus_finais()
            bpc = self.computador.calcular_bonus_finais()
            if self.humano.pontos > self.computador.pontos:
                vencedor = "Você venceu a partida!"
            elif self.computador.pontos > self.humano.pontos:
                vencedor = "O Computador venceu a partida!"
            else:
                vencedor = "Empate técnico!"
            self.ultimo_log = (
                f"FIM DE JOGO! {vencedor} "
                f"Placar final — Você: {self.humano.pontos} pts (bônus +{bh['bonus']}) | "
                f"Computador: {self.computador.pontos} pts (bônus +{bpc['bonus']})."
            )
            return "fim_jogo"

        self.rodada += 1
        quem_comeca = self.proximo_primeiro or self.humano
        self.proximo_primeiro = None
        self.sortear_para_expositores()

        if quem_comeca is self.computador:
            self.ultimo_log = f"Rodada {self.rodada} — Computador pegou o 1º e abre a rodada..."
            return "pc_inicia"

        self.ultimo_log = f"Rodada {self.rodada} — Você começa! Escolha um azulejo."
        return "humano_inicia"

    def _aplicar_jogada_disco(self, jogador, idx_disco, cor_alvo, idx_linha):
        """Executa a coleta em um disco (idx_linha == -1 envia direto para penalidades)."""
        pecas_disco = [int(c) for c in self.discos[idx_disco]]
        if not pecas_disco or cor_alvo not in pecas_disco:
            return False
        if idx_linha != -1 and not jogador.linha_aceita_cor(idx_linha, cor_alvo):
            return False

        selecionados = [c for c in pecas_disco if c == cor_alvo]
        excedentes_centro = [c for c in pecas_disco if c != cor_alvo]

        self.discos[idx_disco] = []
        self.centro.extend(excedentes_centro)
        if idx_linha == -1:
            jogador.penalidades.extend(selecionados)
        else:
            jogador.adicionar_pecas_na_linha(idx_linha, selecionados)
        return len(selecionados)

    def _aplicar_jogada_centro(self, jogador, cor_alvo, idx_linha):
        """Executa a coleta no centro (idx_linha == -1 envia direto para penalidades)."""
        pecas_centro = [int(c) for c in self.centro]
        if not pecas_centro or cor_alvo not in pecas_centro:
            return False
        if idx_linha != -1 and not jogador.linha_aceita_cor(idx_linha, cor_alvo):
            return False

        selecionados = [c for c in pecas_centro if c == cor_alvo]
        restantes_centro = [c for c in pecas_centro if c != cor_alvo]

        if self.ficha_primeiro_no_centro:
            self.ficha_primeiro_no_centro = False
            self.proximo_primeiro = jogador
            jogador.penalidades.append("primeiro")

        self.centro = restantes_centro
        if idx_linha == -1:
            jogador.penalidades.extend(selecionados)
        else:
            jogador.adicionar_pecas_na_linha(idx_linha, selecionados)
        return len(selecionados)

    def executar_jogada_humano(self, origem, idx_disco, cor_escolhida, idx_linha):
        """Executa a jogada do humano; retorna 'fim_rodada', True (vez do PC) ou False."""
        if self.jogo_encerrado:
            return False
        cor_alvo = int(cor_escolhida)
        if origem == "disco":
            qtd_humano = self._aplicar_jogada_disco(self.humano, idx_disco, cor_alvo, idx_linha)
            local_txt = f"do disco {idx_disco + 1}"
        else:
            qtd_humano = self._aplicar_jogada_centro(self.humano, cor_alvo, idx_linha)
            local_txt = "do centro da mesa"

        if not qtd_humano:
            return False

        if self.mesa_vazia():
            self.preparar_apuracao_rodada()
            return "fim_rodada"

        destino_txt = "penalidades" if idx_linha == -1 else f"linha {idx_linha + 1}"
        self.ultimo_log = (
            f"Você pegou {qtd_humano}x {NOMES_CORES[cor_alvo]} {local_txt} ({destino_txt}). "
            "Computador pensando..."
        )
        return True

    def executar_turno_computador(self):
        """Executa a jogada do computador; retorna 'fim_rodada' se esvaziou a mesa."""
        msg_pc = self.jogar_turno_computador()
        if self.mesa_vazia():
            self.preparar_apuracao_rodada()
            return "fim_rodada"
        self.ultimo_log = f"{msg_pc} Sua vez!"
        return "turno_humano"

    def jogar_turno_computador(self):
        """IA: escolhe entre os discos ativos e o centro da mesa e preenche a melhor linha."""
        fontes = [("disco", idx, pecas) for idx, pecas in enumerate(self.discos) if pecas]
        if self.centro:
            fontes.append(("centro", None, self.centro))

        if not fontes:
            return "Fim da coleta!"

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

        if origem == "disco":
            self._aplicar_jogada_disco(self.computador, idx_disco, cor_pc, -1)
        else:
            self._aplicar_jogada_centro(self.computador, cor_pc, -1)
        return f"Computador pegou {qtd_pc}x {NOMES_CORES[cor_pc]} e enviou para as penalidades."


