""" Web GUI controller.

Classes neste módulo:
    - :py:class:`AzulGUI` handle browser DOM functions.

.. codeauthor:: Carlo Oliveira <carlo@nce.ufrj.br>

Changelog
---------
.. versionadded::    26.11
   |br| Initial class implementation (04).
   |br| Working version with Bottle, Bulma & Brython (11).
   |br| Brython basics of game board (17).

|   **Open Source Notification:** This file is part of open source program **Azul**
|   **Copyright © 2026  Carlo Oliveira** <carlo@nce.ufrj.br>,
|   **SPDX-License-Identifier:** `GNU General Public License v3.0 or later <https://is.gd/3Udt>`_.
|   `Labase <https://labase.github.io/>`_ - `NCE <https://portal.nce.ufrj.br>`_ - `UFRJ <https://ufrj.br/>`_.
"""

import math
from ctl import Facade
from browser import document, html, timer  # type: ignore[PyUnresolvedReferences]


class TrilhoPontuacao:
    """Representa o trilho de pontuação 5x20 (numerado de 1 a 100) com casas coloridas por jogador."""
    def __init__(self, linhas=5, colunas=20, pontos_humano=0, pontos_pc=0):
        cor_humano = "#1f5c99"
        cor_pc = "#b83a2d"

        estilo_casa = (
            "width: 34px; "
            "height: 28px; "
            "border: 1px solid #8c6d3f; "
            "border-radius: 4px; "
            "background-color: #f5efe6; "
            "color: #5c492c; "
            "font-size: 0.75rem; "
            "font-weight: bold; "
            "margin: 2px;"
        )
        estilo_casa_destaque = (
            estilo_casa + "background-color: #dfc17d; border: 1.5px solid #6e542e;"
        )

        grade = []
        for linha in range(linhas):
            celulas = []
            for col in range(colunas):
                numero = linha * colunas + col + 1
                tem_humano = pontos_humano == numero
                tem_pc = pontos_pc == numero

                if tem_humano and tem_pc:
                    estilo_atual = (
                        estilo_casa
                        + f"background: linear-gradient(135deg, {cor_humano} 50%, {cor_pc} 50%); "
                        "border: 1.5px solid #2b2113; "
                        "color: #ffffff; "
                        "text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85);"
                    )
                    titulo = f"Empate: Você e Computador ({numero} pts)"
                elif tem_humano:
                    estilo_atual = (
                        estilo_casa
                        + f"background-color: {cor_humano}; "
                        "border: 1.5px solid #13385e; "
                        "color: #ffffff;"
                    )
                    titulo = f"Você: {pontos_humano} pts"
                elif tem_pc:
                    estilo_atual = (
                        estilo_casa
                        + f"background-color: {cor_pc}; "
                        "border: 1.5px solid #752219; "
                        "color: #ffffff;"
                    )
                    titulo = f"Computador: {pontos_pc} pts"
                else:
                    estilo_atual = estilo_casa_destaque if numero % 5 == 0 else estilo_casa
                    titulo = f"{numero} pts"

                celulas.append(
                    html.DIV(
                        str(numero),
                        id=f"ponto-{numero}",
                        title=titulo,
                        Class="is-flex is-justify-content-center is-align-items-center",
                        style=estilo_atual,
                    )
                )
            grade.append(html.DIV(celulas, Class="is-flex is-justify-content-center"))

        legenda = html.DIV(
            [
                html.SPAN(
                    [
                        html.SPAN(
                            style=(
                                f"display: inline-block; width: 11px; height: 11px; "
                                f"background-color: {cor_humano}; border-radius: 2px; "
                                "margin-right: 5px; vertical-align: middle;"
                            )
                        ),
                        f"Você: {pontos_humano} pts",
                    ],
                    style=f"color: {cor_humano}; font-weight: bold; font-size: 0.8rem; margin-right: 1.2rem;",
                ),
                html.SPAN(
                    [
                        html.SPAN(
                            style=(
                                f"display: inline-block; width: 11px; height: 11px; "
                                f"background-color: {cor_pc}; border-radius: 2px; "
                                "margin-right: 5px; vertical-align: middle;"
                            )
                        ),
                        f"Computador: {pontos_pc} pts",
                    ],
                    style=f"color: {cor_pc}; font-weight: bold; font-size: 0.8rem;",
                ),
            ],
            style="text-align: center; margin-top: 0.35rem;",
        )

        estilo_moldura = (
            "border-bottom: 2px solid #ccc; "
            "padding-bottom: 0.6rem; "
            "margin-bottom: 0.85rem;"
        )
        self.base = html.DIV(grade + [legenda], style=estilo_moldura)

    def monta(self):
        return self.base


class TrilhoPenalidades:
    """Representa a linha do chão (trilha de penalidades) de um jogador."""
    def __init__(self, penalidades=None, pecas_penalidade=None, ao_clicar_chao=None):
        if penalidades is None:
            penalidades = [-1, -1, -2, -2, -2, -3, -3]
        pecas_penalidade = pecas_penalidade or []
        cursor_chao = " cursor: pointer;" if ao_clicar_chao else ""

        estilo_etiqueta = (
            "font-size: 0.7rem; "
            "font-weight: bold; "
            "color: #7b7265; "
            "margin-bottom: 3px;"
        )
        estilo_slot = (
            "width: 32px; "
            "height: 32px; "
            "border: 1.5px dashed #d38377; "
            "border-radius: 4px; "
            "background-color: #f5efe6; "
            f"margin: 0 3px;{cursor_chao}"
        )

        colunas = []
        for idx, valor in enumerate(penalidades):
            etiqueta = html.DIV(str(valor), style=estilo_etiqueta)
            item = pecas_penalidade[idx] if idx < len(pecas_penalidade) else None

            if item == "primeiro":
                slot = html.DIV(
                    "1º",
                    Class="box p-0 m-0 is-flex is-justify-content-center is-align-items-center",
                    style=(
                        estilo_slot
                        + "background-color: #ffffff; border: 1.5px solid #5c492c; "
                        "font-weight: bold; font-size: 0.75rem; color: #5c492c;"
                    ),
                )
            else:
                classe_cor = f" cor-{item}" if item is not None else ""
                slot = html.DIV(
                    Class=f"box p-0 m-0{classe_cor}",
                    style=estilo_slot,
                )

            if ao_clicar_chao:
                slot.bind("click", lambda ev: ao_clicar_chao(-1))

            colunas.append(
                html.DIV(
                    [etiqueta, slot],
                    Class="is-flex is-flex-direction-column is-align-items-center",
                )
            )

        linha_slots = html.DIV(colunas, Class="is-flex is-justify-content-center")
        estilo_moldura = (
            "border-top: 1px solid #ccc; "
            "padding-top: 0.6rem; "
            "margin-top: 0.6rem;"
        )
        self.base = html.DIV(linha_slots, style=estilo_moldura)

    def monta(self):
        return self.base


class PorLadrilhos:
    def __init__(self, completo=False, linhas_modelo=None, parede=None, ao_clicar_linha=None, com_borda=True):
        self.linhas_modelo = linhas_modelo or [[] for _ in range(5)]
        self.parede = parede or [[False] * 5 for _ in range(5)]
        self.ao_clicar_linha = ao_clicar_linha
        ladrilhos = "column is-half is-flex is-flex-direction-column is-align-items-center px-2"
        ladrilhos_style = "border-right: 1px solid #ccc;" if com_borda else ""
        dentro = html.DIV(self.dentro(completo), Class="columns is-mobile m-0")
        self.base = html.DIV(dentro, Class=ladrilhos, style=ladrilhos_style)

    def dentro(self, completo=False):
        ass = "column is-flex is-flex-direction-column-reverse is-align-items-center p-0"

        def ladrilhos(classe_cor, idx_linha_real, assentado=False):
            estilo_slot = "width: 32px; height: 32px; border-radius: 4px;"
            if completo:
                if assentado:
                    estilo_slot += " opacity: 1; border: 1.5px solid #3d2e18; box-shadow: 0 1px 3px rgba(0,0,0,0.35);"
                else:
                    estilo_slot += " opacity: 0.25;"
            elif self.ao_clicar_linha:
                estilo_slot += " cursor: pointer;"

            ld = html.DIV(Class=f"box p-0 m-1 {classe_cor}", style=estilo_slot)
            if not completo and self.ao_clicar_linha:
                ld.bind("click", lambda ev, linha=idx_linha_real: self.ao_clicar_linha(linha))
            return html.DIV(ld, Class="is-flex mb-1")

        def col(idx_col, siz=5):
            qtd = 5 if completo else (5 - siz + 1)
            elementos = []
            for idx_linha in range(qtd):
                linha_real = 4 - idx_linha
                if completo:
                    cor_idx = (idx_col + idx_linha + 1) % 5
                    classe_cor = f"cor-{cor_idx}"
                    assentado = bool(self.parede[linha_real][idx_col])
                else:
                    pecas_na_linha = self.linhas_modelo[linha_real]
                    pos_na_linha = 4 - idx_col
                    if 0 <= pos_na_linha < len(pecas_na_linha):
                        classe_cor = f"cor-{pecas_na_linha[pos_na_linha]}"
                    else:
                        classe_cor = "has-background-white"
                    assentado = False
                elementos.append(ladrilhos(classe_cor, linha_real, assentado=assentado))
            return html.DIV(elementos, Class=ass)

        return [col(idx_col, siz) for idx_col, siz in enumerate(range(5, 0, -1))]

    def monta(self):
        return self.base


class TabuleiroIndividual:
    """Agrupa escada de modelo, parede e penalidades de um jogador específico."""
    def __init__(self, jogador, interativo=False, ao_clicar_linha=None):
        titulo_cor = "#5c492c" if interativo else "#6b6359"
        cabecalho = html.DIV(
            f"Tabuleiro: {jogador.nome}",
            style=(
                f"font-weight: bold; color: {titulo_cor}; text-align: center; "
                "margin-bottom: 0.5rem; font-size: 0.95rem;"
            ),
        )
        escada = PorLadrilhos(
            linhas_modelo=jogador.linhas_modelo,
            ao_clicar_linha=ao_clicar_linha if interativo else None,
            com_borda=True,
        ).monta()
        parede = PorLadrilhos(completo=True, parede=jogador.parede, com_borda=False).monta()
        grade_dupla = html.DIV([escada, parede], Class="columns is-mobile m-0")
        penalidades = TrilhoPenalidades(
            pecas_penalidade=jogador.penalidades,
            ao_clicar_chao=ao_clicar_linha if interativo else None,
        ).monta()

        estilo_card = (
            "background-color: rgba(245, 239, 230, 0.45); "
            "border: 1.5px solid #bfa582; "
            "border-radius: 8px; "
            "padding: 0.75rem; "
            "margin: 0 0.5rem;"
        )
        self.base = html.DIV(
            [cabecalho, grade_dupla, penalidades],
            Class="column",
            style=estilo_card,
        )

    def monta(self):
        return self.base


class CentroMesa:
    """Representa a área circular central onde ficam os ladrilhos descartados."""
    def __init__(self, tamanho=165):
        estilo_centro = (
            "position: absolute; "
            "left: 50%; "
            "top: 50%; "
            "transform: translate(-50%, -50%); "
            f"width: {tamanho}px; "
            f"height: {tamanho}px; "
            "border-radius: 50%; "
            "border: 2px dashed #8c6d3f; "
            "background-color: #f5efe6; "
            "display: flex; "
            "flex-wrap: wrap; "
            "justify-content: center; "
            "align-items: center; "
            "padding: 10px;"
        )
        self.base = html.DIV(id="centro-mesa", style=estilo_centro)

    def monta(self):
        return self.base


class Expositor:
    """Organiza os discos expositores em círculo ao redor do centro de mesa."""
    def __init__(
        self,
        qtd_discos=5,
        pecas_discos=None,
        pecas_centro=None,
        ficha_primeiro=True,
        selecao=None,
        ao_clicar_peca=None,
    ):
        self.ao_clicar_peca = ao_clicar_peca
        self.selecao = selecao
        estilo_coluna = "is-flex is-flex-direction-column is-align-items-center is-justify-content-center mb-4"

        tamanho_arena = 390
        raio = 152
        estilo_arena = f"position: relative; width: {tamanho_arena}px; height: {tamanho_arena}px;"

        centro = CentroMesa().monta()
        if ficha_primeiro:
            centro <= html.DIV(
                "1º",
                Class="box p-0 m-1 is-flex is-justify-content-center is-align-items-center",
                style=(
                    "width: 24px; height: 24px; border-radius: 50%; "
                    "background-color: #ffffff; border: 1.5px solid #5c492c; "
                    "font-size: 0.65rem; font-weight: bold; color: #5c492c;"
                ),
            )

        for cor in (pecas_centro or []):
            selecionado = self.selecao == ("centro", None, cor)
            borda_sel = "outline: 3px solid #222; transform: scale(1.15); " if selecionado else ""
            peca_centro = html.DIV(
                Class=f"box p-0 m-1 cor-{cor}",
                style=f"width: 24px; height: 24px; border-radius: 3px; cursor: pointer; {borda_sel}",
            )
            if self.ao_clicar_peca:
                peca_centro.bind("click", lambda ev, c=cor: self.ao_clicar_peca("centro", None, c))
            centro <= peca_centro

        elementos = [centro] + self.dentro(qtd_discos, tamanho_arena, raio, pecas_discos)
        arena_circular = html.DIV(elementos, style=estilo_arena)
        self.base = html.DIV(arena_circular, Class=estilo_coluna)

    def dentro(self, qtd_discos, tamanho_arena, raio, pecas_discos=None):
        centro = tamanho_arena / 2

        def ladrilho(idx_disco, cor=None):
            classe_cor = f"cor-{cor}" if cor is not None else "has-background-white"
            selecionado = self.selecao == ("disco", idx_disco, cor) and cor is not None
            borda_sel = "outline: 3px solid #222; transform: scale(1.1); " if selecionado else ""
            estilo = f"width: 34px; height: 34px; border-radius: 4px; cursor: pointer; {borda_sel}" if cor is not None else ""

            peca_div = html.DIV(Class=f"box p-0 m-1 {classe_cor}", style=estilo)
            if cor is not None and self.ao_clicar_peca:
                peca_div.bind("click", lambda ev, d=idx_disco, c=cor: self.ao_clicar_peca("disco", d, c))
            return peca_div

        def disco(idx_disco, x, y, cores_disco):
            if not cores_disco:
                conteudo = []
            else:
                linha_1 = html.DIV([ladrilho(idx_disco, cores_disco[0]), ladrilho(idx_disco, cores_disco[1])], Class="is-flex")
                linha_2 = html.DIV([ladrilho(idx_disco, cores_disco[2]), ladrilho(idx_disco, cores_disco[3])], Class="is-flex")
                conteudo = [linha_1, linha_2]

            estilo_disco = (
                "position: absolute; "
                f"left: {x:.1f}px; top: {y:.1f}px; "
                "transform: translate(-50%, -50%); "
                "width: 112px; height: 112px; "
                "border-radius: 50%; border: 2px solid #8c6d3f; "
                "background-color: #c29b61; padding: 12px;"
            )
            return html.DIV(
                conteudo,
                Class="is-flex is-flex-direction-column is-align-items-center is-justify-content-center",
                style=estilo_disco,
            )

        discos = []
        for i in range(qtd_discos):
            angulo = (2 * math.pi * i / qtd_discos) - (math.pi / 2)
            x = centro + raio * math.cos(angulo)
            y = centro + raio * math.sin(angulo)
            cores_disco = pecas_discos[i] if pecas_discos is not None else [None, None, None, None]
            discos.append(disco(i, x, y, cores_disco))

        return discos

    def monta(self):
        return self.base


class AzulGUI:
    document = document
    html = html

    def monta(self, completo=True, jogadores=2):
        self.jogadores = jogadores
        self.facade = Facade(self, jogadores=jogadores)
        self.facade.sortear_para_expositores()
        self.selecao = None
        self.aguardando_pc = False
        self.atualizar_tela()

    def selecionar_peca_expositor(self, origem, idx_disco, cor):
        """1º clique: marca a origem ('disco' ou 'centro'), o índice e a cor escolhida."""
        if self.aguardando_pc or self.facade.jogo_encerrado:
            return
        self.selecao = (origem, idx_disco, cor)
        self.atualizar_tela()

    def escolher_linha_modelo(self, idx_linha):
        """2º clique: aplica a jogada (idx_linha 0..4 para escada ou -1 para o chão)."""
        if self.aguardando_pc or self.facade.jogo_encerrado or self.selecao is None:
            return
        origem, idx_disco, cor = self.selecao
        resultado = self.facade.executar_jogada_humano(origem, idx_disco, cor, idx_linha)
        if resultado == "fim_rodada":
            self.selecao = None
            self.aguardando_pc = True
            self.atualizar_tela()
            timer.set_timeout(self.avancar_apuracao_rodada, 3000)
        elif resultado:
            self.selecao = None
            self.aguardando_pc = True
            self.atualizar_tela()
            timer.set_timeout(self.finalizar_turno_computador, 2000)

    def finalizar_turno_computador(self):
        """Executado automaticamente após 2000 ms (2 segundos)."""
        status = self.facade.executar_turno_computador()
        if status == "fim_rodada":
            self.atualizar_tela()
            timer.set_timeout(self.avancar_apuracao_rodada, 3000)
        else:
            self.aguardando_pc = False
            self.atualizar_tela()

    def avancar_apuracao_rodada(self):
        """Assenta 1 azulejo por vez na parede com delay de 3000 ms (3 segundos)."""
        status = self.facade.executar_proximo_passo_apuracao()
        if status == "continuar":
            self.atualizar_tela()
            timer.set_timeout(self.avancar_apuracao_rodada, 3000)
        elif status == "pc_inicia":
            self.aguardando_pc = True
            self.atualizar_tela()
            timer.set_timeout(self.finalizar_turno_computador, 2000)
        else:
            self.aguardando_pc = False
            self.atualizar_tela()

    def atualizar_tela(self):
        tabuleiro = self.document.body
        tabuleiro.clear()

        trilho = TrilhoPontuacao(
            pontos_humano=self.facade.humano.pontos,
            pontos_pc=self.facade.computador.pontos,
        ).monta()

        conteudo_status = [html.SPAN(self.facade.ultimo_log)]
        if self.facade.jogo_encerrado:
            btn_novo = html.BUTTON(
                "Nova Partida",
                Class="button is-small is-warning ml-3",
                style="font-weight: bold;",
            )
            btn_novo.bind("click", lambda ev: self.monta(jogadores=self.jogadores))
            conteudo_status.append(btn_novo)

        barra_status = html.DIV(
            conteudo_status,
            Class="is-flex is-justify-content-center is-align-items-center",
            style=(
                "background-color: #f5efe6; border: 1px solid #8c6d3f; "
                "border-radius: 6px; padding: 0.5rem 1rem; margin-bottom: 1rem; "
                "text-align: center; font-weight: bold; color: #5c492c; font-size: 0.9rem;"
            ),
        )
        expositores = Expositor(
            qtd_discos=len(self.facade.discos),
            pecas_discos=self.facade.discos,
            pecas_centro=self.facade.centro,
            ficha_primeiro=self.facade.ficha_primeiro_no_centro,
            selecao=self.selecao,
            ao_clicar_peca=self.selecionar_peca_expositor,
        ).monta()

        tab_humano = TabuleiroIndividual(
            self.facade.humano,
            interativo=not self.aguardando_pc and not self.facade.jogo_encerrado,
            ao_clicar_linha=self.escolher_linha_modelo,
        ).monta()
        tab_computador = TabuleiroIndividual(
            self.facade.computador,
            interativo=False,
        ).monta()

        area_jogadores = html.DIV([tab_humano, tab_computador], Class="columns is-mobile")
        area_jogo = html.DIV(
            [trilho, barra_status, expositores, area_jogadores],
            Class="container",
            style="max-width: 1100px;",
        )
        tabuleiro <= area_jogo


def azul(br):
    br().monta()


if __name__ == "__main__":
    azul(AzulGUI)

