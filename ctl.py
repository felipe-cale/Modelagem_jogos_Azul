""" Request controller.

Classes neste módulo:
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
from random import shuffle

PECAS = 20
CORES = 5
EXPO = {2: 5, 3: 7, 4: 9}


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
        self.linhas_modelo = [[] for _ in range(5)]
        self.penalidades = []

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

    def executar_jogada_expositor(self, idx_disco, cor_escolhida, idx_linha):
        """Move TODAS as pecas da cor escolhida juntas para a linha e as demais cores para o centro."""
        pecas_disco = self.discos[idx_disco]
        if not pecas_disco:
            return False

        cor_alvo = int(cor_escolhida)
        pecas_normalizadas = [int(c) for c in pecas_disco]

        if cor_alvo not in pecas_normalizadas:
            return False

        # Impede misturar cores diferentes na mesma linha de modelo
        linha_atual = self.linhas_modelo[idx_linha]
        if linha_atual and linha_atual[0] != cor_alvo:
            return False

        # 1. TODAS as pecas da cor escolhida ficam juntas
        selecionados = [c for c in pecas_normalizadas if c == cor_alvo]
        # Apenas as OUTRAS cores vao para o centro da mesa
        excedentes_centro = [c for c in pecas_normalizadas if c != cor_alvo]

        # 2. Esvazia o disco e manda apenas as outras cores ao centro
        self.discos[idx_disco] = []
        self.centro.extend(excedentes_centro)

        # 3. Coloca o grupo todo na linha de modelo (se sobrar alguma da cor escolhida, cai nas penalidades)
        capacidade = idx_linha + 1
        espaco_livre = capacidade - len(self.linhas_modelo[idx_linha])

        entram_na_linha = selecionados[:espaco_livre]
        sobra_para_chao = selecionados[espaco_livre:]

        self.linhas_modelo[idx_linha].extend(entram_na_linha)
        self.penalidades.extend(sobra_para_chao)
        return True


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
