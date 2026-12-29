import unittest
from ctl import Facade, TabuleiroJogador


class TabuleiroJogadorTestCase(unittest.TestCase):
    def setUp(self):
        self.tab = TabuleiroJogador("Você")

    def test_coluna_da_cor_padrao_azul(self):
        # Linha 0: cores 0..4 caem nas colunas 0..4
        self.assertEqual([self.tab.coluna_da_cor(0, c) for c in range(5)], [0, 1, 2, 3, 4])
        # Linha 1: desloca 1 posição à direita (mod 5)
        self.assertEqual([self.tab.coluna_da_cor(1, c) for c in range(5)], [1, 2, 3, 4, 0])

    def test_linha_aceita_cor_regras(self):
        # Linha 2 (capacidade 3) vazia aceita cor 1
        self.assertTrue(self.tab.linha_aceita_cor(2, 1))
        self.tab.adicionar_pecas_na_linha(2, [1, 1])

        # Aceita a mesma cor enquanto houver vaga, mas recusa cor diferente
        self.assertTrue(self.tab.linha_aceita_cor(2, 1))
        self.assertFalse(self.tab.linha_aceita_cor(2, 3))

        # Ao completar capacidade 3, não aceita mais nenhuma peça
        self.tab.adicionar_pecas_na_linha(2, [1])
        self.assertFalse(self.tab.linha_aceita_cor(2, 1))

        # Se a cor já estiver assentada naquela linha da parede, a linha recusa
        col = self.tab.coluna_da_cor(0, 4)
        self.tab.parede[0][col] = True
        self.assertFalse(self.tab.linha_aceita_cor(0, 4))

    def test_adicionar_pecas_transbordo_vai_para_penalidades(self):
        # Linha 1 comporta 2 peças; adicionando 4 peças da cor 2, 2 vão para penalidades
        self.tab.adicionar_pecas_na_linha(1, [2, 2, 2, 2])
        self.assertEqual(self.tab.linhas_modelo[1], [2, 2])
        self.assertEqual(self.tab.penalidades, [2, 2])

    def test_assentar_uma_linha_e_pontuacao_adjacencia(self):
        # Linha incompleta não assenta e retorna (0, None)
        self.tab.adicionar_pecas_na_linha(2, [0, 0])
        self.assertEqual(self.tab.assentar_uma_linha(2), (0, None))

        # 1º azulejo isolado na linha 0 (cor 0 -> col 0): ganha 1 ponto
        self.tab.adicionar_pecas_na_linha(0, [0])
        ganho, cor = self.tab.assentar_uma_linha(0)
        self.assertEqual((ganho, cor), (1, 0))
        self.assertTrue(self.tab.parede[0][0])
        self.assertEqual(self.tab.pontos, 1)

        # Adjacência horizontal: linha 0, cor 1 -> col 1 (vizinho à esquerda em col 0): +2 pts
        self.tab.adicionar_pecas_na_linha(0, [1])
        ganho, _ = self.tab.assentar_uma_linha(0)
        self.assertEqual(ganho, 2)
        self.assertEqual(self.tab.pontos, 3)

        # Adjacência vertical: linha 1, cor 0 -> col 1 (vizinho acima em [0][1]): +2 pts e 1 peça no descarte
        self.tab.adicionar_pecas_na_linha(1, [0, 0])
        ganho, _ = self.tab.assentar_uma_linha(1)
        self.assertEqual(ganho, 2)
        self.assertEqual(self.tab.pontos, 5)
        self.assertEqual(self.tab.descarte, [0])

    def test_pontuar_azulejo_cruzamento_horizontal_e_vertical(self):
        # Prepara vizinhos em [2][1] (esquerda) e [1][2] (acima) para o alvo [2][2]
        self.tab.parede[2][1] = True
        self.tab.parede[1][2] = True
        self.tab.parede[2][2] = True
        # 2 na horizontal + 2 na vertical = 4 pontos
        self.assertEqual(self.tab._pontuar_azulejo(2, 2), 4)

    def test_aplicar_penalidades_rodada_e_piso_zero(self):
        self.tab.pontos = 3
        # 3 itens: -1, -1, -2 = -4 pontos (placar trava em 0; 'primeiro' não vai ao descarte)
        self.tab.penalidades = ["primeiro", 1, 4]
        perda = self.tab.aplicar_penalidades_rodada()
        self.assertEqual(perda, 4)
        self.assertEqual(self.tab.pontos, 0)
        self.assertEqual(self.tab.penalidades, [])
        self.assertEqual(self.tab.descarte, [1, 4])

    def test_encerramento_e_calculo_bonus_finais(self):
        self.assertFalse(self.tab.tem_linha_horizontal_completa())
        # Completa a linha 0 inteira
        self.tab.parede[0] = [True, True, True, True, True]
        self.assertTrue(self.tab.tem_linha_horizontal_completa())

        # Completa também a coluna 0 inteira e todos os 5 azulejos da cor 0 (diagonal)
        for r in range(5):
            self.tab.parede[r][0] = True
            self.tab.parede[r][self.tab.coluna_da_cor(r, 0)] = True

        self.tab.pontos = 10
        resumo = self.tab.calcular_bonus_finais()
        # 1 linha (+2) + 1 coluna (+7) + 1 cor completa (+10) = +19 pontos
        self.assertEqual(resumo, {"linhas": 1, "colunas": 1, "cores": 1, "bonus": 19})
        self.assertEqual(self.tab.pontos, 29)


class FacadeTestCase(unittest.TestCase):
    def setUp(self):
        # Cria uma instância padrão (4 jogadores = 9 expositores)
        self.facade = Facade(None, jogadores=4)

    def test_inicia_fabrica(self):
        fabrica = self.facade.inicia_fabrica()
        # 20 peças x 5 cores = 100 ladrilhos no total
        self.assertEqual(len(fabrica), 100)
        self.assertIn("1_4", fabrica)

    def test_inicia_expositores_4_jogadores(self):
        # Para 4 jogadores: EXPO[4] = 9 expositores x 4 ladrilhos = 36 peças
        self.assertEqual(len(self.facade.expositores), 36)
        # Sobra da fábrica: 100 - 36 = 64 peças
        self.assertEqual(len(self.facade.fabrica), 64)

    def test_inicia_expositores_2_jogadores(self):
        # Para 2 jogadores: EXPO[2] = 5 expositores x 4 ladrilhos = 20 peças
        facade_2p = Facade(None, jogadores=2)
        self.assertEqual(len(facade_2p.expositores), 20)
        # Sobra da fábrica: 100 - 20 = 80 peças
        self.assertEqual(len(facade_2p.fabrica), 80)
        # Verifica se o formato da string termina com posição_expositor (ex: #0_0)
        posicoes = [item[-4:] for item in facade_2p.expositores]
        self.assertIn("#0_0", posicoes)


class FluxoPartidaTestCase(unittest.TestCase):
    def setUp(self):
        self.jogo = Facade(None, jogadores=2)

    def test_sortear_para_expositores_preenche_5_discos(self):
        discos = self.jogo.sortear_para_expositores()
        self.assertEqual(len(discos), 5)
        for disco in discos:
            self.assertEqual(len(disco), 4)
        self.assertTrue(self.jogo.ficha_primeiro_no_centro)
        self.assertEqual(self.jogo.centro, [])

    def test_jogada_humano_no_disco_move_excedentes_para_centro(self):
        self.jogo.discos = [[2, 2, 0, 4], [1, 1, 1, 3], [], [], []]
        resultado = self.jogo.executar_jogada_humano("disco", 0, 2, 1)

        self.assertTrue(resultado)
        self.assertEqual(self.jogo.discos[0], [])
        self.assertEqual(self.jogo.centro, [0, 4])
        self.assertEqual(self.jogo.humano.linhas_modelo[1], [2, 2])
        self.assertFalse(self.jogo.mesa_vazia())

    def test_jogada_no_centro_entrega_ficha_primeiro_jogador(self):
        self.jogo.discos = [[1, 1, 1, 1], [], [], [], []]
        self.jogo.centro = [3, 3, 4]
        self.jogo.ficha_primeiro_no_centro = True

        resultado = self.jogo.executar_jogada_humano("centro", None, 3, 2)
        self.assertTrue(resultado)
        self.assertFalse(self.jogo.ficha_primeiro_no_centro)
        self.assertIs(self.jogo.proximo_primeiro, self.jogo.humano)
        self.assertIn("primeiro", self.jogo.humano.penalidades)
        self.assertEqual(self.jogo.centro, [4])
        self.assertEqual(self.jogo.humano.linhas_modelo[2], [3, 3])

    def test_jogada_direta_no_chao_envia_pecas_para_penalidades(self):
        self.jogo.discos = [[0, 0, 2, 3], [1, 1, 1, 1], [], [], []]
        resultado = self.jogo.executar_jogada_humano("disco", 0, 0, -1)
        self.assertTrue(resultado)
        self.assertEqual(self.jogo.humano.penalidades, [0, 0])

    def test_jogada_invalida_retorna_false(self):
        self.jogo.discos = [[1, 2, 3, 4], [], [], [], []]
        # Cor 0 não existe no disco 0
        self.assertFalse(self.jogo.executar_jogada_humano("disco", 0, 0, 0))

    def test_turno_computador_e_deteccao_fim_rodada(self):
        # Deixa apenas 1 peça no centro para que o computador esvazie a mesa
        self.jogo.discos = [[], [], [], [], []]
        self.jogo.centro = [2]
        status = self.jogo.executar_turno_computador()
        self.assertEqual(status, "fim_rodada")
        self.assertTrue(self.jogo.mesa_vazia())
        self.assertGreater(len(self.jogo.fila_apuracao), 0)

    def test_reembaralhamento_descartes_quando_fabrica_acaba(self):
        self.jogo.fabrica = []
        self.jogo.humano.descarte = [0, 1]
        self.jogo.computador.descarte = [2, 3]
        peca = self.jogo._puxar_peca_fabrica()
        self.assertIn(peca, [0, 1, 2, 3])
        self.assertEqual(self.jogo.humano.descarte, [])
        self.assertEqual(self.jogo.computador.descarte, [])
        self.assertEqual(len(self.jogo.fabrica), 3)

    def test_apuracao_passo_a_passo_e_avanco_de_rodada(self):
        self.jogo.discos = [[], [], [], [], []]
        self.jogo.centro = []
        self.jogo.humano.adicionar_pecas_na_linha(0, [3])
        self.jogo.humano.penalidades = ["primeiro"]
        self.jogo.proximo_primeiro = self.jogo.computador

        self.jogo.preparar_apuracao_rodada()
        self.assertEqual(self.jogo.executar_proximo_passo_apuracao(), "continuar")
        self.assertEqual(self.jogo.executar_proximo_passo_apuracao(), "continuar")

        # Último passo conclui a rodada 1, avança para rodada 2 e inicia pelo PC (que pegou o 1º)
        prox = self.jogo.executar_proximo_passo_apuracao()
        self.assertEqual(prox, "pc_inicia")
        self.assertEqual(self.jogo.rodada, 2)
        self.assertEqual(self.jogo.humano.pontos, 0)  # +1 da parede -1 da ficha 'primeiro' = 0

    def test_apuracao_encerra_jogo_com_linha_completa(self):
        self.jogo.discos = [[], [], [], [], []]
        self.jogo.centro = []
        # Deixa 4 peças na linha 0 da parede e prepara a 5ª na escada
        self.jogo.humano.parede[0] = [True, True, True, True, False]
        self.jogo.humano.adicionar_pecas_na_linha(0, [4])

        self.jogo.preparar_apuracao_rodada()
        self.assertEqual(self.jogo.executar_proximo_passo_apuracao(), "continuar")
        self.assertEqual(self.jogo.executar_proximo_passo_apuracao(), "fim_jogo")
        self.assertTrue(self.jogo.jogo_encerrado)
        self.assertIn("FIM DE JOGO!", self.jogo.ultimo_log)


if __name__ == "__main__":
    unittest.main()
