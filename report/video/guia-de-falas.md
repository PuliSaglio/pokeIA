# Guia de falas

Texto de apoio para a narração, bloco a bloco, com os mesmos números do [roteiro](roteiro.md). Não precisa ler palavra por palavra: os trechos em **negrito** são o que não pode faltar, e os números estão conferidos com o relatório. Entre colchetes, o que deve estar na tela.

Tempo estimado a ~150 palavras por minuto. O trabalho vai até o bloco 6 (~8min35s). O bônus, eu contra o bot, vem depois e fica fora dos 10 minutos.

---

## 1. Contexto e ideia (0:00 – 0:45)

[Título → batalha rodando no navegador]

> Neste trabalho eu quis responder uma pergunta simples: será que **um agente de aprendizado por reforço consegue aprender a jogar batalhas Pokémon sozinho, só jogando, sem ninguém explicar as regras para ele?**
>
> Escolhi a terceira geração, a do Ruby, Sapphire. Nessa geração a gente escolhe o famoso inicial entre **Treecko** (Grama), **Torchic** (Fogo) ou **Mudkip** (Água). Escolhi o Mudkip, ou melhor, a evolução final dele, o Swampert, que é bem versátil. O agente joga com um Swampert contra um oponente sorteado entre mais de 2.200 sets de 226 espécies. E a parte interessante não é só saber se ele ganha: é **o que** ele aprende. Ninguém deu a tabela de tipos para ele. Ele não sabe que Gelo é forte contra Dragão nem que golpe de Terra não pega em quem voa. Tudo isso ele teria que descobrir pela recompensa.

## 2. Showdown e o nosso código (0:45 – 1:45)

[Showdown local no navegador]

> Como eu tinha tempo limitado para a entrega deste projeto para a faculdade e a fim de não ter que reimplementar as regras do jogo, usei o **Pokémon Showdown**, um simulador de código aberto que a comunidade competitiva usa, rodando na minha máquina. Ele já tem toda a mecânica da terceira geração: dano, tipos, habilidades, críticos.

[Terminal / tabela do ambiente]

> Do lado do Python, utilizamos a biblioteca **poke-env** que conecta no servidor e controla os dois jogadores. Em cima dela escrevi um ambiente Gymnasium. A cada turno, ele monta a **observação**: tipos do oponente, HP e status dos dois lados, o PP dos meus golpes e uma memória do dano de cada golpe.   
> O agente devolve uma de **quatro ações**, os golpes do Swampert: Earthquake, Surf, Ice Beam e Toxic.  
>  A recompensa é **+1 na vitória e −1 na derrota**, com um bônus opcional pela diferença de HP.
>
> Um detalhe: com os oponentes nos níveis originais, qualquer política vencia quase tudo. Para que seja mais justo e para sobrar espaço para medir aprendizado coloquei **todo mundo no nível 100**.

## 3. Os três algoritmos (1:45 – 2:50)

[Slide com 3 colunas]

> Treinei três algoritmos, um de cada família que vimos.
>
> O **Q-Learning tabular**: este algoritmo guarda o valor de cada ação em cada estado numa tabela. O estado tem que ser discreto, então escolhi à mão cinco informações: os tipos do oponente, o HP dos dois lados em faixas e se o Earthquake já falhou.
>
> O **DQN** (Deep Q-Network): troca a tabela por uma **rede neural**, que recebe a observação inteira, e reaprende várias vezes com jogadas guardadas num **replay buffer** que basicamente guarda as experiências do agente no formato `(estado, ação, recompensa, próximo_estado, done)`. 
>
> O **PPO (Proximal Policy Optimization)**, ou Otimização de Política Proximal é diferente: em vez de escolher o golpe pelo maior valor, como o DQN, a rede aprende **direto a probabilidade de escolher cada golpe**, e atualiza essa política com passos pequenos e controlados.
>
> São **três níveis de sofisticação**, e eu queria ver se o mais sofisticado faz diferença num problema desse tamanho. Todos treinaram com **3 seeds** e foram avaliados nas **mesmas 1.000 batalhas** contra três oponentes: um aleatório, um que usa sempre o golpe mais forte e uma heurística que conhece a tabela de tipos.

## 4a. Resultados: PPO (2:50 – 4:30)

[Fig. 03, depois vídeos Skarmory e Latios]

> Começando pelo PPO. A primeira coisa que ele aprendeu foi a tabela de tipos. Ele **nunca usa Earthquake contra Pokémon voador**, e ninguém disse isso a ele.
>
> E ele foi além da heurística. O Latios tem a habilidade **Levitate**, que deixa imune a golpes de Terra. A heurística olha só o tipo, acha que o Earthquake funciona e fica usando um golpe que não faz nada. [vídeo da heurística] O PPO aprendeu a evitar isso: contra esse grupo, ele vence **80%**, já a heurística **36%**.

[Vídeo Chimecho (falha)]

> Mas nem tudo são flores e aqui apareceu uma falha muito interessante. O Chimecho também tem Levitate, só que para o agente ele é igual ao Alakazam: os dois são Psíquicos e lembre-se que ele não vê qual é o Pokémon e sim o seu tipo. Nosso Swampert usa Earthquake contra o Chimecho, **a memória mostra que não fez dano, e ele repete mesmo assim**.

[Fig. 07]

> Para tentar resolver esse problema testei três hipóteses, mudando uma coisa de cada vez: treinar mais, colocar mais Levitate no treino e dar um **sinal limpo de imunidade**, lido da mensagem "não afeta" do jogo. Só o sinal limpo resolveu: **zero repetições**. [vídeo Chimecho corrigido] Ele testa uma vez, vê que não afeta e troca de golpe. A memória antiga tinha ruído demais, porque "o HP não caiu" também acontece quando o oponente se cura por exemplo.

[Fig. 08 + vídeo Alakazam]

> Além disso aconteceu algo muito engraçado. Colocar mais Levitate no treino criou uma **superstição,** nosso agente ficou com medo de errar de novo. Basicamente ele aprendeu: "Psíquico, então não use Earthquake", e passou a evitar o golpe contra o Alakazam, que leva dano normal. A vitória contra esses Psíquicos caiu de 90% para 73%. Chamamos isso de uma correlação espúria, criada pela distribuição do treino.

## 4b. Resultados: DQN (4:30 – 5:20)

[Fig. 09]

> O DQN **empatou com o PPO**: 91% contra o oponente aleatório e 83% contra o heurístico. Mas teve uma surpresa: **sem o sinal limpo, ele aprendeu a usar a memória ruidosa**. Contra o Chimecho, o PPO repetia o Earthquake em 43% das vezes, e o DQN em só **2%**. A minha hipótese é o replay buffer: um caso raro fica guardado e é revisto muitas vezes.

[R1: curva de recompensa]

> E um alerta: a curva de treino do DQN que vocês estão vendo na tela parece muito mais lenta. Mas na verdade o que ela mostra é a **exploração aleatória diminuindo**, e não o agente aprendendo. Avaliando sem exploração, ele já estava bom muito antes.

[Vídeo da derrota contra o Chimecho, rápido]

> Pokémon tem muita aleatoriedade: crítico, golpe que erra… Aqui o agente faz tudo certo e perde no azar. É o tipo de derrota que nenhum treino resolve.

## 4c. Resultados: Q-Learning (5:20 – 6:10)

[Fig. 11]

> E a tabela? Com só umas **900 linhas**, o Q-Learning chega a **89%** contra o oponente aleatório, empatando com a heurística. E avaliando sem exploração, **os três algoritmos já passam de 85% com só 10 mil passos**.

[Fig. 12]

> As redes ficam 2 a 3 pontos acima, principalmente porque a tabela fica indecisa entre golpes parecidos. E treinar a tabela por mais tempo até **piorou** o resultado.

[Fig. 13 + vídeo Shedinja]

> Este é um dos meus achados favoritos, que os três algoritmos descobriram: o **Shedinja** só toma dano de golpes super efetivos, e nenhum ataque do Swampert é. **O único jeito de vencer é o Toxic.** A heurística fica presa atacando e vence 11%. Os três agentes usam Toxic e vencem de **89 a 100%**. Isso é algo que não está na tabela de tipos e portanto a heurística falha.

## 5. Experimento estendido: 3v3 (6:10 – 8:10)

[Tabela de times]

> Como o 1v1 ficou fácil para os três, sobrou um tempo e eu quis ver o próximo passo: um **3v3**, em que o agente também decide **quando trocar de Pokémon**. Pelo tempo limitado usei só o PPO, com o time Swampert, Charizard e Venusaur.
>
> A escolha do time foi bem pensada. Com um time muito forte, simplesmente **jogar ao acaso já vencia 86%** do oponente aleatório, e não daria margem para ver aprendizado nenhum. Com esse trio, jogar ao acaso vence só **34% contra o oponente heurístico**.

[Fig. 3v3-01]

> O PPO venceu o mesmo time jogando ao acaso por **47 pontos** contra o heurístico, e **empatou com a heurística**: 81% contra 80,5%.

[Vídeo do Sceptile]

> Ele aprendeu a trocar na hora certa. Aqui o Sceptile, de Grama, abre a batalha, e o Swampert toma dano 4x contra Grama. **No primeiro turno, o agente percebe e troca para o Charizard.** Curiosamente, algumas seeds preferem ficar e usar Ice Beam, que é super efetivo. São duas estratégias diferentes com vitória parecida.

[Fig. 3v3-12]

> Mas esse empate esconde uma coisa interessante. Comparando batalha a batalha, o PPO **ganha 15 pontos** nos times com Levitate, porque a heurística ignora habilidades, e **perde 29 pontos** nos times com Flash Fire! \[vídeo Flash Fire do PPO, depois o da heurística\] Veja o comportamento do Charizard: ele insiste no lança-chamas contra um Ninetales imune a Fogo, turno após turno. Já a heurística, no mesmo confronto, vai de Earthquake. A mensagem do jogo nesse caso é outra, e o meu sinal de imunidade não a reconhecia. Aqui podemos tirar a mesma lição do 1v1: **o agente só aprende o que consegue observar.**

[Fig. 3v3-09]

> Comparando com o resultado do 1v1: o ganho sobre jogar ao acaso **dobrou**, de 24 para 47 pontos contra o heurístico, porque com trocas escolher mal custa mais e escolher bem rende mais.

[Fig. 3v3-10]

> E treinando contra a própria heurística, ele chegou a **83,5%**, a primeira vez acima dela.

## 6. Encerramento (8:10 – 8:35)

[Link do repositório e do relatório]

> Para resumir: os três algoritmos aprenderam a jogar o jogo sem receber as regras, e o que mais pesou não foi necessariamente o algoritmo, e sim **o que o agente consegue observar**. O código, os dados e o relatório completo estão no link na descrição.
>
> Até aqui chegou a parte um pouco mais técnica. Obrigado pela atenção! E para quem quiser ficar, tem um bônus: eu vou jogar contra o meu próprio bot (spoiler: não foi bem como eu esperava).

**— Fim do trabalho (8:35). Daqui para baixo é bônus, fora dos 10 minutos. —**

## Bônus: eu contra o bot (8:35 em diante, fora do trabalho)

[Tela do Teambuilder, antes da primeira partida]

> Agora é só por diversão para experimentar como ela se porta contra um humano. Primeiro para que a batalha seja justa: **eu não escolho o meu time**, ele é sorteado do mesmo pool que o bot enfrentou no treino, e vale o primeiro sorteio. O bot é o melhor modelo de cada formato. Uma vantagem minha: eu sei qual Pokémon estou enfrentando, e o bot do 1v1 só vê os tipos. Lembrando que eu não jogo Pokémon faz muito tempo e meu foco nunca foi PvP, então nem sei o que a maioria dos golpes fazem direito. Vocês vão notar que na gravação eu fico lendo os golpes para saber o que fazem.

[Partidas; comentar os momentos de decisão. Frases curtas de apoio:]

- "Ele foi direto no golpe super efetivo."
- "Olha a troca: ele viu que estava em desvantagem."
- "Toxic aqui. Ele não tem ataque bom contra mim, então vai no veneno."
- "Errou: esse golpe não afeta. Vamos ver se ele repete." (e depois: "não repetiu.")
- "Essa eu perdi no azar / ele perdeu no azar: crítico."

[Placar das partidas justas]

> Não ganhei nenhuma no 1v1 e nem no 3v3. Ele treinou só contra bots, nunca tinha visto um humano, e mesmo assim me amassou. Parte disso é que o time dele é fixo e ele jogou dezenas de milhares de batalhas com ele, enquanto eu peguei times sorteados que nunca tinha usado.

[Antes da revanche, mostrando o time escolhido]

> Então eu pedi revanche, mas agora **escolhendo um time para explorar as fraquezas que achei nos experimentos**: tem até um Arcanine com Flash Fire, a habilidade que o bot não sabe reconhecer. Isso já não é o teste justo de antes. Melhor de 3.

[Depois da revanche]

> Perdi a primeira tentando prever uma troca dele, ganhei a segunda por pouco e amassei na terceira. E tem um detalhe: **o bot não aprende durante a partida**. Ele jogou as três exatamente com a mesma política. Quem aprendeu fui eu.

---

## Se precisar cortar tempo

Em ordem, o que dá para tirar sem perder a história:

1. A frase do DQN sobre a derrota no azar (bloco 4b).
2. A comparação 1v1 × 3v3 (bloco 5).
3. O treino contra a heurística (último parágrafo do bloco 5).
4. As seeds que preferem Ice Beam (bloco 5).

## Números de bolso (para responder perguntas ou improvisar)


| O quê                                     | Valor                                                                           |
| ----------------------------------------- | ------------------------------------------------------------------------------- |
| Pool de oponentes                         | 2.243 sets, 226 espécies, todos no nível 100                                    |
| 1v1, vitória contra o oponente aleatório  | PPO 91,8% · DQN 91,0% · Q-Learning 88,8% · heurística 88,4% · aleatório 75,6%   |
| 1v1, vitória contra o oponente heurístico | PPO 82,8% · DQN 83,1% · Q-Learning 81,0% · heurística 81,1%                     |
| Levitate, contra o oponente heurístico    | RL 80–82% · heurística 36%                                                      |
| Shedinja                                  | baselines 11% · RL 89–100%                                                      |
| Checkpoints com 10 mil passos             | 85–89% para os três                                                             |
| 3v3, contra o oponente heurístico         | PPO 81,0% (A) · 83,5% (D) · heurística 80,5% · time jogando ao acaso 34,4%      |
| Treinos                                   | 48 execuções, 3 seeds cada configuração, 300 mil passos (1 milhão nas ablações) |
