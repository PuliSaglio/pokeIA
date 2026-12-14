# Lacunas do 3v3: onde o PPO ganha e perde da heurística

Análise de 14/12/2026. Não houve treino novo: usei só as avaliações que já existiam. É a versão 3v3 da [análise de lacunas do 1v1](../lacunas.md).

## De onde vêm os dados

- **Políticas comparadas:** as quatro configurações do PPO (A: shaped com identidade, B: sparse com identidade, C: shaped só com tipos, D: C treinada contra o heurístico), com 3 seeds cada, e os três baselines jogando com o mesmo time (aleatório, maior dano, heurística).
- **Batalhas:** cada política enfrentou os **mesmos 1000 times de oponente** (seed 42, conferido no script) contra os três tipos de oponente. São 9.000 batalhas por configuração e 3.000 por baseline. As tabelas abaixo usam o **oponente heurístico**, o único que separa as políticas (Marco 3v3-1), salvo aviso.
- **O que mudou em relação ao 1v1:** o 3v3 tem **registro turno a turno** (`<oponente>-decisoes.csv`): ativo, HP dos dois lados, espécie do oponente e ação. Por isso, aqui dá para medir o **dano observado** de cada golpe: é a queda de HP do mesmo oponente entre dois turnos seguidos. A medida exclui os turnos em que o oponente desmaiou ou trocou, então subestima golpes que nocauteiam. Serve para comparar golpes entre si, não como valor absoluto.
- **"PPO"** sem letra é a média de A, B e C, as três configurações treinadas contra o aleatório.

## Resumo

| # | Achado | O que muda |
|---|---|---|
| 1 | **O empate com a heurística é uma soma que se cancela.** O PPO ganha +1,8 ponto nos times com Levitate e +1,0 no resto, e perde −1,7 nos times com Flash Fire e −0,6 nos outros times de Fogo. | O "empate" do Marco 3v3-3 esconde duas políticas com pontos fortes opostos. |
| 2 | **Flash Fire:** o Charizard usa Flamethrower contra Ninetales, Rapidash, Arcanine, Houndoom e Flareon (75–100% das decisões em A, C e D), com dano observado zero. Nesses 57 times, o PPO vence 48–60% e a heurística, 84%. | É a maior lacuna encontrada, e a memória de imunidade não a cobre. |
| 3 | **"Charizard de um golpe só" estava quase certo.** Medindo o dano real, o Flamethrower rende tanto ou mais que o Earthquake contra Água, Pedra e Elétrico. Quem erra ali é a heurística. | Responde à hipótese do Marco 3v3-9. |
| 4 | **Ninguém no PPO lê a defesa do oponente.** Contra quem tem Defesa maior que Defesa Especial, o Surf rende mais (34% contra 28% do HP por turno). A heurística ajusta 45 pontos, o PPO de 0 a 4, **mesmo com os stats base na observação** (A e B). | Apoia a hipótese do `move_effects` do 1v1. |
| 5 | **Teto estrutural:** 6,7% dos times, que ninguém vence mais de 25% das vezes, respondem por 30% das derrotas do PPO. Cada lendário ou atacante forte no time adversário custa ~20 pontos a todas as políticas. | Mesmo padrão do 1v1. |
| 6 | **O que não transferiu do 1v1:** o Toxic contra o Shedinja e o "Toxic como plano B" sumiram. Synthesis e troca para preservar HP também não foram aprendidas. | O 3v3 resolve esses casos com trocas e Ice Beam, ou não resolve. |

---

## 1. O empate com a heurística é uma soma que se cancela

![Gap PPO vs heurística](figuras/12_gap_ppo_vs_heuristica.png)

Como todos jogaram contra os mesmos 1000 times, dá para comparar time a time. Contra o heurístico, o PPO (A+B+C) vence 80,6% e a heurística, 80,5%. Decompondo a diferença pelo tipo de time adversário (cada time entra no primeiro grupo em que se encaixa):

| Times com… | Times | PPO | D | Heurística | Contribuição PPO | Contribuição D |
|---|--:|--:|--:|--:|--:|--:|
| Fogo com Flash Fire | 57 | 54,8% | 60,8% | 84,2% | **−1,7** | −1,3 |
| Fogo sem Flash Fire | 127 | 76,9% | 81,1% | 81,9% | −0,6 | −0,1 |
| Levitate (sem Fogo) | 117 | 74,5% | 75,5% | 59,0% | **+1,8** | +1,9 |
| Grama (sem os anteriores) | 187 | 88,4% | 90,0% | 90,9% | −0,5 | −0,2 |
| resto | 512 | 82,9% | 86,0% | 80,9% | +1,0 | **+2,6** |
| **total** | 1000 | | | | **+0,1** | **+3,0** |

**O que isso diz.** O PPO e a heurística não são "iguais". Cada um tem um ponto cego que o outro não tem:
- **a heurística** ignora habilidades: usa Earthquake contra Misdreavus, Gengar e Latias (seção 6), e por isso perde 15 pontos nos times com Levitate;
- **o PPO** ignora o Flash Fire (seção 2) e fica um pouco atrás contra Fogo e Grama.

A configuração D (treinada contra o heurístico) ganha quase tudo no grupo "resto" (+2,6), ou seja, nos confrontos comuns. Isso reforça a leitura do Marco 3v3-12: o ganho de D não vem de um caso especial.

**Ressalva:** os grupos menores têm 57 a 127 times. A heurística é uma política só (±6 a ±9 pontos por grupo), e o PPO é a média de 9 runs nos mesmos times. As duas contribuições grandes (Flash Fire e Levitate) ficam bem acima do ruído. As de ±0,5 não.

## 2. Flash Fire: a imunidade que a memória do 3v3 não vê

![Flash Fire](figuras/13_flash_fire.png)

O Flash Fire anula golpes de Fogo e ainda **fortalece os golpes de Fogo de quem o tem**. Cinco espécies do pool podem ter essa habilidade: Ninetales, Rapidash, Arcanine, Houndoom e Flareon. O dano observado do Flamethrower contra elas é **zero** (mediana 0,00 em 1866 decisões). Mesmo assim:

| Charizard diante de um Flash Fire | Flamethrower | Dragon Claw | Earthquake | Troca |
|---|--:|--:|--:|--:|
| A · shaped + identidade | **98%** | 2% | 0% | 0% |
| B · sparse + identidade | 28% | 72% | 0% | 0% |
| C · só tipos | **75%** | 25% | 0% | 0% |
| D · treino vs heurístico | **100%** | 0% | 0% | 0% |
| Heurística | 0% | 0% | **100%** | 0% |

E o erro **se repete**: A usa Flamethrower em 91–100% das 4 primeiras decisões contra o mesmo Flash Fire, e D em 100%. Nos 57 times com Flash Fire, a vitória cai de ~83% para 48% (A), 60% (B), 56% (C) e 61% (D). A heurística sobe para 84%, porque usa o Earthquake, super efetivo contra Fogo (dano observado de 41% do HP por turno).

**Por que acontece.**
- **A memória de imunidade não registra o primeiro acerto.** No Showdown (`data/mods/gen3/abilities.ts`), o primeiro golpe de Fogo contra um Flash Fire gera `-start … ability: Flash Fire`, e só os seguintes geram `-immune`. O `env/move_events_3v3.py` só olha `-immune`. A partir do segundo golpe a memória deveria acender, mas A e D continuam usando o Flamethrower.
- **O bit de identidade não ajuda:** A e B têm o bit "pode ter Flash Fire" na observação. A é a configuração que mais erra, e B a que menos erra. **Hipótese:** o caso é raro no treino (5,7% dos times, e só quando o Charizard está em campo contra eles), então a rede não aprende a usar nem o bit nem a memória. É o mesmo padrão do Levitate no 1v1: uma imunidade invisível no tipo, que só se aprende com exposição suficiente.

**Por que importa.** É a maior lacuna individual do 3v3: sozinha, custa ~1,7 ponto contra o heurístico, quase toda a vantagem que o PPO ganha nos times com Levitate. Ela tem duas correções baratas: tratar `-start … Flash Fire` como imunidade no `move_events_3v3.py` e garantir exposição no treino. As duas exigem treinar de novo, o que fica para depois de 15/12.

## 3. "Charizard de um golpe só" estava quase certo

![Dano observado](figuras/14_dano_observado.png)

O Marco 3v3-9 anotou que o Charizard usa só Flamethrower, mesmo contra Água, Pedra e Elétrico, e deixou como hipótese que o Earthquake dele (Ataque baixo, natureza Timid) talvez fosse fraco. Com o dano observado, a hipótese se confirma:

| Charizard contra… | Flamethrower | Dragon Claw | Earthquake | O PPO usa | A heurística usa |
|---|--:|--:|--:|---|---|
| Água | 18% | **23%** | 11% | Flamethrower 100% | Earthquake 45% |
| Pedra | **20%** | 18% | 14% | Flamethrower 94% | Earthquake 88% |
| Elétrico | 41% | 21% | **44%** | Flamethrower 100% | Earthquake 96% |
| Dragão | 15% | **40%** | 0% (voadores e Levitate) | Dragon Claw 64% | Dragon Claw 100% |

Os valores são o HP do oponente tirado por turno.

- Contra **Água e Pedra**, o Flamethrower com STAB e o Ataque Especial alto rende **mais** que o Earthquake. A heurística, que calcula pelo tipo, escolhe o golpe pior. Contra Elétrico, os dois empatam.
- O PPO erra de verdade em dois casos: **Dragão**, em que D usa Flamethrower em 88% das decisões e perde metade do dano, e **Flash Fire** (seção 2).
- O **Venusaur contra Grama** usa Giga Drain em 65% das decisões, e o Sludge Bomb rende mais (29% contra 20%). A diferença é menor do que a tabela de tipos sugere, porque o Sludge Bomb é físico na Gen 3 e o Venusaur foi montado especial. Além disso, o Giga Drain recupera HP, e a recompensa shaped premia isso. É uma lacuna pequena.

**Por que importa.** "Usar um golpe só" parecia preguiça da rede, mas é quase o ótimo para este set. O PPO aprendeu o que o dano real mostra, e não o que a tabela de tipos sugere. É o segundo exemplo, depois do Shedinja no 1v1, de uma política que vai além da tabela de tipos.

## 4. Ninguém no PPO lê a defesa do oponente

![Leitura da defesa](figuras/15_leitura_defesa.png)

Nos confrontos em que Earthquake e Surf são neutros, o dano observado confirma a regra: contra quem tem **Defesa > Defesa Especial**, o Surf rende mais (34% contra 28% do HP por turno); no caso contrário, o Earthquake rende mais (34% contra 20%).

| Turnos com Earthquake | Def. Esp. maior | Defesa maior | Ajuste |
|---|--:|--:|--:|
| Heurística (vê os stats) | 89% | 44% | **45 pt** |
| A · shaped + identidade (vê stats base) | 88% | 86% | 2 pt |
| B · sparse + identidade (vê stats base) | 84% | 85% | −1 pt |
| C · só tipos | 69% | 69% | 0 pt |
| D · treino vs heurístico | 90% | 86% | 4 pt |

**O que isso diz.**
- **A e B recebem os 6 stats base do oponente e não os usam** para essa escolha. A identidade serviu para o primeiro contato com Levitate (Marco 3v3-8), mas não para isso.
- **No 1v1, as redes ajustavam 13–19 pontos** ([lacunas](../lacunas.md), seção 3), e a hipótese era que vinham do `move_effects`: quanto HP cada golpe tirou da última vez. **O 3v3 não tem esse sinal**, e o ajuste sumiu em todas as configurações. É uma evidência indireta a favor daquela hipótese: os ambientes diferem em outras coisas também, então não é um teste controlado.

**Custo.** É pequeno: ~6 pontos de HP por turno em uma parte dos confrontos neutros. Não aparece como diferença de vitória na seção 1.

## 5. Teto estrutural

![Teto estrutural](figuras/16_teto_estrutural.png)

67 dos 1000 times (6,7%) são vencidos em menos de 25% das vezes **por todas as políticas** (as 12 runs mais a heurística). Eles respondem por **30% das derrotas do PPO**, 34% das de D e 27% das da heurística. Os nomes que mais se repetem são Latias (15 dos 19 times em que aparece), Kyogre (10 de 23), Moltres, Gyarados, Rayquaza, Lugia e Ho-Oh.

| Lendários ou atacantes fortes no time adversário | Times | Aleatório | PPO | D | Heurística |
|---|--:|--:|--:|--:|--:|
| 0 | 660 | 43% | 87,5% | 91,0% | 89,2% |
| 1 | 296 | 18% | 70,0% | 72,3% | 66,6% |
| 2 ou mais | 44 | 11% | 47,5% | 46,2% | 43,2% |

Cada atacante forte custa ~20 pontos a **todas** as políticas (17 a 23). É o mesmo "teto estrutural" do 1v1 (seção 5): o algoritmo pesa pouco quando o time adversário é muito mais forte. Um detalhe: o PPO fica **à frente** da heurística nos times com 1 ou 2 fortes (+3 a +4 pontos) e **atrás** nos times sem nenhum (−1,7). A vantagem do PPO aparece nos confrontos difíceis.

## 6. O que não transferiu do 1v1, e o que ninguém aprendeu

**Golpes sem efeito.** Em ataques contra o heurístico:

| | A | B | C | D | Heurística | Maior dano |
|---|--:|--:|--:|--:|--:|--:|
| Golpe sem efeito | 1,8% | 1,7% | 2,0% | 2,2% | 6,8% | 31,6% |

O PPO erra imunidades 3 vezes menos que a heurística, mas os erros que restam são quase todos Flamethrower contra Flash Fire (seção 2) e Sludge Bomb contra o Registeel (Veneno não afeta Aço). Os da heurística são Earthquake contra Misdreavus, Gengar e Latias (Levitate).

**Shedinja (13 de 1000 times).** No 1v1, as redes descobriram que só o Toxic vence o Wonder Guard ([lacunas](../lacunas.md), seção 1). No 3v3, essa descoberta **não reaparece**: o PPO usa Toxic em 0–14% das decisões contra o Shedinja e gasta 38–68% delas em golpes sem efeito (a configuração A é a pior, com Ice Beam). A saída "certa" no 3v3 seria o Charizard (Flamethrower e Aerial Ace são super efetivos), mas o PPO troca em só 8–22% dessas decisões. O impacto na vitória é pequeno, porque o Shedinja quase não causa dano. **Ressalva:** são 39 batalhas por configuração.

**Toxic como plano B.** Contra Gyarados, Pelipper, Mantine e Ludicolo, em que Earthquake e Surf são resistidos, o Swampert do PPO usa **Ice Beam** (49–75%) e troca para o Venusaur (7–17%). O Toxic cai de ~38% no 1v1 para 0–11%. A heurística faz o mesmo (Ice Beam 89%). Com reservas disponíveis, o "plano B" do 1v1 deixou de ser necessário.

**Preservar HP.** Nenhuma política aprendeu a poupar um Pokémon ferido:
- a taxa de troca em desvantagem **não sobe** com o HP baixo (A: 24% com menos de 25% de HP, 38% com mais de 75%; a heurística vai de 71% a 89%);
- o Venusaur usa Synthesis em 0,2–0,6% das decisões (2,7% em D) e Sleep Powder em 0,3–1,3% (9,3% em D).

**Hipótese:** o oponente de treino aleatório raramente pune quem fica, então guardar um Pokémon para depois não compensa. D, treinado contra o heurístico, usa um pouco mais esses recursos (Marco 3v3-12).

---

## Limitações

- **O dano observado é aproximado:** exclui turnos com nocaute ou troca e mistura sets diferentes da mesma espécie. Serve para ordenar golpes, não para valores exatos.
- **Habilidade do set:** o log não diz a habilidade real do oponente. Contei como Flash Fire toda espécie que pode tê-la. O dano mediano zero indica que quase todos os sets do pool têm a habilidade.
- **A heurística é uma política só** (1000 batalhas), e o PPO é a média de 9 runs. As diferenças por grupo de até ~5 pontos podem ser ruído.
- **Sets do time:** o Charizard (especial) tem Earthquake e Aerial Ace, que são físicos na Gen 3, e o Venusaur (especial) tem Sludge Bomb, também físico. As conclusões da seção 3 valem para esses sets. Veja a limitação registrada no [diário](diario-3v3.md).
- **"Forte"** (seção 5) é uma lista manual de lendários e atacantes de stats altos, que está no script.

## Próximos passos possíveis

**Sem treinar de novo:**
1. Gravar uma demo com o Ninetales ou o Arcanine abrindo (`scripts/demo_3v3.py … --lider ninetales`), com o PPO A contra a heurística. É o contraste mais visual do 3v3.
2. Na apresentação, trocar "o PPO empata com a heurística" por "**empata no total, mas por caminhos opostos**" (seção 1).

**Com treino (depois do prazo):**
1. Registrar `-start … ability: Flash Fire` como imunidade no `env/move_events_3v3.py`.
2. Expor o `move_effects` no 3v3, o que testaria diretamente a seção 4 e a hipótese do 1v1.

## Reproduzir

```
.venv/bin/python scripts/make_figs_lacunas_3v3.py
```

O script imprime todas as tabelas deste documento (seções 1 a 9 da saída) e gera as figuras 12 a 16 em `report/3v3/figuras/`.
