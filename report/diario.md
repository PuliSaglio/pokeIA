# Diário do projeto: agente de RL para PvP Pokémon (Gen 3)

Registro, em ordem, de cada descoberta que vale contar na apresentação, positiva ou não. Cada entrada diz **o que vimos**, **como chegamos lá** e **por que importa**, com uma figura ou tabela como prova. Os números vêm de scripts versionados neste repositório. O comando que reproduz cada um está no fim da entrada.

Entrega e apresentação: **16/12/2026**.

---

## Marco 1: a Gen 3 roda no Showdown via Python (09/12)

**O que vimos.** Rodamos 20 partidas de *[Gen 3] Random Battle* entre dois jogadores aleatórios. O servidor Showdown estava na nossa máquina e o controle era feito pela `poke-env`. Todas as partidas terminaram sem erro, e a biblioteca identificou a geração 3.

**Por que importa.** Era o maior risco técnico do plano. Se a Gen 3 não funcionasse, teríamos que trocar de geração (o plano B). Com ela funcionando, não precisamos implementar as regras de batalha: o Showdown já reproduz as mecânicas da geração do FireRed (fórmula de dano, tabela de tipos, habilidades, itens).

| Item | Valor |
|---|---|
| Formato | `gen3randombattle` |
| Partidas | 20 de 20 concluídas |
| Geração detectada | 3 |
| Exemplo de time | Kecleon, Seviper, Omastar, Spinda, Hariyama, Deoxys-Attack |

Reproduzir: `python scripts/validate_gen3.py gen3randombattle 20`

---

## Marco 2: o 1v1 precisou ser balanceado (09/12)

**Como chegamos lá.** O plano era que o agente usasse um Pokémon fixo e o oponente recebesse um set sorteado entre os sets aleatórios que o Showdown gera. O formato *[Gen 3] Custom Game* aceita qualquer time sem validação. No primeiro teste, o agente usou Metagross no nível 100.

**Descoberta 1: o "maior dano" perdeu todas por causa da Explosion.** O baseline que sempre escolhe o golpe de maior poder perdeu 30 de 30 partidas. O Metagross tinha Explosion, o golpe de maior poder (250), e Explosion derruba o próprio usuário. Assim, no 1v1, esse baseline sempre se derrotava no primeiro turno. Trocamos Explosion por Agility e ele passou a vencer 30 de 30.

**Descoberta 2: o problema era o nível.** Ganhar 30 de 30 também é ruim, pela razão oposta. O gerador de sets aleatórios do Showdown ajusta o nível de cada espécie, entre 70 e 90, para equilibrar o Random Battle. Contra um Metagross no nível 100, qualquer política vence, e o RL não teria espaço para mostrar ganho.

| Teste | Vitórias do agente |
|---|---|
| Metagross nv. 100 com Explosion, política "maior dano" | 0 / 30 |
| Metagross nv. 100 sem Explosion, política "maior dano" | 30 / 30 |

**Decisão.** Todos os Pokémon passaram ao nível 100: o agente e os 2243 sets do pool, que cobrem 226 espécies. O agente passou a usar um Swampert com Earthquake, Surf, Ice Beam e Toxic e Leftovers. É um Pokémon conhecido do FireRed e do Ruby/Sapphire, tem cobertura de tipos e um golpe de status, e assim há escolhas reais a aprender. Golpes que derrubam o próprio usuário ficaram de fora.

Reproduzir: `python scripts/validate_1v1.py`; para o pool, veja a geração de `data/opponent_pool_gen3.json`.

---

## Marco 3: baselines e o espaço que o RL tem para melhorar (09/12)

**Como chegamos lá.** Colocamos as três políticas sem aprendizado, aleatória, "maior dano" e heurística de tipos, umas contra as outras. Foram 9 pares, com 2 rodadas de 200 partidas por par.

![Heatmap das taxas de vitória dos baselines](figuras/01_baselines_heatmap.png)

**O que vimos.**
- A heurística vence de 82% a 90% das partidas, e esse é o teto a perseguir.
- O "maior dano" fica entre 62% e 69% e **não é melhor que jogar ao acaso** (58% a 71%). Um baseline "ganancioso" perder para o aleatório é contraintuitivo, e o Marco 4 explica por quê.
- Entre as duas rodadas, o mesmo par variou até 9 pontos percentuais (por exemplo, de 66% para 57%). Isso mostra que 200 partidas são poucas, então a avaliação final dos agentes precisa de mais partidas e de várias seeds.

**Meta do RL:** superar com folga o "maior dano" (cerca de 65%) e chegar perto da heurística (cerca de 85%), aprendendo isso **sem** receber a tabela de tipos como regra.

Reproduzir: `python scripts/balance_check.py` (os dados ficam em `results/baselines_1v1.csv`).

---

## Marco 4: o Swampert sofre contra Grama, e mais ainda contra quem voa (09/12)

**Hipótese.** O Swampert tem dificuldade contra o tipo Grama (é Água/Terra, e Grama causa 4× de dano nele).

**Como chegamos lá.** Registramos 1500 partidas por política, cada uma com a espécie e os tipos do oponente, o resultado e o número de turnos. Depois calculamos a taxa de vitória por tipo.

![Vitória por tipo do oponente](figuras/02_vitoria_por_tipo.png)

**O que vimos.**
- **A hipótese do tipo Grama se confirma para a política "maior dano":** ela vence só 32% contra Grama. A heurística vence 77%, porque usa Ice Beam.
- **Mas os piores casos são Voador (8%) e Dragão (11%), e não Grama.** O motivo é que a política "maior dano" quase sempre escolhe **Earthquake**, que tem poder 100 contra 95 do Surf e do Ice Beam. Earthquake **não acerta Pokémon do tipo Voador nem quem tem a habilidade Levitate**. Os Dragões da Gen 3 que mais aparecem (Latios, Latias, Flygon) têm Levitate ou são voadores (Altaria, Salamence, Dragonite). O Swampert passa a batalha inteira usando um golpe que não causa dano.

![Imunes a Earthquake](figuras/03_imunes_earthquake.png)

| Contra oponente que… | Heurística | "Maior dano" |
|---|---|---|
| pode levar Earthquake | 90% | 83% |
| é Voador (imune **pelo tipo**) | 90% | **8%** |
| tem Levitate (imune **pela habilidade**) | **40%** | **16%** |

As espécies mais difíceis no geral (com pelo menos 8 partidas) foram Chimecho, Latios e Shedinja (0% de vitória), Lunatone (7%), Latias (8%) e Lugia (20%). Quase todas têm Levitate ou são voadoras. O Shedinja é um caso à parte: sua habilidade Wonder Guard bloqueia qualquer golpe que não seja super efetivo, e nenhum golpe de ataque do Swampert é super efetivo contra ele.

> **Correção:** a primeira versão desta figura juntava Voador e Levitate num grupo só ("imunes: heurística com 79%"). A média escondia que a heurística só resolve o caso Voador. A falha apareceu nos vídeos da Pausa 1 (veja o Marco 4b). Uma segunda correção: as formas do Unown (`unownj`, `unownm`, …) não estavam na lista de espécies com Levitate. Elas foram incluídas, e os números do grupo mudaram de 44% e 15% para 40% e 16%.

**Por que importa para o RL.** Esse é o tipo de padrão que esperamos que o agente aprenda sozinho, observando que "contra este oponente, Earthquake não tira HP". Depois do treino, vamos medir de novo as duas barras de imunes. No grupo Levitate, **a própria heurística falha (40%)**, e isso dá ao RL a chance de superar um baseline escrito à mão.

**Ressalva.** A lista de Pokémon com Levitate foi escrita à mão a partir das espécies da Gen 3. Na figura por tipo, oponentes com dois tipos entram nas duas barras. O grupo Levitate tem poucas partidas (81 e 96), então a margem de erro ali é de cerca de ±10 pontos.

Reproduzir: `python scripts/collect_matchups.py heuristic 1500 results/raw/matchups_heuristic.csv` (e o mesmo com `maxbp`); depois, `python scripts/make_figs_semana1.py`.

---

## Marco 4b: a heurística também cai no Levitate, e o vídeo mostrou isso (09/12)

**Como chegamos lá.** Gravamos o Swampert contra o Latios com as duas políticas, esperando que a heurística trocasse para Ice Beam. **Ela continuou usando só Earthquake.**

Vídeos: `~/Videos/PokeIA-videos/fase1-baselines/swampert-vs-latios-maior-dano.webm` e `~/Videos/PokeIA-videos/fase1-baselines/swampert-vs-latios-heuristica.webm`.

**Por quê.** A heurística da `poke-env` (`SimpleHeuristicsPlayer`) dá a cada golpe uma nota:

> nota = poder base × STAB (1,5 se o golpe é do tipo do usuário) × (ataque do usuário ÷ defesa do oponente) × precisão × **multiplicador de tipo**

O multiplicador vem de `Pokemon.damage_multiplier`, que consulta **apenas a tabela de tipos**. Habilidades como Levitate e Wonder Guard não entram na conta. Para ela, o Latios (Dragão/Psíquico) leva dano neutro de Earthquake. As notas de cada golpe contra o Latios ficam assim:

| Golpe | Poder | STAB | Razão de stats estimada | Tipo | Nota | Dano real |
|---|---|---|---|---|---|---|
| **Earthquake** | 100 | 1,5 | 1,19 (Atk 110 / Def 90) | 1× | **≈178** | **0** (Levitate) |
| Ice Beam | 95 | 1 | 0,70 (SpA 85 / SpD 130) | 2× | ≈132 | super efetivo |
| Surf | 95 | 1,5 | 0,70 | 0,5× | ≈50 | pouco efetivo |

Mesmo sem o Levitate, a escolha é discutível: o Latios tem defesa especial alta, então a conta prefere o Earthquake físico ao Ice Beam super efetivo. Com o Levitate, a escolha vira um erro certo, repetido em todos os turnos.

**Nos dados:** a heurística vence 90% contra Voador, porque a imunidade vem do tipo e ela enxerga, mas só 40% contra quem tem Levitate. Contra Latios e Latias juntos, ela venceu 1 de 13 partidas.

**Por que o vídeo da heurística demorou mais?** Provavelmente por acaso, e não por causa da política. Nos dois vídeos, o Swampert só usa Earthquake e não causa dano, então a duração depende de quanto tempo o Latios leva para derrubá-lo. O oponente escolhe golpes ao acaso. Se o set sorteado tem Recover ou Calm Mind e ele os usa, a batalha se estende, e o Leftovers do Swampert também a prolonga. Nos dados, as partidas contra Levitate duram em média de 9 a 10 turnos com as duas políticas.

**Por que importa.** É o melhor gancho da apresentação. Uma regra escrita à mão erra quando o mundo tem uma exceção que a regra não modela. Um agente de RL não recebe a tabela de tipos como regra; ele aprende pela recompensa, ao ver que o HP do oponente não cai. Por isso pode aprender a exceção. A meta concreta é passar de 40% contra Levitate.

Reproduzir: a nota está em `SimpleHeuristicsPlayer.choose_singles_move` (`poke_env/player/baselines.py`), e o multiplicador em `Pokemon.damage_multiplier` (`poke_env/battle/pokemon.py`).

---

## ⏸ Pausa para gravar 1: batalhas no navegador

Já dá para assistir e jogar batalhas pelo navegador. A cena sugerida para o vídeo é **o Swampert "maior dano" usando Earthquake num Latios**, para mostrar visualmente o Marco 4.

1. Com o servidor rodando (`cd ~/orca/pokemon-showdown && node pokemon-showdown start --no-security 8000`), abra `http://localhost:8000` e escolha um nome qualquer.
2. **Para assistir:** rode `python scripts/demo.py assistir --politica maxbp --oponente latios --partidas 3`. Você tem 15 segundos para deixar o navegador pronto; depois o link de cada batalha aparece no terminal. Se o link não abrir a batalha direto, digite `/join battle-gen3customgame-NNNN` no chat.
3. Para comparar, rode `--politica heuristic`. ⚠ Contra o Latios ela **também** usa Earthquake (veja o Marco 4b). Para mostrar a heurística acertando, use um Voador, como `--oponente skarmory` ou `--oponente aerodactyl`; para mostrar o Levitate enganando as duas políticas, use `--oponente latios`.
4. **Para jogar contra o bot:** rode `python scripts/demo.py jogar --politica heuristic`. No navegador, monte um time de 1 Pokémon no formato *[Gen 3] Custom Game* e desafie `SwampertBot`.

`--delay` controla quantos segundos o bot espera antes de cada jogada (o padrão é 2,5).

---

## Marco 5: o ambiente de RL roda a cerca de 100 batalhas por segundo (09/12)

**Como chegamos lá.** Um worker Codex implementou o ambiente Gymnasium (`env/`), o Q-Learning tabular (`agents/q_learning.py`) e o `train.py` para os três algoritmos, seguindo esta especificação:

| Peça | Definição |
|---|---|
| Ações | 4, uma por golpe do Swampert, em ordem fixa (Earthquake, Surf, Ice Beam, Toxic), com máscara para golpes indisponíveis |
| Observação | 52 números: tipos do oponente, HP, status e boosts dos dois lados, PP dos golpes, turno e uma **memória do dano que cada golpe causou nesta batalha** (−1 se o golpe ainda não foi usado) |
| Recompensa `sparse` | +1 na vitória, −1 na derrota |
| Recompensa `shaped` | a anterior + 0,5 × (HP que o oponente perdeu − HP que o agente perdeu) a cada turno |
| Estado do Q-Learning | tipos do oponente × faixa de HP de cada lado × "Earthquake já falhou?" |

A memória por golpe foi pensada para a história do Marco 4. A ideia é que o agente veja "usei Earthquake e o HP do oponente não caiu" e troque de golpe.

**Velocidade.** Com um jogador aleatório, o ambiente roda cerca de 550 turnos e 110 batalhas por segundo. No treino do PPO, fica em cerca de 370 turnos e 95 batalhas por segundo. As batalhas 1v1 são curtas, com 3 a 4 turnos em média. Na prática, um treino de 1 milhão de passos leva cerca de 45 minutos, então dá para rodar várias seeds até 16/12.

Testes: `pytest tests/` (7 testes, incluindo o `check_env` do Stable-Baselines3 e a memória por golpe), com 7 aprovados.

---

## Marco 6: o primeiro agente (PPO) aprendeu tipos, mas não aprendeu a usar a memória (09/12)

**Como chegamos lá.** Treinamos o MaskablePPO com recompensa `shaped` e seed 42 por 50 mil passos, o que dá cerca de 13 mil batalhas contra o oponente aleatório. O treino levou 2min17s.

![Curva de treino do PPO](figuras/05_ppo_curva_treino.png)

**O que vimos na curva.** A taxa de vitória sobe de cerca de 77% para 86–90%, chegando perto da heurística. A curva oscila bastante: há uma única seed e o oponente é sorteado a cada batalha. Mais seeds vão dizer se a subida é consistente.

**Depois, uma sonda.** Rodamos o modelo treinado por 4000 batalhas e registramos qual golpe ele escolhe em cada grupo de oponente.

![PPO vs baselines por grupo](figuras/04_ppo_vs_baselines_imunes.png)

| Grupo de oponente | Maior dano | Heurística | **PPO** | O PPO usa Earthquake em… |
|---|---|---|---|---|
| Pode levar Earthquake | 83% | 91% | **90%** | 69% dos turnos |
| Voador | 8% | 90% | **90%** | **0%** dos turnos |
| Levitate | 16% | 40% | **63%** | 47% dos turnos |

**O lado positivo.** O agente **nunca** usa Earthquake contra Voador, e ninguém lhe deu a tabela de tipos. Ele aprendeu sozinho, pela recompensa, que "esses tipos não sofrem dano de Earthquake". Contra Levitate, ele **vence a heurística escrita à mão: 63% contra 40%**. Como a observação não traz a habilidade do oponente, ele aprendeu isso por correlação de tipos. Dragão/Psíquico, por exemplo, só aparece em Latios e Latias, e os dois têm Levitate.

**O lado negativo, que também é interessante.** **O agente ignora a própria memória.** Quando a memória mostra "Earthquake causou 0 de dano", ele usa Earthquake de novo em **95% dos casos**. O pior exemplo é o Chimecho: Psíquico puro, o mesmo tipo de Alakazam e Espeon, que levam Earthquake normalmente. Contra ele, o agente usou Earthquake 102 vezes e as 102 falharam. Como os tipos não denunciam o Levitate, só a memória salvaria, e ele não aprendeu a consultá-la.

**Hipóteses do porquê:**
1. **Exemplos raros.** Oponentes com Levitate e sem um tipo que os denuncie (Chimecho, Unown, Weezing) são cerca de 3% das batalhas.
2. **Sinal com ruído.** A memória mede a variação de HP entre turnos. Em 753 turnos contra oponentes *normais*, ela também marcou 0, porque o oponente se curou (Leftovers, Recover), usou Protect ou Substitute ou o golpe errou. Nesses casos, "0 de dano" não significava imunidade.
3. **Treino curto.** Foram só 50 mil passos.

Isso vira o próximo experimento: treinar mais, com várias seeds, e testar se aumentar a frequência de oponentes com Levitate no treino faz o agente aprender a reagir à memória.

Reproduzir: `python train.py --algo ppo --reward shaped --seed 42 --timesteps 50000 --name ppo-shaped-50k-final`; `python -m scripts.probe_policy results/runs/ppo-shaped-50k-final 4000`; `python scripts/make_figs_ppo.py`.

---

## ⏸ Pausa para gravar 2: o agente treinado jogando

**Gravado** em `~/Videos/PokeIA-videos/fase2-ppo-primeiro-agente/`:
- `swampert-vs-skarmory-ppo-1.webm` e `-2.webm`: o acerto contra Voador.
- `swampert-vs-latios-ppo-1.webm` e `-2.webm`: o acerto contra Levitate, reconhecido pelo tipo.
- `swampert-vs-chimecho-ppo-falha-memoria.webm`: a falha, com Earthquake repetido mesmo com a memória marcando 0.


O `demo.py` agora aceita `--politica ppo`. A cada turno, o terminal mostra **a memória do agente** e o golpe escolhido. Por isso vale gravar a tela do navegador **e** a do terminal lado a lado.

1. Com o servidor rodando, abra `http://localhost:8000`.
2. **Acerto:** `python scripts/demo.py assistir --politica ppo --oponente skarmory --partidas 2`. O agente nunca usa Earthquake contra Voador e vai de Surf ou Ice Beam.
3. **Acerto contra Levitate:** `python scripts/demo.py assistir --politica ppo --oponente latios --partidas 2`. Na maioria das partidas ele evita o Earthquake logo de cara, por causa do tipo Dragão/Psíquico.
4. **Falha:** `python scripts/demo.py assistir --politica ppo --oponente chimecho --partidas 1`. O terminal mostra `memória=[0.0, …] -> earthquake` turno após turno: o agente "sabe" que o golpe não fez nada e repete mesmo assim.

---

## Marco 7: PPO completo, e a memória só funciona com um sinal limpo (09/12)

**Como chegamos lá.** O caso do Chimecho (Marco 6) gerou três hipóteses para o agente ignorar a memória. Montamos um experimento para cada uma, mudando **uma coisa só** em relação à base, sempre com 3 seeds:

| Configuração | O que muda | Hipótese testada |
|---|---|---|
| Base 300k | PPO, recompensa `sparse` ou `shaped`, 300 mil passos | (referência) |
| H1 | 1 milhão de passos | treino curto demais |
| H2 | 30% das batalhas de treino contra oponentes com Levitate | exemplos raros (eram cerca de 5%) |
| H3 | a observação ganha flags "este golpe bloqueado por imunidade", lidas da mensagem `-immune` que o Showdown envia (para um humano, aparece na tela como "não afeta o Chimecho") | sinal com ruído |

Foram 15 treinos (6,6 milhões de passos, cerca de 2 horas com 4 treinos em paralelo). Cada modelo foi avaliado em 1000 batalhas contra cada tipo de oponente (aleatório, maior dano e heurística) e em 200 batalhas só contra o Chimecho. Tudo isso passou pelo novo `evaluate.py`, o mesmo script que vai avaliar o DQN e o Q-Learning.

### 7a. Recompensa `sparse` contra `shaped`: empate

![PPO sparse vs shaped](figuras/06_ppo_sparse_vs_shaped.png)

As duas recompensas chegam ao mesmo lugar, cerca de 91% contra o oponente aleatório, e por volta de 100 mil passos já superam a heurística. A `shaped` sobe um pouco mais rápido no começo, mas a diferença final (0,3 a 1,6 ponto) fica dentro da variação entre seeds. **Conclusão: no 1v1, onde as batalhas duram 3 ou 4 turnos, a recompensa por HP não é necessária.** A vitória chega rápido, e o sinal de fim de batalha basta para o agente aprender.

### 7b. Mais treino resolveu boa parte do Levitate, mas não a memória

| Contra Levitate (oponente aleatório) | Vitória |
|---|---|
| Heurística (baseline) | 40% |
| PPO 50k (Marco 6) | 68% |
| PPO base 300k | 82% |
| PPO H1 1M | 84% |

Treinar 6 vezes mais (de 50k para 300k) já levou a vitória contra Levitate de 68% para 82%. Mesmo assim, **o agente base ainda repete Earthquake depois da imunidade em 43% dos casos contra o Chimecho**. Com 1M passos, o H1 reduz isso para 31%, mas não elimina.

### 7c. As três hipóteses: só uma ensinou o agente a reagir

![Memória por hipótese](figuras/07_memoria_por_hipotese.png)

- **H3, sinal limpo: funcionou.** **0 repetições** em 5807 golpes depois de uma imunidade confirmada contra o Chimecho. Nas três seeds, o agente tenta o Earthquake uma vez, vê o `-immune` e troca de golpe. A vitória contra o Chimecho sobe para 91%. A lição: **a memória antiga (variação de HP) tinha ruído demais.** "O HP não caiu" também acontecia quando o oponente se curava ou usava Protect, então o agente não podia confiar nela. Com um sinal que significa só "imune", ele aprendeu na hora.
- **H1, treino longo: ajudou pouco.** A repetição caiu de 43% para 31%, com muita variação entre seeds.
- **H2, mais Levitate: parece o melhor, com 98% contra o Chimecho, mas é uma ilusão.** O agente *nunca usa* Earthquake contra o Chimecho, nem uma vez para testar. Isso indicava que ele não estava reagindo à memória, e sim decorando algo. Fomos verificar.

### 7d. A superstição do H2

![Superstição do H2](figuras/08_h2_supersticao_psiquico.png)

O agente do H2 viu muitos Chimechos, Latios e Lunatones no treino, todos com o tipo Psíquico e todos imunes a Earthquake. Ele aprendeu **"Psíquico, então não use Earthquake"**, uma regra falsa. Contra Psíquicos sem Levitate (Alakazam, Starmie, Metagross e outros), em que Earthquake acerta normalmente, ele usa o golpe em só 25% dos turnos, contra cerca de 94% nas outras configurações. **A vitória contra eles cai de 88–90% para 73%.**

Esse é um exemplo clássico de **correlação espúria**, ou viés de distribuição: mudar a distribuição do treino ensinou um atalho que funciona no treino e falha fora dele. O H3 resolve o mesmo problema sem esse custo, com 90% contra esses mesmos Psíquicos.

### 7e. Quadro geral: PPO contra os baselines (média de 3 seeds)

| Swampert ↓ / oponente → | Aleatório | Maior dano | Heurística | Levitate (oponente heurística) |
|---|---|---|---|---|
| Baseline aleatório | 76% | 72% | 59% | 55% |
| Baseline maior dano | 72% | 71% | 65% | 15% |
| Baseline heurística | 88% | 88% | 81% | 36% |
| PPO base shaped 300k | 91% | 90% | 83% | 71% |
| **PPO H3 (sinal de imunidade)** | **92%** | **90%** | **83%** | **80%** |

O PPO treinou **só contra o oponente aleatório** e mesmo assim generaliza para oponentes melhores. Contra o oponente heurístico, empata com a heurística no geral (83% contra 81%) e **vence com folga contra Levitate (80% contra 36%)**.

**Escolha para a comparação final.** O **PPO H3** é o melhor PPO. Para comparar os algoritmos de forma justa, o DQN e o Q-Learning devem usar a mesma observação com sinal de imunidade. A versão base continua como referência.

Reproduzir: os treinos e a avaliação estão listados em `results/eval/fase3-ppo.md`; tabelas em `results/eval/summary.csv`; figuras em `python scripts/make_figs_fase3_ppo.py`.

---

## ⏸ Pausa para gravar 3: memória funcionando e superstição

Precisa do servidor na porta 8000; o worker deixou um rodando num terminal do Orca. Grave o navegador e o terminal lado a lado:

1. **A memória funcionando (H3):** `python scripts/demo.py assistir --politica ppo --run-dir results/runs/ppo-shaped-300k-immune-s1 --oponente chimecho --partidas 2`. Turno 1: Earthquake, que não afeta o Chimecho. Do turno 2 em diante: Surf.
2. **Para comparar, a falha do Marco 6** já foi gravada (`swampert-vs-chimecho-ppo-falha-memoria.webm`).
3. **A superstição (H2):** `python scripts/demo.py assistir --politica ppo --run-dir results/runs/ppo-shaped-300k-lev30-s1 --oponente alakazam --partidas 3`. O agente hesita em usar Earthquake (por exemplo, abre com Toxic) contra um Psíquico que leva Earthquake normalmente. Vale rodar também `--oponente starmie`.
4. **Opcional:** o mesmo comando do item 3 com `--run-dir results/runs/ppo-shaped-300k-immune-s1`. O H3 usa Earthquake no Alakazam sem hesitar.

Pasta sugerida: `~/Videos/PokeIA-videos/fase3-ppo-experimentos/`.

**Gravado (12/12)**, em `~/Videos/PokeIA-videos/fase3-ppo-experimentos/`:
- `swampert-vs-chimecho-ppo-imune-1.webm` e `-2.webm`: Earthquake no turno 1, "It doesn't affect...", e Surf em todos os turnos seguintes. Nos dois vídeos o terminal mostra a memória mudando de `-1` para `0.0` no slot do Earthquake.
- `swampert-vs-alakazam-ppo-supersticao.webm`: o H2 abre com Toxic duas vezes contra o Alakazam e só usa Earthquake no turno 3. O Earthquake tira 72% do HP de uma vez.

---

## Marco 7f: o PPO chegou ao teto do 1v1? (12/12)

**Como chegamos aqui:** depois do Marco 7, a pergunta foi se ainda valia a pena treinar mais o PPO. Usei dois testes.

**1. A curva de treino do H3 achata cedo.** Taxa de vitória no treino, em blocos de 50 mil passos (3 seeds):

| seed | 0–50k | 50–100k | 100–150k | 150–200k | 200–250k | 250–300k |
|---|---|---|---|---|---|---|
| 1 | 84,8% | 89,4% | 89,9% | 90,4% | 91,1% | 91,3% |
| 2 | 85,6% | 90,1% | 90,8% | 91,0% | 90,9% | 91,0% |
| 3 | 85,3% | 89,1% | 90,9% | 91,1% | 91,3% | 91,0% |

A partir de 150 mil passos, quase nada muda. O H1 também mostrou isso: 1 milhão de passos sem o sinal de imunidade ficou só ~1 ponto acima de 300 mil.

**2. As derrotas que sobram são, na maior parte, azar.** A avaliação usa os mesmos 1000 oponentes, na mesma ordem, para todos os modelos. Cada seed do H3 perde cerca de 8% das batalhas, mas **só 1% das batalhas é perdida pelas 3 seeds ao mesmo tempo**. E toda batalha perdida pelo H3 foi vencida por algum outro modelo. Se fosse uma falha de estratégia, as três seeds perderiam as mesmas batalhas. Na prática, as derrotas mudam de lugar de uma seed para outra, o que aponta para golpe crítico, erro de precisão (Ice Beam e Toxic erram) e para a escolha aleatória do oponente. Esse resíduo não se resolve treinando mais.

**Conclusão:** no 1v1 contra oponente aleatório, o PPO com sinal de imunidade está no teto prático, com cerca de 92%. A combinação "1 milhão de passos + sinal de imunidade" não foi testada, e pela curva acima não deve compensar.

---

## Marco 7g: limitação de design, o agente não sabe qual Pokémon está enfrentando (12/12)

**O que vimos:** mesmo o melhor PPO (H3, 300 mil passos) **usa Earthquake uma vez** contra o Chimecho, recebe o "não afeta" e só então troca de golpe. Ele não começa sabendo que o Chimecho é imune.

**Por que isso acontece:** a observação só traz os **tipos** do oponente. Não traz a espécie nem a habilidade, e o Levitate é uma **habilidade**. Para a rede, Chimecho e Alakazam são idênticos (Psíquico puro). Como a política é uma função da observação, os dois recebem a mesma decisão no turno 1. Com essa informação, "testar uma vez e trocar" é a **melhor política possível**, e treinar mais não muda nada. É um caso de **observabilidade parcial criada pelo nosso design**, não um limite do jogo: na batalha, a espécie é pública, e na Gen 3 todas as espécies com Levitate do pool só podem ter essa habilidade.

**A prova está no pool de oponentes (2243 sets):** a combinação de tipos só identifica o Levitate em parte dos casos.

| Tipos do oponente | Espécies com Levitate | Espécies sem Levitate | O agente consegue saber pelo tipo? |
|---|---|---|---|
| Dragão/Psíquico | Latios, Latias (20) | — | sim |
| Psíquico/Pedra | Lunatone, Solrock (15) | — | sim |
| Terra/Psíquico | Claydol (15) | — | sim |
| Fantasma/Veneno | Gengar (13) | — | sim |
| Dragão/Terra | Flygon (12) | — | sim |
| **Psíquico** | Chimecho, Unown (23) | Alakazam, Mewtwo, Espeon, Deoxys… (133) | **não** (15% imunes) |
| **Fantasma** | Misdreavus (14) | Banette, Dusclops (29) | **não** (33% imunes) |
| **Veneno** | Weezing (11) | Muk, Swalot, Arbok, Seviper (45) | **não** (20% imunes) |

Dos 123 sets com Levitate, **48 (39%) são indistinguíveis** de um oponente comum. Isso explica as duas coisas que vimos no Marco 7: o Latios era evitado já no turno 1 (tipo único), e o H2 virou superstição contra Psíquicos (tipo ambíguo).

**O que faríamos diferente:** incluir a identidade do oponente na observação. A forma mais barata seria um bit "pode ter Levitate", vindo da pokédex (`possible_abilities`). A mais geral seria um embedding da espécie. O custo é pequeno: é informação pública, e um jogador humano a usa o tempo todo. **Decisão:** manter a observação H3 até a entrega, para que PPO, DQN e Q-Learning sejam comparados sobre a mesma observação. A melhoria fica como trabalho futuro.

Reproduzir a tabela: contagem de `data/opponent_pool_gen3.json` por combinação de tipos (pokédex Gen 3 do poke-env) e `env/groups.py:LEVITATE_SPECIES`.

---

## Marco 8: DQN empata com o PPO, e aprende a memória sozinho (12/12)

**Como chegamos aqui:** mesmo ambiente, mesma avaliação (os mesmos 1000 oponentes por adversário, seed 42) e mesma configuração escolhida para o PPO: recompensa shaped, 300 mil passos, sinal de imunidade, 3 seeds. Além disso, para entender o algoritmo, rodamos três variações: sem o sinal de imunidade, recompensa sparse e 1 milhão de passos. Foram 12 treinos e 43.200 batalhas de avaliação, que levaram cerca de 2 horas. Hiperparâmetros padrão, sem ajuste.

![DQN vs PPO](figuras/09_dqn_vs_ppo.png)

**8a. No resultado final, DQN e PPO empatam.** DQN: 91% / 91% / 83% contra os oponentes aleatório / maior dano / heurístico. PPO: 92% / 90% / 83%. Os intervalos de confiança se sobrepõem nos três confrontos. Contra Levitate (com oponente heurístico), o DQN faz 82% e o PPO 80%. A heurística de tipos fazia 36%.

**8b. A surpresa: o DQN aprendeu a usar a memória ruidosa sem precisar do sinal de imunidade.** Sem o sinal, o PPO repetia o Earthquake contra o Chimecho em 43% dos casos depois de ver a imunidade. O DQN repete em só 2% (gráfico da direita). Ainda é imperfeito: contra o grupo Levitate do pool inteiro, a repetição fica em 13–19%, e com o sinal cai para 0–2%. **Nossa hipótese** (não testada) para a diferença é o *replay buffer*. O DQN guarda as transições e as revisita muitas vezes. Como "Earthquake num Levitate" acontece em poucos por cento das batalhas, essa lição rara é reaprendida várias vezes. O PPO é *on-policy*: usa cada batalha em uma atualização e descarta. Por isso, o sinal ruidoso e raro não chegava a ser aprendido.

**8c. Contraponto: com o sinal, o DQN fica um pouco menos consistente que o PPO.** O PPO com sinal teve zero repetições nas 3 seeds. No DQN com sinal, duas seeds ficam em 0–1%, mas a seed 3 repete em 11% (94 de 865 golpes). Políticas tiradas do *argmax* de valores Q são mais sensíveis à seed.

**8d. Sparse vs shaped de novo quase empata.** Com sparse, o DQN vai um pouco melhor contra o oponente aleatório (+1,1 ponto) e um pouco pior contra os oponentes maior dano e heurístico (−2,6 e −2,4 pontos). É a mesma conclusão do PPO: em batalhas de 3 ou 4 turnos, a recompensa intermediária quase não importa.

![Curvas de treino](figuras/10_curvas_dqn_vs_ppo.png)

**8e. A curva de treino do DQN engana.** Ela sobe devagar, e o DQN de 1 milhão de passos parece aprender três vezes mais devagar que o de 300 mil. Mas o que a curva mostra é, em boa parte, o **ε (exploração aleatória)** caindo. O DQN joga uma fração dos turnos ao acaso até chegar a 65% do orçamento de passos, e as duas curvas só alcançam o platô exatamente quando o ε chega a 0,05 (linhas tracejadas). Na avaliação, sem exploração, 1 milhão de passos não melhorou nada em relação a 300 mil (91% contra 91%). **Lição para a comparação final:** curvas de treino de algoritmos com exploração diferente não podem ser comparadas diretamente. Para medir eficiência de amostra de forma justa, é preciso avaliar os checkpoints (salvos a cada 10 mil passos) sem exploração.

**Detalhe técnico:** o DQN do stable-baselines3 não usa a máscara de ações no treino. Escolhas inválidas (golpe sem PP) foram 0,5–0,8% dos passos. O ambiente as troca por um golpe válido sorteado. Na avaliação, o argmax é feito só entre golpes válidos (há teste para isso).

Fonte completa: `results/eval/fase4-dqn.md`. Figuras: `scripts/make_figs_fase4_dqn.py`.

**Gravado (12/12):** `~/Videos/PokeIA-videos/fase4-dqn/swampert-vs-chimecho-dqn-sem-sinal-derrota.webm`. O DQN *sem* sinal de imunidade enfrenta o Chimecho, e a derrota foi gravada de propósito:
- **Decisão certa:** Earthquake no turno 1 ("It doesn't affect..."). Depois disso, nunca mais usa Earthquake.
- **Testa os golpes ainda não usados:** Toxic no turno 2, Surf no turno 3 e Ice Beam no turno 4. Na memória, os golpes nunca usados aparecem como `-1`, e o agente parece ter aprendido a experimentá-los. Um detalhe imperfeito: no turno 4 ele escolhe Ice Beam em vez de repetir o Surf, que tem STAB.
- **Perde mesmo assim, e por motivos que estão fora do controle dele.** O Chimecho usa Calm Mind duas vezes (+2 de Ataque Especial e +2 de Defesa Especial). Por isso o Surf tira só 19%, e o Psychic tira 44% e ainda baixa a Defesa Especial do Swampert (efeito secundário aleatório). É um exemplo concreto do Marco 7f: as derrotas que sobram vêm da sorte do oponente, não de decisões erradas do agente.

---

## Marco 9: Q-Learning, uma tabela pequena quase alcança as redes (12/12)

**Como chegamos aqui:** mesmo protocolo das fases do PPO e do DQN (shaped, 300 mil passos, 3 seeds, mesma avaliação). O estado do Q-Learning é uma tabela feita à mão com 5 informações: tipo 1 e tipo 2 do oponente, HP do Swampert e HP do oponente em 3 faixas cada, e 1 bit de memória sobre o Earthquake. Rodamos o bit em duas versões: a ruidosa ("o Earthquake não tirou HP") e a de imunidade ("o Showdown avisou que não afeta"). Também rodamos 1 milhão de passos. No mesmo lote, avaliamos **sem exploração** os checkpoints dos três algoritmos, de 10 mil a 300 mil passos, para corrigir a curva enganosa do DQN (Marco 8e).

![Comparação final](figuras/12_comparacao_final.png)

**9a. Com cerca de 900 estados, a tabela chega a 89%.** O Q-Learning fez 88,8% / 88,6% / 81,0% contra os oponentes aleatório / maior dano / heurístico. As redes ficam 2–3 pontos acima: PPO 92/90/83 e DQN 91/91/83. A tabela empata com a heurística de tipos (88/88/81), mas sem que ninguém tenha programado regra nenhuma. O que falta à tabela em relação às redes: PP, status (Toxic aplicado ou não), boosts e um HP mais fino. Esses 2–3 pontos medem o valor dessas informações a mais.

**9b. Das 5.508 combinações possíveis, só cerca de 900 aparecem.** Com 226 espécies no pool, a maioria das combinações de tipos nunca acontece. Por isso, em 110.770 decisões de avaliação, só **uma** caiu num estado nunca visto no treino. O medo clássico do Q-Learning tabular, a explosão de estados, não se aplicou aqui, porque escolhemos as 5 informações certas.

![Checkpoints sem exploração](figuras/11_checkpoints_3_algoritmos.png)

**9c. A descoberta mais importante da comparação: o 1v1 é aprendido muito rápido.** Avaliados sem exploração, **os três algoritmos já fazem 85–89% com só 10 mil passos** (cerca de 2.500 batalhas), quase o nível da heurística. O PPO e o DQN chegam ao platô de cerca de 91–92% entre 50 mil e 70 mil passos. O Q-Learning sobe mais devagar e só passa de 90% em 300 mil. As curvas de treino dos Marcos 7 e 8, que subiam até 200 mil passos, mostravam a exploração aleatória diminuindo, não o agente aprendendo. Isso reforça o Marco 7f: neste 1v1, o problema fica perto do teto muito cedo. (Cada ponto tem 500 batalhas por seed, então oscilações de ±2 pontos são ruído.)

**9d. Resultado negativo: mais treino piorou o Q-Learning.** Com 1 milhão de passos, a tabela fica mais completa (99% dos estados observados, contra 96%), mas a vitória cai para 87,3% / 87,7% / 78,9%. A queda é maior contra o oponente heurístico (−2,1 pontos). **Hipótese** (não testada): cada célula da tabela mistura situações diferentes, por exemplo "Grama com HP alto" junta oponentes muito diferentes. Com taxa de aprendizado fixa, o valor de cada célula fica oscilando em vez de convergir, e o agente se ajusta demais ao oponente aleatório do treino.

**9e. Estudo de caso da memória, de novo.** Com o bit ruidoso, a tabela repete o Earthquake no Chimecho depois da imunidade em 25% dos casos contra oponentes melhores e vence só 31–34%. Com o bit de imunidade, a repetição cai para 1% e a vitória sobe para 72–74%. Mesma lição do PPO: o agente só usa bem o que observa com clareza. O DQN foi o único que se virou com o sinal ruidoso (Marco 8b).

**Demo:** `--politica qlearning` funciona no `scripts/demo.py`. Num teste rápido contra o Skarmory (Aço/Voador), a tabela escolheu Surf, que é o golpe certo: o Ice Beam é neutro (Aço resiste, Voador é fraco) e o Surf tem STAB.

Fonte completa: `results/eval/fase5-qlearning.md` e `results/eval/checkpoints.csv`. Figuras: `scripts/make_figs_fase5_qlearning.py`.

---

## Próximos marcos

- Marco 10: comparação final entre os três algoritmos.
