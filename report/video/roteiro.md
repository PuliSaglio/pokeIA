# Roteiro do vídeo

O vídeo tem duas partes:
- **Trabalho (0:00 – 8:35):** blocos 1 a 6. É só isso que conta para os 10 minutos da entrega.
- **Bônus (depois de 8:35, fora do trabalho, sem limite de tempo):** eu jogando contra o bot, por diversão. Não faz parte da apresentação; o professor pode parar no encerramento. Os capítulos do YouTube (no fim deste arquivo) marcam onde a parte principal termina.

As falas de cada bloco estão no [guia de falas](guia-de-falas.md), com os mesmos números de bloco. Este arquivo diz **o que aparece na tela**, **o que precisa estar gravado antes** e **os comandos**. Ritmo de referência: ~150 palavras por minuto.

## Linha do tempo

| # | Bloco | Início | Duração | Na tela |
|---|---|---|---|---|
| 1 | Contexto e ideia | 0:00 | 0:45 | Título → batalha qualquer rodando no navegador |
| 2 | Showdown e o nosso código | 0:45 | 1:00 | Showdown local no navegador → terminal → tabela do ambiente |
| 3 | Os três algoritmos | 1:45 | 1:05 | Slide com 3 colunas (tabela, rede de valor, rede de política) |
| 4a | Resultados: PPO | 2:50 | 1:40 | Fig. 03, vídeos Skarmory/Latios, Chimecho (falha), Fig. 07, Chimecho (corrigido), Fig. 08, Alakazam |
| 4b | Resultados: DQN | 4:30 | 0:50 | Fig. 09, curva R1, vídeo da derrota contra o Chimecho |
| 4c | Resultados: Q-Learning | 5:20 | 0:50 | Fig. 11 (checkpoints), Fig. 12 (comparação final), Fig. 13 + vídeo do Shedinja |
| 5 | Experimento estendido: 3v3 | 6:10 | 2:00 | Tabela de times, Fig. 3v3-01, vídeo do Sceptile, Fig. 3v3-12, vídeo do Flash Fire, Fig. 3v3-09 e 3v3-10 |
| 6 | Encerramento | 8:10 | 0:25 | Link do repositório e do relatório + aviso do bônus |
| — | **Fim do trabalho** | **8:35** | | |
| Bônus | Eu contra o bot (fora do trabalho) | 8:35 | livre | Partidas com time sorteado (1v1 e 3v3) → revanche melhor de 3 com time escolhido |

## O que gravar antes (checklist)

Já gravado, em `~/Videos/PokeIA-videos/`:

- [x] `fase1-baselines/swampert-vs-latios-heuristica.webm` (heurística presa no Earthquake)
- [x] `fase2-ppo-primeiro-agente/swampert-vs-skarmory-ppo-1.webm` (nunca usa Earthquake em Voador)
- [x] `fase2-ppo-primeiro-agente/swampert-vs-latios-ppo-1.webm` (evita Earthquake no Latios)
- [x] `fase2-ppo-primeiro-agente/swampert-vs-chimecho-ppo-falha-memoria.webm` (repete Earthquake)
- [x] `fase3-ppo-experimentos/swampert-vs-chimecho-ppo-imune-1.webm` (testa uma vez e troca)
- [x] `fase3-ppo-experimentos/swampert-vs-alakazam-ppo-supersticao.webm` (superstição)
- [x] `fase4-dqn/swampert-vs-chimecho-dqn-sem-sinal-derrota.webm` (decide certo e perde no azar)

Gravado em 14/12:

- [x] `fase5-shedinja-1v1/swampert-vs-shedinja-heuristica-presa-no-earthquake.webm` (bloco 4c: 57 turnos de Earthquake sem efeito)
- [x] `fase5-shedinja-1v1/swampert-vs-shedinja-ppo-vence-com-toxic.webm` (bloco 4c: Toxic e vitória em 2 turnos)
- [x] `fase6-3v3-demos/3v3-sceptile-abre-ppo-troca-para-charizard-1.webm` e `-2.webm` (bloco 5: troca no turno 1; o `-1` mostra a troca com mais clareza)
- [x] `fase6-3v3-demos/3v3-flash-fire-ppo-charizard-insiste-em-flamethrower.webm` (bloco 5: o Charizard entra naturalmente e usa Flamethrower no Ninetales turno após turno, **sem cena montada**)
- [x] `fase6-3v3-demos/3v3-flash-fire-heuristica-charizard-abre-com-earthquake.webm` (bloco 5: contraste, com `--meu-lider charizard`)
- [x] `fase6-3v3-demos/3v3-ninetales-abre-ppo-swampert-derruba-com-surf.webm` (tentativa sem `--meu-lider`; não usar)
- [x] `fase7-eu-contra-o-bot/` (bônus): 6 partidas de 1v1 e 4 de 3v3 com time sorteado, e a revanche melhor de 3
- [ ] Planos de abertura (bloco 1): uns 10 s de uma batalha qualquer rodando, por exemplo `scripts/demo.py assistir --politica ppo --run-dir results/runs/ppo-shaped-300k-immune-s1 --partidas 1`.

Comandos usados nas demos do bloco 5, caso precise regravar:
```bash
.venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-ppo-shaped-noid-300k-s2 --lider sceptile --partidas 2
.venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-ppo-shaped-id-300k-s1 --lider ninetales --partidas 2
.venv/bin/python scripts/demo_3v3.py assistir --politica heuristic --lider ninetales --meu-lider charizard --partidas 1
```
`--meu-lider charizard` faz o Charizard abrir. Ações e observação são indexadas pela espécie, então a ordem do time não muda a decisão do modelo.

## Figuras usadas (na ordem)

| Bloco | Figura | Arquivo |
|---|---|---|
| 2 | Tabela do ambiente 1v1 | Relatório, Tabela 1 (ou um slide com ações / observação / recompensa) |
| 4a | Voador × Levitate nos baselines | `report/figuras/03_imunes_earthquake.png` |
| 4a | As três hipóteses | `report/figuras/07_memoria_por_hipotese.png` |
| 4a | Superstição do H2 | `report/figuras/08_h2_supersticao_psiquico.png` |
| 4b | DQN × PPO e memória | `report/figuras/09_dqn_vs_ppo.png` |
| 4b | Curva enganosa do ε | `report/relatorio/figuras/R1_recompensa_1v1.png` |
| 4c | Checkpoints sem exploração | `report/figuras/11_checkpoints_3_algoritmos.png` |
| 4c | Comparação final | `report/figuras/12_comparacao_final.png` |
| 4c | Shedinja | `report/figuras/13_shedinja_toxic.png` |
| 5 | Vitória por oponente | `report/3v3/figuras/01_vitoria_por_oponente.png` |
| 5 | Checkpoints 3v3 | `report/3v3/figuras/02_checkpoints.png` |
| 5 | Empate que se cancela | `report/3v3/figuras/12_gap_ppo_vs_heuristica.png` |
| 5 | Ganho 1v1 × 3v3 | `report/3v3/figuras/09_comparacao_1v1.png` |
| 5 | Treino contra o heurístico | `report/3v3/figuras/10_treino_vs_heuristico.png` |

Dica: na edição, dê zoom na parte da figura de que você está falando. Uma figura inteira na tela por 15 s cansa.

## Bônus (fora do trabalho): jogar contra o bot

**Regras (diga em voz alta no vídeo):**
1. Eu não escolho o meu time: ele é **sorteado do mesmo pool** de 2.243 sets que o bot enfrentou no treino, todos no nível 100. Vale o primeiro sorteio.
2. O bot é o **melhor modelo de cada formato contra o oponente heurístico**, que é o adversário mais parecido com uma pessoa:
   - 1v1: PPO com sinal de imunidade, seed 1 (`ppo-shaped-300k-immune-s1`, 83,3% contra o heurístico);
   - 3v3: PPO treinado contra o heurístico, seed 2 (`3v3-ppo-shaped-noid-vsheur-300k-s2`, 86,1% contra o heurístico).
3. Mostro **todas as partidas que jogar**, sem cortar derrotas.
4. Uma vantagem minha, que vale dizer: eu vejo a espécie e conheço as habilidades. O bot do 1v1 vê só os tipos (a limitação que comento no bloco 4a).

**Passo a passo (1v1):**
```bash
# terminal 1: servidor
cd ~/orca/pokemon-showdown && node pokemon-showdown start --no-security 8000
# terminal 2: sortear o meu Pokémon (copiar a saída)
.venv/bin/python scripts/sortear_time.py
# terminal 3: o bot aguardando desafios
.venv/bin/python scripts/demo.py jogar --politica ppo --run-dir results/runs/ppo-shaped-300k-immune-s1 --partidas 3 --delay 1
```
No navegador (`http://localhost:8000`): escolher um nome → Teambuilder → novo time **[Gen 3] Custom Game** → *Import from text* → colar → desafiar **SwampertBot** no formato [Gen 3] Custom Game. Sortear um Pokémon novo a cada partida.

**Passo a passo (3v3):**
```bash
.venv/bin/python scripts/sortear_time.py --tamanho 3
.venv/bin/python scripts/demo_3v3.py jogar --politica ppo --run-dir results/runs/3v3-ppo-shaped-noid-vsheur-300k-s2 --partidas 2 --delay 1
```
O nome do bot muda a cada execução (`SwampertTeamXXXXXX`) e aparece no terminal. O time precisa ter **exatamente 3 Pokémon**.

**Revanche (melhor de 3, já gravada):** time escolhido por mim (Starmie, Arcanine com Flash Fire e Exeggutor), montado para explorar as fraquezas do time do bot e validado como legal na Gen 3. Não é o teste justo: diga isso no vídeo. Resultado: perdi a primeira (tentei prever uma troca), ganhei a segunda por pouco e amassei na terceira.

**Ordem sugerida do bônus:**
1. Regras do teste justo.
2. 1v1 com Pokémon sorteado, 3 partidas.
3. 3v3 com time sorteado.
4. Revanche melhor de 3, com time escolhido.

**Na edição:** como o bônus não tem limite de tempo, as partidas podem ficar em velocidade normal ou levemente aceleradas. Mantenha um placar no canto ("Eu 1 × 2 Bot") e deixe o terminal do bot visível, porque ele mostra a ação escolhida em cada turno. Na revanche, destaque o seu predict errado na primeira partida e, se aconteceu, o Charizard usando Flamethrower no seu Arcanine: é a falha do Flash Fire do relatório acontecendo ao vivo.

**Antes de gravar:**
- [ ] O servidor que está rodando agora é o da **porta 8001** (dos treinos). O `demo.py` (1v1) só conecta na **8000**, então suba a 8000 antes de gravar.
- [ ] Faça um teste de 1 partida de cada formato sem gravar, para conferir o import do time e o desafio.
- [ ] Aumente a fonte do terminal e feche as abas que não vão aparecer.

## Capítulos para a descrição do YouTube

O YouTube cria os capítulos a partir desta lista na descrição (o primeiro tem de ser 0:00). Ajuste os tempos depois da edição.

```
0:00 Contexto e ideia
0:45 Pokémon Showdown e o código
1:45 Q-Learning, DQN e PPO
2:50 Resultados: PPO
4:30 Resultados: DQN
5:20 Resultados: Q-Learning
6:10 Experimento estendido: 3v3
8:10 Encerramento (fim da apresentação)
8:35 Bônus: eu contra o bot
```

Sugestão de texto para a descrição:

```
Agentes de aprendizado por reforço (Q-Learning, DQN e PPO) aprendendo a jogar batalhas Pokémon da 3ª geração no Pokémon Showdown, sem receber as regras do jogo.

Código, dados e relatório: https://github.com/PuliSaglio/pokeIA

A apresentação do trabalho vai até 8:35. Depois disso é só um bônus, eu me divertindo jogando contra o bot.
```
