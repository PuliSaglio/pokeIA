# Diário do experimento extra: 3v3 com PPO (Gen 3)

Continuação do [diário do 1v1](../diario.md), no mesmo formato. Cada entrada diz **o que vimos**, **como chegamos lá** e **por que acontece**, com uma figura ou tabela como prova. **Hipótese** marca o que não foi testado. Os números vêm de `results/eval/3v3/` (relatório completo: [`relatorio-3v3.md`](../../results/eval/3v3/relatorio-3v3.md)) e as figuras de `scripts/make_figs_3v3.py`.

**Por que um 3v3.** No 1v1, PPO, DQN e Q-Learning já chegavam a 85–89% com 10 mil passos. As derrotas que sobravam eram, em boa parte, azar. O 3v3 é o degrau seguinte: traz a **troca de Pokémon**, a decisão estratégica que faltava, e batalhas mais longas. É um experimento extra. Um resultado negativo, bem documentado, também valeria.

**Protocolo em uma frase.** Time fixo (Swampert, Charizard e Venusaur, nível 100) contra 3 sets sorteados de um pool de 2243, sem espécie repetida, em `gen3customgame`. Treino com MaskablePPO contra oponente aleatório, 3 seeds por configuração, 300 mil passos. Avaliação sem exploração: 1000 batalhas contra cada um dos oponentes aleatório, maior dano e heurístico, com os **mesmos times** para todas as políticas (seed 42) e IC95 de Wilson.

---

## Marco 3v3-1: um time forte demais repetiria o problema do Marco 2 (12/12)

**Como chegamos lá.** Antes de escrever o ambiente, medimos quanto cada time candidato vence **jogando ao acaso**. Foram 300 a 400 batalhas por célula, contra times sorteados do pool.

| Time do agente (todos com Swampert) | Aleatório × aleatório | Aleatório × heurístico | Heurística × heurístico |
|---|--:|--:|--:|
| + Salamence + Metagross | 86% | 45% | 89% |
| + Charizard + Snorlax | 85% | 48% | 90% |
| + Charizard + Lapras | 80% | 41% | 88% |
| **+ Charizard + Venusaur (escolhido)** | **77%** | **31%** | **83%** |
| + Charizard + Jolteon | 65% | 26% | 86% |

**O que vimos.** O pool tem muitas espécies fracas no nível 100. Com um time "de torneio", o jogador **aleatório** já vence 86% do oponente aleatório e não sobra espaço para o RL mostrar ganho. É o mesmo problema do Marco 2, agora pelo lado do time. Quem separa as políticas é o oponente **heurístico**, que vai de 31% (aleatório) a 83% (heurística) com o time escolhido.

**Decisão.** Ficou o trio Fogo/Água/Grama, um time sem exageros em que cada Pokémon cobre a fraqueza de outro. A Grama, fraqueza 4x do Swampert, é resistida pelos outros dois. Isso gera momentos de troca "certa" fáceis de medir. Nenhum set tem golpe que derrube o próprio usuário (lição do Marco 2).

Reproduzir: scripts de medição prévia (fora do repositório). Os números oficiais estão no Marco 3v3-3.

---

## Marco 3v3-2: o ambiente 3v3 (12/12)

**Como chegamos lá.** Criamos módulos novos sem tocar no 1v1: `env/pokemon_env_3v3.py`, `env/observation_3v3.py`, `env/actions_3v3.py`, `train_3v3.py`, `evaluate_3v3.py` e `scripts/demo_3v3.py`, com 14 testes novos (32 no total, todos passando).

- **Ações:** 7, em ordem estável. São os 4 golpes do Pokémon ativo, na ordem do set, mais 3 trocas, **uma por slot fixo do time**, com o slot do ativo mascarado. "Trocar para o Charizard" é sempre a ação 5, quem quer que esteja ativo. Com 2 trocas relativas, o índice mudaria de significado.
- **Máscara sempre derivada do estado.** Golpes saem de `available_moves` e trocas de `available_switches`. Na troca forçada após um desmaio, só há trocas. As armadilhas da Gen 3 (Arena Trap, Shadow Tag, Magnet Pull) chegam do Showdown como "nenhuma troca disponível". Struggle e recarga viram ação automática, que aconteceu em 3 de 949 batalhas do smoke, todas acima de 80 turnos.
- **Observação:**
  - os 3 Pokémon do agente: HP, status, ativo, desmaiado;
  - boosts e PP do ativo;
  - tipos, HP, status e boosts do oponente ativo, mais quantos oponentes foram revelados e quantos desmaiaram;
  - a memória de imunidade do 1v1 (evento `-immune`), agora **guardada por espécie do oponente**: ela volta quando aquele oponente retorna.
- **Identidade do oponente (nova, pendência do Marco 7g).** São 6 stats base mais 12 bits de "pode ter a habilidade X" (Levitate, Wonder Guard, Volt Absorb, Water Absorb, Flash Fire, Thick Fat, Intimidate, Sturdy, Soundproof, Shadow Tag, Arena Trap, Magnet Pull), tirados da pokédex Gen 3. Tudo é informação pública: quando a habilidade se revela na batalha, só o bit dela fica ligado. Não usamos a habilidade do set sorteado, que o agente não vê.
- **Recompensa:** `sparse` (±1 no fim) ou `shaped` (±1 mais 0,5 × saldo de HP somado ÷ 3, mais 0,1 por desmaio de saldo).

**Velocidade.** Cerca de 320 passos/s com 4 treinos em paralelo, então 300 mil passos levam ~15 min e ~22 mil batalhas. O 3v3 saiu tão barato quanto o 1v1 por passo, porque o custo é a ida e volta ao servidor a cada decisão, e não o tamanho da batalha.

**Três configurações, 3 seeds cada:**

| Config | Recompensa | Identidade | Para quê |
|---|---|---|---|
| A | shaped | sim | principal |
| B | sparse | sim | sparse × shaped (A × B) |
| C | shaped | não, só tipos | controle comparável ao 1v1 (A × C) |

Reproduzir: `results/eval/3v3/_execucoes/bateria.sh` (porta 8001).

---

## ⏸ Pausa para gravar 1: a primeira batalha 3v3

Com o Showdown na porta 8000, abra `http://localhost:8000` e escolha um nome. A demo imprime o link da batalha e cada decisão, incluindo se a troca foi voluntária ou forçada.

```bash
.venv/bin/python scripts/demo_3v3.py assistir --politica heuristic --partidas 2
.venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-ppo-shaped-id-300k-s3 --partidas 2
```

---

## Marco 3v3-3: o PPO empata com a heurística e passa o aleatório por 19 a 47 pontos (12/12)

![Vitória por oponente](figuras/01_vitoria_por_oponente.png)

| Política | vs aleatório | vs maior dano | vs heurístico |
|---|--:|--:|--:|
| A · shaped + identidade | 97,3 ± 0,2 | 93,9 ± 0,7 | 81,0 ± 1,0 |
| B · sparse + identidade | 97,4 ± 0,2 | 93,8 ± 2,9 | 79,3 ± 4,8 |
| C · shaped, só tipos | 97,3 ± 0,9 | 94,3 ± 1,1 | 81,5 ± 1,1 |
| Time jogando aleatório | 78,3 | 57,4 | 34,4 |
| Time jogando "maior dano" | 75,6 | 56,5 | 29,1 |
| Time jogando a heurística | 96,0 | 94,3 | 80,5 |

Os valores são a média ± desvio entre seeds, em %, com 1000 batalhas por célula.

**O que vimos.** As três configurações vencem com folga o **mesmo time jogando ao acaso**: +19 pontos contra o oponente aleatório, +37 contra o maior dano e **+47 contra o heurístico**. O critério do ponto de decisão (vencer claramente o time aleatório) está cumprido com margem. Contra o heurístico, o PPO **empata com a heurística programada à mão** (81,0% contra 80,5%, ICs sobrepostos). As batalhas do PPO duram ~8,5 turnos contra o heurístico, a mesma duração das da heurística.

**Por que importa.** Sem nenhuma regra de tipos programada, o agente chegou ao nível de uma heurística que conhece a tabela de tipos e os stats. No 1v1, o PPO passava a heurística por ~2 pontos. No 3v3, ele só a alcança: o espaço de decisões é maior.

---

## Marco 3v3-4: contra o oponente aleatório o 3v3 também satura cedo, e contra o heurístico a curva continua subindo (12/12)

![Checkpoints sem exploração](figuras/02_checkpoints.png)

**Como chegamos lá.** Avaliamos 10 checkpoints de cada run **sem exploração**, com 500 batalhas contra o aleatório e contra o heurístico. É a lição dos Marcos 8e e 9: a curva de treino engana quando a exploração muda.

**O que vimos.**
- **Contra o oponente aleatório**, a história do 1v1 se repete: 88–90% com só 10 mil passos e platô em ~97% a partir de 100 mil.
- **Contra o heurístico**, a curva conta outra história: de ~52% em 10 mil passos para ~80% em 300 mil, subindo devagar até o fim. O pedaço que exige planejamento é aprendido aos poucos.

**Por que importa.** O oponente aleatório não pune quase nenhum erro, então avaliar só contra ele escondia o aprendizado. Isso vale como recado metodológico para a apresentação: **a régua precisa ser difícil o bastante para medir o que se quer**. Fica em aberto se 1 milhão de passos subiria além da heurística. Esse treino não foi feito.

---

## Marco 3v3-5: o agente aprendeu a trocar, mas troca menos que a heurística (12/12)

![Trocas em desvantagem](figuras/05_trocas_desvantagem.png)

**Como chegamos lá.** Em cada decisão não forçada, medimos se o ativo estava em desvantagem. A régua é a mesma que a heurística usa para decidir trocar: o `_estimate_matchup` do poke-env abaixo de −2. Uma segunda régua, a fraqueza de tipo simples, está no relatório. Os números abaixo são contra o oponente heurístico, média das 3 seeds.

| Política | P(troca \| desvantagem) | P(troca \| sem desvantagem) | Reserva escolhido era melhor |
|---|--:|--:|--:|
| A · shaped + identidade | 33% | 1,1% | 92% |
| B · sparse + identidade | 31% | 2,3% | 89% |
| C · shaped, só tipos | 46% | 0,7% | 94% |
| Time jogando aleatório | 24% | 21% | 53% |
| Time jogando a heurística | 86% | 0,0% | 100% |

**O que vimos.**
- O PPO **troca de forma seletiva**. Em desvantagem, troca de 13 a 66 vezes mais do que sem desvantagem, conforme a configuração. O aleatório troca ~22% das vezes em qualquer situação.
- Quando troca, o reserva escolhido tem matchup melhor em ~90% dos casos.
- Ainda assim, troca bem menos que a heurística em desvantagem: 31–46% contra 86%.

**Por que pode acontecer (hipótese).** Trocar custa um turno e um golpe recebido de graça. O oponente de treino é aleatório e raramente explora a desvantagem, então "ficar e atacar" muitas vezes basta. O fato de o PPO empatar com a heurística trocando a metade das vezes sugere que parte das trocas da heurística é desnecessária. Para testar, seria preciso treinar contra o heurístico, o que fica como extra opcional.

---

## Marco 3v3-6: Swampert contra Grama, duas estratégias para o mesmo problema (12/12)

![Swampert contra Grama](figuras/06_swampert_grama.png)

**O que vimos.** A Grama acerta o Swampert com 4x. A heurística resolve sempre trocando, em ~96% dos casos e quase sempre para o Charizard. As 9 políticas treinadas se dividem:

| Run (vs heurístico) | Decisões | Troca | Ação mais comum |
|---|--:|--:|---|
| C-s1, C-s2, C-s3, B-s1 | 254–297 | 69–78% | → Charizard |
| A-s2, A-s3, B-s2 | 295–335 | 55–64% | → Charizard |
| **A-s1, B-s3** | 371–387 | **24–28%** | **Ice Beam (2x na Grama)** |

**Por que acontece.** As duas estratégias são razoáveis. O Ice Beam é super efetivo contra a Grama e evita o golpe grátis que a troca entrega. Trocar para o Charizard protege o Swampert para depois. O PPO não tem um "jeito certo" programado: seeds diferentes acharam ótimos locais diferentes, com vitória parecida. É um bom exemplo de **política aprendida que não é cópia da heurística**.

---

## ⏸ Pausa para gravar 2: o agente treinado trocando na hora certa

A opção `--lider` fixa a espécie que abre o time do oponente. Com o Sceptile abrindo, o Swampert começa em desvantagem 4x. Num teste na porta 8001, o PPO C-s2 trocou para o Charizard **no turno 1**.

```bash
# Run que mais troca nesse caso (78%):
.venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-ppo-shaped-noid-300k-s2 --lider sceptile --partidas 3
# Contraste: uma seed que prefere atacar com Ice Beam
.venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-ppo-shaped-id-300k-s1 --lider sceptile --partidas 3
# A heurística, para comparar
.venv/bin/python scripts/demo_3v3.py assistir --politica heuristic --lider sceptile --partidas 2
```

Outros líderes de Grama no pool: `ludicolo`, `breloom`, `meganium`, `exeggutor` e `shiftry`.

---

## Marco 3v3-7: sparse × shaped, o resultado final empata de novo, mas o shaped aprende mais rápido (12/12)

![Sparse vs shaped](figuras/03_sparse_shaped.png)

**O que vimos.**
- **No fim (300 mil passos)**, A e B empatam: 81,0% contra 79,3% diante do heurístico. É a mesma conclusão do 1v1.
- **No caminho**, o shaped aprende mais rápido. Sem exploração, contra o heurístico: 70,9% contra 64,5% em 50 mil passos e 76,2% contra 70,2% em 100 mil.
- **Estabilidade**, o sparse é bem menos estável entre seeds: a seed 1 de B ficou em 73,8% contra o heurístico, enquanto as outras ficaram em ~82%.

**Por que acontece.** No 1v1, a batalha durava 3–4 turnos e o ±1 do fim já chegava rápido a cada decisão. No 3v3, com ~20 decisões por batalha no treino, o sinal intermediário de HP e desmaios dá crédito mais cedo às boas jogadas. A pergunta "o shaped ajuda em batalhas longas?" ganha uma resposta parcial: **ajuda na eficiência de amostra e na estabilidade, não no teto**.

---

## Marco 3v3-8: a identidade do oponente corrige o primeiro contato, mas não muda a vitória (12/12)

![Identidade vs só tipos](figuras/04_identidade_tipos.png)

**Como chegamos lá.** No Marco 7g, o agente 1v1 testava Earthquake uma vez contra o Chimecho antes de aprender que era imune, porque, pelo tipo, o Chimecho é igual ao Alakazam. A comparação A × C mede o efeito de dar a identidade.

**O que vimos.**
- **Vitória:** igual. Contra o heurístico, 81,0% com identidade e 81,5% só com tipos.
- **Primeiro contato com um Levitate, com um golpe de Terra disponível:** C usa o golpe sem efeito em ~30–33% dos contatos e A em ~8–9%. Isso equivale a **um quarto** dos erros, mas com variação grande entre seeds (±10–14 pontos, ~450 contatos por configuração).
- **Para comparar:** a heurística, que ignora habilidades, erra em 62–72% desses contatos.

**Por que a vitória não muda.** Contra o Levitate, um golpe perdido custa um turno. Num time de 3, o agente ainda tem Surf, Ice Beam e as trocas para recuperar, e os Levitate são só ~5% dos contatos. A identidade resolve o problema que o Marco 7g previu, mas o problema era pequeno. O Levitate é um estudo de caso, não o centro.

**Hipótese não testada.** C troca mais em desvantagem do que A (46% contra 33%) e troca mais o Swampert diante da Grama. Sem stats base, o C talvez use "troca na dúvida" para compensar o que não sabe sobre o oponente.

---

## Marco 3v3-9: lacunas, Charizard de um golpe só e status quase abandonados (12/12)

**O que vimos:**
- **Charizard só usa Flamethrower**, mesmo contra Água, Pedra e Elétrico (95–100% das decisões), e nunca troca nessa situação. A heurística, no mesmo caso, usa Earthquake em 40–50% das vezes e troca em 7–14%.
- **O Venusaur quase não troca** em desvantagem (contra Fogo, Voador, Gelo ou Psíquico, troca em 0–6% dos casos), assim como a heurística.
- **O Toxic praticamente sumiu:** menos de 2% das primeiras decisões contra cada oponente. No 1v1 ele era o "plano B" aprendido ([lacunas](../lacunas.md), seção 2). O Sleep Powder fica abaixo de 10%.
- Na demo, o Venusaur usou Giga Drain no Sceptile, que resiste, quando o Sludge Bomb seria melhor.

**Hipóteses (não testadas).**
- O Charizard foi montado com Ataque baixo (4 EVs, natureza Timid), então o Earthquake dele é fraco, e o Flamethrower com STAB pode render mais mesmo resistido. Seria preciso medir o dano real.
- No 3v3, contra esses oponentes, as batalhas acabam em 8–11 turnos. O veneno rende pouco antes de alguém desmaiar, e trocar para outro atacante substitui o "plano B" do 1v1.

---

## Marco 3v3-10: duração, Pokémon restantes e espécies difíceis (12/12)

![Duração e restantes](figuras/07_duracao_restantes.png)
![Espécies difíceis](figuras/08_especies_dificeis.png)

**O que vimos.**
- O PPO termina as batalhas em 8–11 turnos, contra 15–28 do time jogando aleatório.
- Contra o heurístico, sobram em média 1,6 Pokémon do agente no fim.
- As espécies mais difíceis contra o heurístico são **Latias** (19–39% de vitória), **Kyogre**, **Gyarados**, **Ninetales**, **Moltres** e **Lugia**. São lendários ou Pokémon com Intimidate ou Drought, o mesmo "teto estrutural" do 1v1 (lacunas, seção 5).
- A Latias junta Levitate, stats altos e Dragão/Psíquico. Ela é a pior para as três configurações, e a identidade não a resolve.

---

## Marco 3v3-11: comparação com o 1v1 (12/12)

![Comparação com o 1v1](figuras/09_comparacao_1v1.png)

| Formato | Oponente | Aleatório com o time | PPO | Ganho |
|---|---|--:|--:|--:|
| 1v1 | aleatório | 75,6 | 91,8 | +16 |
| 1v1 | maior dano | 71,9 | 90,4 | +19 |
| 1v1 | heurístico | 59,2 | 82,8 | +24 |
| 3v3 (C) | aleatório | 78,3 | 97,3 | +19 |
| 3v3 (C) | maior dano | 57,4 | 94,3 | +37 |
| 3v3 (C) | heurístico | 34,4 | 81,5 | +47 |

**O que vimos.** O ganho do RL sobre o jogador aleatório **dobra no 3v3** contra os oponentes melhores. Com 3 Pokémon e trocas, escolher mal custa mais, e escolher bem rende mais. Em compensação, o PPO, que passava a heurística no 1v1, só a alcança no 3v3. A conclusão para a apresentação: **quanto mais rico o jogo, mais o aprendizado importa, e também mais difícil fica superar uma boa heurística com o mesmo orçamento de treino**.

---

## Ponto de decisão (12/12, antes do prazo de 14/12)

O PPO vence com folga o time jogando aleatório (+19 a +47 pontos, ICs sem sobreposição) e empata com a heurística. O experimento sai do status de exploratório. Ficam como extras opcionais, sem compromisso: treinar contra o heurístico (deve testar a hipótese do Marco 3v3-5), 1 milhão de passos e o DQN no 3v3.

Reproduzir tudo:
1. `results/eval/3v3/_execucoes/bateria.sh`
2. `POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python evaluate_3v3.py results/runs/3v3-ppo-* --episodes 1000`, mais `--baseline random maxbp heuristic`
3. `scripts/eval_checkpoints_3v3.py results/runs/3v3-ppo-* --opponents random heuristic --jobs 4`
4. `scripts/analise_3v3.py`
5. `scripts/make_figs_3v3.py`

---

## Marco 3v3-12 (extra): treinar contra o heurístico ganha 2 pontos contra ele e perde 2 contra o aleatório (13/12)

![Treino contra o heurístico](figuras/10_treino_vs_heuristico.png)

**Por que testar.** Um oponente mais difícil deixa mais espaço para o agente crescer. Também é o teste da hipótese do Marco 3v3-5: o agente trocaria pouco porque o oponente de treino (aleatório) não pune quem fica em desvantagem.

**Como chegamos lá.** Repetimos a configuração C (shaped, só tipos, a mesma usada na comparação com o 1v1), mudando só o oponente de treino para o `SimpleHeuristicsPlayer`. Chamamos essa versão de **D**. Foram 3 seeds de 300 mil passos, ~28 mil batalhas por seed e ~12,5 min cada, com a mesma avaliação de antes (1000 batalhas por oponente, seed 42).

| Oponente na avaliação | C · treino vs aleatório | D · treino vs heurístico | Heurística |
|---|--:|--:|--:|
| aleatório | 97,3 (96,3–97,9) | 95,1 (94,4–96,1) | 96,0 |
| maior dano | 94,3 (93,1–95,2) | 94,1 (93,7–94,8) | 94,3 |
| heurístico | 81,5 (80,2–82,2) | **83,5 (81,1–86,1)** | 80,5 |

Os valores entre parênteses são o mínimo e o máximo entre as seeds.

**O que vimos.**
- **Contra o heurístico, D ganha 2 pontos** e é a primeira configuração a ficar acima da heurística na média. A vantagem é pequena: a pior seed de D (81,1%) fica abaixo da melhor de C (82,2%). Somando as 3000 batalhas, a diferença é marginalmente significativa (z ≈ 2, p ≈ 0,04), mas com só 3 seeds isso é **sugestivo, não conclusivo**.
- **Contra o aleatório, D perde 2 pontos**, e isso é consistente: as 3 seeds de D (94–96%) ficam abaixo das 3 de C (96–98%). O agente se especializou no adversário de treino.
- **D fica à frente contra o heurístico em todos os checkpoints: 57% contra 50% com 10 mil, 72% contra 68% com 50 mil, 79% contra 76% com 100 mil. Isso já era esperado, porque D treina contra o oponente em que é medido.

![Trocas contra o heurístico](figuras/11_trocas_vs_heuristico.png)

**A hipótese do Marco 3v3-5 não se confirmou.** Treinar contra o heurístico **não** fez o agente trocar mais em desvantagem: P(troca | desvantagem) foi de 46% em C para 48% em D, contra 86% da heurística. O que mudou foi outra coisa:
- **D troca três vezes mais no geral** (9,1% das decisões, contra 3,2% em C), mas 73% dessas trocas acontecem **sem** desvantagem pela régua (7% das decisões sem desvantagem viram troca, contra 0,7% em C). Além disso, o reserva escolhido é melhor com menos frequência (85% contra 94%). Uma hipótese, não testada: como a heurística é previsível (troca sempre que está em desvantagem), o agente pode estar trocando para responder à troca que o oponente vai fazer. Isso não aparece na régua, que só olha o ativo atual.
- **Duas lacunas do Marco 3v3-9 diminuíram:** o Charizard agora sai em desvantagem (11% das decisões contra 0% em C; a heurística, 14%), e o Venusaur passa a usar Sleep Powder (12% contra 0,6%).
- O Swampert contra Grama ataca mais com Ice Beam (28% contra 9%) e troca um pouco menos (70% contra 74%). As batalhas ficam meio turno mais longas (9,0 contra 8,6 turnos contra o heurístico).
- **O Toxic sumiu de vez** (0,1%), e a Latias ficou ainda mais difícil (14% de vitórias contra 39% em C).

**Conclusão para a apresentação.** O adversário de treino molda o estilo de jogo. Contra o heurístico, o agente fica um pouco melhor contra ele, pior contra o aleatório e usa mais trocas e status. Mas **não copia a regra de troca da heurística**: acha outra forma de vencê-la. Para separar ganho real de especialização, seria preciso treinar contra uma mistura de oponentes ou por mais passos. Fica como trabalho futuro, porque a partir de 15/12 não há treino novo.

Reproduzir:
1. `results/eval/3v3/_execucoes/bateria_vsheur.sh`
2. `POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python evaluate_3v3.py results/runs/3v3-ppo-shaped-noid-vsheur-300k-s{1,2,3}`
3. `scripts/eval_checkpoints_3v3.py <as 3 runs> --steps 10000 20000 30000 50000 70000 100000 150000 200000 250000 300000 --opponents random heuristic --jobs 4 --out results/eval/3v3/checkpoints-vsheur.csv`
4. `scripts/analise_3v3.py --out results/eval/3v3/vsheur`
5. `scripts/make_figs_3v3_vsheur.py`

As figuras 01–09 e o `relatorio-3v3.md` continuam só com A, B e C.

---

## Limitação: dois Pokémon especiais com golpes físicos (14/12)

**O que vimos.** Na Gen 3, a categoria de um golpe vem do **tipo**, e não do golpe: Fogo, Água, Grama, Elétrico, Gelo, Psíquico, Dragão e Sombrio são especiais, e o resto é físico. O Showdown aplica essa regra em `data/mods/gen3/scripts.ts`. Com isso, dois sets do time ficaram mal montados:

| Pokémon | Investimento | Golpe especial | Golpe físico |
|---|---|---|---|
| Charizard | Timid, 252 Atq. Esp., 4 Ataque | Flamethrower, Dragon Claw (Dragão é especial) | **Earthquake, Aerial Ace** |
| Venusaur | Modest, 252 Atq. Esp. | Giga Drain | **Sludge Bomb** (Veneno é físico) |

O Charizard tem metade dos golpes usando um Ataque que não recebeu investimento. Um set coerente para a Gen 3 seria Flamethrower, Dragon Claw, Hidden Power Grass e Fire Blast ou Rest. Os sets das gerações mais novas, como Air Slash, Scorching Sands e Roost, não existem na Gen 3. Além disso, pela regra da Gen 3, Air Slash e Scorching Sands também seriam físicos.

**Como isso aparece nos resultados.** Na [análise de lacunas](lacunas-3v3.md), seção 3, o dano observado mostra que o Earthquake do Charizard rende **menos** que o Flamethrower resistido contra Água (11% contra 18% do HP por turno) e contra Pedra (14% contra 20%). Contra Elétrico, os dois empatam. O PPO aprendeu sozinho a quase não usar os golpes físicos fracos. Era isso que o Marco 3v3-9 chamava de "Charizard de um golpe só". A heurística, que escolhe pelo tipo, continua usando o Earthquake. No Venusaur, o efeito é menor: contra Grama, o Sludge Bomb ainda rende mais que o Giga Drain (29% contra 20%).

**Decisão.** Mantivemos o time. Trocar os sets exigiria refazer o balanceamento (Marco 3v3-1), as 12 runs e todas as avaliações e figuras, e depois de 15/12 não há treino novo. Os resultados continuam válidos **para este time**: o PPO, a heurística e os baselines jogam com os mesmos sets. O que fica limitado é a força do time em si e a leitura de "golpe certo" pela tabela de tipos. Com um Charizard só especial, a escolha de golpe ficaria mais fácil de aprender, e a vantagem da heurística contra Fogo e Dragão provavelmente mudaria.

**Por que importa.** Também é uma lição para a apresentação: o agente se adapta ao time que recebe. Um set mal montado não aparece como "erro do agente", e sim como uma política que evita os golpes ruins. Só a medida do dano real mostrou isso.
