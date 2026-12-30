# 🎨 Azul — Versão Web em Python

Implementação web interativa do clássico jogo de tabuleiro **Azul**, desenvolvida inteiramente em Python com arquitetura **MVC** utilizando **Brython**, **Bulma CSS** e **Bottle**.

🔗 **Jogue agora no navegador:** [Acessar o Jogo Online](https://olivenbaum-dev.github.io/Modelagem_jogos_Azul/)  
📘 **Documentação Técnica (Sphinx):** [Acessar Documentação](https://olivenbaum-dev.github.io/Modelagem_jogos_Azul/docs/_build/html/)

---

## 🎯 Objetivo do Jogo

Você é um artesão decorando as paredes do Palácio Real de Évora. Ao longo de várias rodadas, colete azulejos coloridos dos expositores, organize-os nas suas linhas de modelo e assente-os na sua parede 5×5 para somar o maior número de pontos — evitando que peças sobrem e caiam no chão!

---

## 🕹️ Como Jogar (Passo a Passo)

Cada rodada é dividida em duas fases: **Oferta das Fábricas** e **Decoração da Parede**.

### 1. Fase de Oferta (Seu Turno)
Na sua vez, faça **dois cliques**:

1. **Escolha a cor e a origem:**
   * Clique em um azulejo de qualquer **disco expositor** ao redor da mesa para pegar **todos os azulejos daquela cor** presentes naquele disco. Os azulejos das outras cores que sobrarem vão automaticamente para o **centro da mesa**.
   * *Ou* clique em um azulejo no **centro da mesa** para pegar todos daquela cor ali acumulados. Se você for o primeiro jogador da rodada a coletar do centro, leva também o marcador **`1º`** (que garante a primeira jogada na próxima rodada, mas ocupa 1 espaço na sua linha de penalidades).
2. **Escolha onde colocar:**
   * Clique em uma das **5 linhas de modelo** (a escada à esquerda do seu tabuleiro) para armazenar os azulejos coletados.
   * **Regras de posicionamento:**
     * Cada linha só aceita **uma única cor** por vez.
     * Você **não** pode colocar azulejos de uma cor que já esteja assentada naquela mesma linha da sua parede 5×5.
     * Se pegar mais azulejos do que cabem na linha escolhida (ou se clicar diretamente na **linha do chão**), as peças excedentes caem nas penalidades.

> 💡 **Dica:** Assim que você concluir sua jogada, o **Computador** joga automaticamente após 2 segundos.

### 2. Fase de Decoração (Apuração Automática)
Quando todos os discos e o centro da mesa ficarem vazios, a rodada termina e o sistema faz a apuração passo a passo:

* Toda **linha de modelo completa** envia **1 azulejo** para o espaço correspondente na **parede 5×5**, e o restante volta para a caixa de descarte.
* **Pontuação por adjacência:**
  * Peça isolada vale **1 ponto**.
  * Peça conectada horizontalmente e/ou verticalmente soma **1 ponto para cada azulejo contínuo** na linha e na coluna (peças conectadas nos dois sentidos pontuam nos dois!).
* **Penalidades do Chão:** As peças e o marcador `1º` acumulados na base do tabuleiro subtraem pontos (`-1, -1, -2, -2, -2, -3, -3`), sem nunca deixar o placar abaixo de `0`.

---

## 🏆 Fim de Jogo e Bônus Finais

A partida termina ao final da rodada em que pelo menos um jogador completar **uma linha horizontal inteira (5 azulejos)** na sua parede. Antes de anunciar o vencedor no placar superior (**Azul Royal** para você, **Verde Bandeira** para o Computador), são somados os bônus oficiais:

| Conquista na Parede | Bônus |
| :--- | :---: |
| Cada **linha horizontal** completa (5 azulejos) | **+2 pts** |
| Cada **coluna vertical** completa (5 azulejos) | **+7 pts** |
| Todas as **5 peças de uma mesma cor** assentadas | **+10 pts** |

---

## 🧱 Arquitetura e Execução Local

O projeto segue o padrão **Model-View-Controller (MVC)** e padrões de projeto como **Facade** e **Composite**:

* `ctl.py` — Lógica de negócio, regras oficiais, IA do adversário e pontuação (`Facade`).
* `gui.py` — Renderização dinâmica do tabuleiro, placar e eventos DOM no navegador via **Brython**.
* `app.py` — Servidor HTTP local baseado em **Bottle**.
* `test_clt.py` — Suíte de testes unitários com `unittest`.
* `docs/` — Documentação técnica gerada com **Sphinx**.

### Rodando localmente com Python
```bash
pip install bottle
python app.py
