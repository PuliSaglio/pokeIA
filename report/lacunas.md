# Além do Levitate: o que os agentes aprenderam nos outros 95% das batalhas

Análise de 12/12/2026. Não houve treino novo: usei só as avaliações que já existiam.

## De onde vêm os dados

- **Políticas comparadas:** os três algoritmos na configuração final (recompensa shaped, 300 mil passos, sinal de imunidade, 3 seeds cada) e os três baselines (aleatório, maior dano, heurística).
- **Batalhas:** cada política enfrentou os **mesmos 1000 sets de oponente**, na mesma ordem, contra os três tipos de oponente (aleatório, maior dano, heurístico). São 9.000 batalhas por algoritmo de RL e 3.000 por baseline. A amostra extra só contra o Chimecho ficou de fora.
- **O que cada batalha registra:** espécie do oponente, vitória, número de turnos e quantas vezes cada golpe foi usado. **Não há registro turno a turno** (HP, status, ordem dos golpes). Por isso, algumas explicações abaixo ficam marcadas como hipótese.
- **Classificação dos confrontos:** a partir da tabela de tipos da Gen 3, contando Levitate e Wonder Guard.

O grupo Levitate é **cerca de 5% das batalhas**. Esta análise olha para o resto.

## Resumo

| # | Achado | Diferença entre algoritmos |
|---|---|---|
| 1 | **Shedinja:** o RL descobriu que só o Toxic o derrota. Os baselines vencem 11%, o RL vence 89–100%. | Os três descobriram. |
| 2 | **Toxic como plano B:** quando nenhum ataque é bom, as redes passam a usar Toxic em ~38% dos turnos. | Só as redes. A tabela usa 3%. |
| 3 | **Confrontos neutros:** a tabela fica indecisa entre Earthquake, Surf e Ice Beam, e as batalhas duram 23% mais. | É o principal defeito da tabela. |
| 4 | **De onde vem a vantagem das redes sobre a tabela (2,2 pontos):** 1,5 ponto vem dos confrontos neutros. O grupo imune a Earthquake responde por só 0,3. | Muda a história do Marco 9. |
| 5 | **Teto estrutural:** 11 espécies que ninguém vence mais de 50% das vezes são 5,7% das batalhas, mas **35% das derrotas** das redes. | Nenhum algoritmo resolve. |
| 6 | **PPO e DQN:** mesma taxa de vitória (88,4%), mas jogam diferente. | Há mais de uma política quase ótima. |

---

## 1. Shedinja: o RL descobriu a única saída

![Shedinja](figuras/13_shedinja_toxic.png)

A habilidade do Shedinja (Wonder Guard) bloqueia todo golpe que não seja super efetivo, e nenhum ataque do Swampert é super efetivo contra ele. **Só o Toxic causa dano.** A heurística e o "maior dano" ficam presos atacando: vencem 11%, e as batalhas se arrastam por 11 a 12 turnos. Os três algoritmos de RL usam Toxic em 65–80% dos turnos e vencem em 89–100% das vezes, em cerca de 2,5 turnos.

**Por que isso importa:** é uma estratégia que **não vem da tabela de tipos**, e nenhuma heurística baseada em tipo a encontraria. É o melhor exemplo do projeto de algo que o agente descobriu sozinho e que vai além de "escolher o golpe super efetivo". Isso só é possível porque a combinação Inseto/Fantasma é única no pool, então o agente reconhece o Shedinja pelo tipo (veja o Marco 7g).

**Ressalva:** o Shedinja aparece em só 3 de cada 1000 batalhas. São 27 batalhas por algoritmo de RL e 9 por baseline, mas a diferença entre 11% e mais de 89% fica bem acima do ruído.

## 2. Toxic como plano B: as redes generalizaram, a tabela não

![Toxic por confronto](figuras/14_toxic_por_confronto.png)

Separei os confrontos pelo **melhor ataque disponível**, contando que Earthquake e Surf têm STAB e Ice Beam não:

| Melhor ataque | Espécies | Q-Learning | DQN | PPO | Vitória Q / DQN / PPO |
|---|---|---|---|---|---|
| nenhum (Shedinja) | 1 | 65% | 75% | 80% | 96% / 89% / 100% |
| só resistidos, ou Ice Beam neutro | 4 (Gyarados, Pelipper, Mantine, Ludicolo) | **3%** | **39%** | **38%** | **41% / 56% / 50%** |
| neutro | 108 | 2% | 3% | 6% | — |
| super efetivo (2× ou 4×) | 105 | 4% | 3% | 3% | — |

As redes aprenderam uma regra que dá para dizer em uma frase: **"se nenhum ataque é bom, envenene"**. O uso de Toxic sobe exatamente quando os ataques perdem força, e o mesmo padrão aparece em espécies de fora desses 4 grupos: Delibird (Gelo/Voador) ~43%, Articuno ~30%, e o Kingdra (Água/Dragão), em que o PPO usa Toxic 36%. A tabela aprendeu isso **só no caso extremo**, em que o Toxic é a única opção.

A tabela também erra para o outro lado. Ela usa Toxic em 37–53% dos turnos contra Regirock, Sudowoodo, Nosepass (Pedra pura), Houndoom e Qwilfish, que levam dano **2×** de Earthquake ou de Surf. As redes usam 0% nesses casos.

**Hipótese (não testada):** o Toxic dá retorno devagar, só depois de vários turnos. Nas redes, o crítico ou a rede Q generaliza entre situações parecidas ("ataques fracos"). A tabela precisa aprender esse valor atrasado separadamente em cada célula, e várias células misturam oponentes diferentes. A célula "Pedra pura", por exemplo, junta o Regirock, que é praticamente imbatível, com Pedras frágeis.

**Ressalva:** o grupo "só resistidos" tem 135 batalhas por algoritmo, então a margem é de cerca de ±8 pontos. A diferença no uso de Toxic (3% contra 38%) é robusta. A diferença na vitória vai na mesma direção, mas é menos certa.

## 3. Confrontos neutros: a tabela fica indecisa, e as redes leem a defesa do oponente

![Confrontos neutros](figuras/15_confrontos_neutros.png)

Contra 69 espécies em que **Earthquake e Surf são neutros**, o certo em geral é Earthquake: tem mais poder (100 contra 95) e usa o Ataque do Swampert, que é maior que o Ataque Especial.

- **Heurística, DQN e PPO** usam Earthquake em 70–84% dos turnos e vencem 89%, em ~3,1 turnos.
- **A tabela** divide quase igualmente entre Earthquake (44%) e Surf (40%), e ainda gasta 14% com Ice Beam, que é neutro e sem STAB. Ela vence **85%** e leva **3,8 turnos**. A batalha mais longa dá ao oponente mais turnos para atacar.

Isso aparece também no Normal puro (Snorlax, Blissey, Slaking, Tauros…): a tabela usa Surf em 51% dos turnos e vence 80%, contra 87% das redes e da heurística.

**Leitura da defesa.** Earthquake é físico e Surf é especial, então contra quem tem a Defesa maior que a Defesa Especial vale preferir Surf. O gráfico da direita mostra quem faz isso:

| Turnos com Earthquake | Defesa física maior | Defesa especial maior | Diferença |
|---|---|---|---|
| Heurística (vê os stats) | 48% | 93% | **45 pt** |
| PPO | 69% | 82% | 13 pt |
| DQN | 55% | 74% | 19 pt |
| Q-Learning | 42% | 44% | 2 pt |

A heurística calcula o dano com os stats. As redes **não veem os stats nem a espécie**, mas mesmo assim ajustam na direção certa. **Hipótese:** a observação delas inclui, para cada golpe, quanto HP ele tirou na última vez em que foi usado (`move_effects`). Elas podem estar comparando "o Earthquake tirou pouco, então troco para Surf" dentro da própria batalha. A tabela não tem essa informação e não ajusta nada. Para testar, seria preciso registrar os golpes turno a turno (primeiro golpe contra os seguintes).

## 4. De onde vem a vantagem das redes sobre a tabela

![Gap redes vs tabela](figuras/16_gap_redes_vs_tabela.png)

As redes vencem 88,4% e a tabela, 86,1%: **2,2 pontos** a favor das redes. Decompondo pelo tipo de confronto:

| Confronto | Batalhas em 1000 | Contribuição para os 2,2 pontos |
|---|---|---|
| neutro (sem golpe 2×, Earthquake acerta) | 471 | **+1,52** |
| imune a Earthquake (Voador e Levitate) | 200 | +0,33 |
| tem golpe 2× ou mais | 322 | +0,29 |
| outros (Shedinja e casos em que tudo é resistido) | 7 | +0,10 |

**Dois terços da vantagem das redes vêm dos confrontos comuns**, em que a tabela não decide bem entre dois golpes parecidos (seção 3). O Levitate, que domina o diário, explica pouco dessa diferença. O Marco 9 atribuiu os 2–3 pontos a "PP, status, boosts e HP mais fino". Esta análise localiza onde eles aparecem: **na escolha entre golpes neutros**.

## 5. Teto estrutural: as derrotas se concentram em poucas espécies

![Espécies imbatíveis](figuras/17_especies_imbativeis.png)

Onze espécies não são vencidas em mais de 50% das vezes por **nenhuma** política, incluindo a heurística: Tauros, Latias, Slaking, Metagross, Muk, Tangela, Kyogre, Gyarados, Ludicolo, Regirock e Meganium. Elas são **5,7% das batalhas e 35% das derrotas** do PPO e do DQN.

São de dois tipos:
- **Atacantes muito fortes:** Slaking, Tauros, Kyogre, Latias, Metagross, Gyarados (com Dragon Dance), Regirock.
- **Grama, com 4× de dano no Swampert:** Meganium, Tangela, Ludicolo.

Nesses casos, o algoritmo pouco importa. O PPO e o DQN ganham alguns pontos em Ludicolo, Tangela e Latias (Toxic, seção 2), mas nenhum passa de 50%. Isso combina com o Marco 7f: as derrotas restantes não vêm de estratégia errada, e sim de confrontos desfavoráveis somados ao azar.

## 6. Mapa por tipo

![Vitória por tipo](figuras/18_vitoria_por_tipo_algoritmos.png)

- **Grama é o teto para todos, com ~70%.** A heurística (68%) já usa o golpe certo (Ice Beam, 67% dos turnos). O RL usa ainda mais (74–78%) e não ganha nada com isso. O limite é o confronto em si.
- **Fantasma é onde o RL mais ganha da heurística** (92–96% contra 65%): é o Shedinja somado aos Fantasmas com Levitate (Gengar, Misdreavus).
- **Psíquico** (82–87% contra 76%): Levitate e o Lugia (redes com 76%, heurística com 43%).
- **Lutador e Normal** são os únicos tipos em que a tabela fica claramente abaixo da heurística (81% contra 88%, e 83% contra 89%). É a indecisão da seção 3.

## 7. PPO e DQN: mesmo resultado, políticas diferentes

As duas redes empatam (88,4%), mas não jogam igual:

| | PPO | DQN |
|---|---|---|
| Uso geral de Earthquake / Surf / Ice Beam / Toxic | 56 / 20 / 18 / 6% | 53 / 27 / 17 / 4% |
| Toxic contra Kingdra / Moltres | 36% / 28% | 3% / 0% |
| Ajuste pela defesa (seção 3) | 13 pt | 19 pt |
| Duração média das vitórias | 2,64 turnos | 2,68 turnos |

O PPO usa Toxic com mais frequência. O DQN usa mais Surf e ajusta um pouco mais pela defesa do oponente. Como chegam ao mesmo resultado, **há mais de uma política perto do ótimo** neste 1v1, e cada algoritmo encontrou uma. Para a apresentação, isso responde "por que não escolher um vencedor": o resultado empata, mas o comportamento é diferente.

**Bônus, velocidade:** as redes vencem em média em 2,7 turnos, contra 2,85 da heurística e 3,0 da tabela. Quando perdem, também perdem rápido (2,9 turnos, contra 3,8 da heurística), o que é coerente com derrotas para atacantes fortes (seção 5), e não com batalhas mal conduzidas.

---

## Limitações

- **Sem registro turno a turno:** "ajuste pela defesa" e "Toxic como plano B" estão medidos no agregado da batalha. A causa proposta (o sinal `move_effects`, ou o retorno atrasado do Toxic) é hipótese.
- **Amostras pequenas por espécie:** de 18 a 72 batalhas por algoritmo. Diferenças por espécie abaixo de ~15 pontos podem ser ruído. As conclusões principais (seções 1 a 4) se apoiam em grupos maiores ou em diferenças grandes.
- **Classificação dos confrontos:** usa só a tabela de tipos com Levitate e Wonder Guard, sem considerar os golpes ou o item do oponente.

## Próximos passos possíveis (sem treinar de novo)

1. Registrar os golpes turno a turno no `evaluate.py` e reavaliar os 9 modelos. Isso testa as hipóteses das seções 2 e 3, por exemplo: "o PPO troca para Surf depois de um Earthquake fraco?".
2. Gravar uma demo do Shedinja: heurística (presa por 11 turnos) contra o PPO (Toxic). É o achado mais visual fora do Levitate.

## Reproduzir

```
.venv/bin/python scripts/make_figs_lacunas.py
```

O script imprime todas as tabelas deste documento e gera as figuras 13 a 18 em `report/figuras/`.
