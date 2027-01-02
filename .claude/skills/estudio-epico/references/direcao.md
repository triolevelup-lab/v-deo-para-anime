# Direção: escrever `filme.py`

Sumário: 1 Tempo · 2 Espaço · 3 Atuar · 4 Lutar · 5 Destruir · 6 Efeitos · 7 Câmeras e planos · 8 Ritmo · 9 Música, som e letras · 10 Receitas · 11 Armadilhas · 12 Cenário com cara de anime

## 1. Tempo
Cada **cena** é um mundo contínuo, com o seu relógio em segundos começando em 0. Você marca *quando as coisas acontecem no mundo* e depois escolhe *de onde se vê*. Câmera lenta e congelada só mudam o filme, nunca a marcação.

Nunca escreva tempo solto. Encadeie a partir das falas, porque o áudio real muda tudo:
```python
t = c.conversa([(kai, V[0]), (lia, V[1])], t=.4)   # devolve quando acabou de falar
b = t + .6                                          # o golpe vem .6 s depois da fala
V[0].dur                                            # duração da fala
V[1].em("agora")                                    # segundo em que a palavra é dita, dentro da fala
```
Quase todo método devolve o instante em que termina: `chega = kai.anda((4, 0), t)`.

## 2. Espaço
Metros. Z é altura. O chão fica em z=0. Rua corre no eixo X; prédios ficam em Y positivo (norte). O sol vem do sul: **câmera no sul olhando para o norte vê tudo iluminado de frente**. Pessoa tem 1,75 m. Distância de luta: 1 m. De conversa: 1,4 m.
`c.ator(FICHA, (x, y), olha=(x2, y2), base="parado")` põe alguém na cena olhando para um ponto.

## 3. Atuar
| Quero | Escreva |
|---|---|
| falar | `c.fala(a, V[i], t, olha=b, gesto="explica", rosto="feliz")` ou `c.conversa([...], t, pausa)` |
| andar, correr | `a.anda((x, y), t, jeito="andar")`: andar, confiante, triste, cansado, furtivo, pesado, trote, correr, disparada, ninja, recuar, legal, timido, apressado, machucado, crianca, idoso, zumbi, calmo |
| olhar, virar o corpo | `a.olha(alvo, t)` · `a.vira(alvo, t)` |
| emoção | `a.rosto("susto", t)` |
| gesto de braço | `a.gesto("aponta", t, dur)` (serve andando) |
| pose de corpo todo | `a.posa("poder", t, dur)` · jeito de ficar: `a.base("luta", t)` |
| movimento inteiro de gente de verdade | `a.faz("mortal_mao", t)`: dança, mortal, rolamento, kata, esquiva... (lista no catálogo) · `vel=1.3` mais rápido · `esq=True` espelhado · `exagero=1.3` mais largo · `de=.4, ate=1.8` só um trecho · `partes=` só parte do corpo |
| mãos de quem conversa | `a.fala_mao(t, dur, k)`: k de 0 (calmo) a 5 (bravo); `c.fala(..., gesto="explica")` já usa |
| pular, mortal | `a.pula((x, y), t, altura=2)` · mortal para trás `giro=-1`, para a frente `giro=1` · z no destino para subir num telhado: `(x, y, 9)` |
| voar | `a.voa((x, y, z), t, vel=14)` ou lista de pontos para curva |
| sumir e surgir | `a.materializa(t)`, `a.desfaz(t)`, `a.teleporta((x, y), t)`, `a.some(t)`, `a.aparece(t)` |
| energia no corpo | `a.aura(t0, t1, "#ffb52e", forca=1)` · `a.carrega(t, dur, cor)` |
| segurar arma | `c.espada(a, t0=2.0)` · `modelo="espadao_trovao"` · `c, c2, luz` trocam as cores · `brilho=1` acende · qualquer objeto: `a.leva(malha, "D")`, ou preso num osso: `a.leva(malha, "peito")` |
| pilotar | `m = c.veiculo("moto_raio", [(0, (-20, 0)), (3, (0, 0))], empina=[(25, .5, 1.3)])` e `a.monta(m, 0, 2.4)`: a roda gira, a moto deita na curva, a mão fica no guidão |

Andar, guarda, respiração, troca de peso, gesto de conversa e golpe já saem da captura de movimento; piscada, cabelo e pano também são automáticos. `a.real = False` volta ao boneco antigo, só por poses desenhadas. O seu trabalho é a intenção: em cada fala decida **para onde olha, o que a mão faz e quando a cara muda**. Quem escuta também.

## 4. Lutar
`a.golpe(nome, alvo, t, forca, esq=False, reage="auto")`: **t é o instante do contato**. O preparo, a aproximação, a reação do outro, a luz, o pó, o som, a tremida e o micro congelamento saem sozinhos.
- Mão: direto, jab, cruzado, gancho, gancho_baixo, uppercut, mergulho, direto_longo, martelo. Perna: chute_alto, chute_frontal, chute_lateral, chute_baixo, joelhada, giratorio, voadora. Lâmina: corte, corte_alto, estocada. Cada um é a captura de um lutador, com o passo e o giro de quadril dele; não repita o mesmo duas vezes seguidas.
- **Onde pega** (`parte=`): cabeca, queixo, pescoco, peito, barriga, quadril, braco, antebraco, mao, coxa, canela, pe. Sem dizer o lado, pega o mais perto; com D ou E no fim (`"coxaE"`), aquele. Cada pessoa tem uma caixa de acerto por parte do corpo, medida na roupa dela: o punho para na pele do outro, o lutador acerta a distância sozinho, estica o braço e salta se o alvo for alto. Cada parte reage do seu jeito: cabeça chicoteia, peito arqueia, barriga dobra, braço gira o corpo, perna cede, e chute na perna com força 6 ou mais derruba.
- Lutadores de tamanhos diferentes: gigante contra pequeno funciona, mas dê .4 s antes do golpe para o salto caber.
- Força: 2 a 3 toque, 5 normal, 7 forte, 9 ou 10 decide a luta.
- Ritmo bom: dois ou três golpes a cada .22 a .35 s, pausa de .5 s, um golpe grande.
- Distância acima de 3 m: antes, `a.anda(..., jeito="disparada")` ou `voadora`.
- `reage=None` quando você mesmo manda na reação:
```python
h = b + 1.2
kai.golpe("chute_frontal", drex, h, 9, reage=None)
fim = drex.arremessado((3, 22, 4), h + .01, ate=.5)   # velocidade em m/s; ate = bate em algo depois de .5 s e desaba
```
- Tiro, raio ou lâmina em alguém: `a.atingido(de, ate, t)` devolve `(parte, ponto)` da primeira parte no caminho, ou `None` se passou reto. Use para pôr a faísca e a reação no lugar exato: `p = a.atingido(x, y, t); a.apanha(dir, t, 5, p[0])`.
- **Conferir o movimento:** `$E quadros <filme> --partes -t ...` mostra o mundo cinza, cada parte do corpo de uma cor (direita em azul e roxo, esquerda em vermelho e rosa), as caixas de acerto e um alvo vermelho no ponto do toque. É onde se vê perna trocada, braço que atravessa e soco que passa longe.
- Defesa: `b.posa("bracos_cruzados", t - .2, 1)`, ou desvio: `b.acao`/`b.anda(..., jeito="recuar")` e o golpe com `reage=None`.
- Esquivar e defender com o corpo todo: `b.faz("esquiva", t - .25)`, `"abaixa"`, `"rolamento_luta"`, `"guarda_recua"`, `"defesa"`, `"mortal_tras"`, com `reage=None` no golpe.
- Levantar: `a.levanta(t)` (ele escolhe como, conforme caiu). Vários lutadores: dê a cada um um par e uma região, e alterne os planos; figurante usa `detalhe=.5` na ficha.
- Os dois socos se encontrando: um `golpe` de cada no mesmo t com `avanca=False, reage=None`, mais `c.fx.onda(t, p, 12, 1.5)`.

## 5. Destruir (de verdade)
Prédio, muro, carro, poste, árvore e móvel são feitos de pedaços presos uns aos outros. Você diz a causa; a física decide o resto, e o estrago fica.
| Quero | Escreva |
|---|---|
| prédio que pode quebrar | `k = c.predio((x, y), larg=12, fundo=8.5, andares=4, estilo="tijolo", frente=180)`; frente=180 vira a porta para a rua |
| corpo atravessa paredes | `c.atravessa(ator, t0, t1, raio=.7)` durante o voo |
| soco abre buraco | `c.quebra(t, (x, y, z), (0, 1, 0), raio=1.2, forca=10)` |
| explosão | `c.explode(t, (x, y, z), raio=2.5)` |
| feixe corta tudo no caminho | `c.rajada_energia(a, alvo, t0, t1, "azul", raio=.5)` |
| prédio vem abaixo | `c.derruba(k, t, lado=(0, -1, 0))`: leva de 3 a 5 s; dê tempo e distância |
| cratera no chão | `c.cratera(t, (x, y, 0), raio=2)` |
| objeto solto | `c.carro(...)`, `c.objeto([caixa(...)], p)`: voam quando levam pancada |
| tornado de vento | `c.rajada(t, p, raio, forca)` (mexe em roupa, cabelo, poeira) |

**Briga de gigante** (`altura` acima de 4 m, com `modelo=` ou `corpo="gigante"`): passo, queda, golpe, pó, estilhaço, tremida e som crescem sozinhos, e o tempo fica mais pesado.
- Deixe 1 s ou mais entre golpes e 2,5 a 3 s para levantar. Golpe de 10 m de braço em .3 s parece brinquedo.
- Câmera `fixa` no chão (z de .5 a 2), a 14 a 22 m, lente de 58 a 66, mirando acima do peito. Em pé, mire 2 a 5 m acima do corpo caído, senão metade do quadro é asfalto.
- Ponha sempre algo pequeno no quadro para dar tamanho: carro, poste, uma pessoa olhando.
- Jogue o gigante em quadra livre do lado da câmera: se ele cai dentro do prédio, some. `c.atravessa(v, t0, t1, raio=5)` rasga a fachada enquanto ele passa na frente.
- Dois ou três `c.predio` bastam: com gigante em cena os blocos já saem maiores. O preparo de 40 s de destruição pesada leva de 3 a 4 minutos na primeira vez e fica guardado; mudar só câmera, luz ou som não refaz.
Exemplo completo: `exemplos/tita/filme.py`.

Ordem que convence: rachadura ou silêncio → buraco → pedaços caindo → pó assentando → alguém olhando o estrago.
O prédio vem abaixo de verdade: com `c.derruba(k, t, None, 1.0)` ele desce reto em cima de si; com `lado=` ele tomba; se o bloco assentar em cima do entulho, os andares de baixo continuam cedendo até o fim. Ator lá dentro: tire antes com `a.some(t)` ou deixe ele sair.
**Entulho na frente:** em cada plano o motor procura um ângulo limpo e tira do quadro os cacos que tampam quem está em cena. Quer o caco na frente de propósito? `c.plano(..., limpa=False)`.
Cada prédio detalhado custa alguns segundos de preparo. Use 2 ou 3 de verdade (`c.predio`) e deixe o resto para `c.cidade(vazio=(-16, 16))`, que é cenário e não quebra.

## 6. Efeitos avulsos
`c.fx.`: `portal(t0, t1, p, n, raio, "roxo", "azul")`, `relampago(t, p)`, `raio(t0, t1, f0, f1, cor)`, `esfera(t0, t1, f, raio, cor)`, `explosao`, `fogo(t0, t1, p, tam)`, `fumaca(t0, t1, p)`, `poeira(t, p, n)`, `anel_poeira`, `cacos`, `vidro`, `faiscas`, `onda(t, p, raio, forca)` (entorta a imagem), `corte(t, p, n, raio, cor)`, `rastro(t0, t1, f, cor)`, `espirro(t, p)` (água), `tremor(t, p, f)`.
Onde se pede função, use `lambda u: a.osso("maoD", u)`; ossos úteis: cabeca, peito, barriga, maoD, maoE, peD, peE.
`c.muda_clima(t, dur, "tempestade")` escurece o mundo na virada. `c.tela(t, dur, linhas=1)`: linhas de velocidade; também `clarao`, `impacto`, `preto`, `aberra`.

## 7. Câmeras e planos
`c.plano(camera, ate=t)` mostra do fim do plano anterior até t. `de=` volta ou pula no tempo (mostrar o mesmo golpe de dois lados). `dur=` em vez de `ate=`.
| Câmera `c.cam.` | Para |
|---|---|
| `rosto(a, ang, alt, chega=.1)` | close. ang: graus em volta dele, 0 de frente, 25 é bonito, negativo é o outro lado |
| `meio(a, ang)` · `corpo(a, ang)` · `heroi(a)` | cintura para cima · corpo todo · de baixo, com grandeza |
| `dois(a, b, lado=1, gira=10)` · `ombro(a, b)` | luta ou conversa de lado · por cima do ombro |
| `grupo([a, b, d], ang)` · `junto([a, b], 25)` | todo mundo (ang do mundo: 0 = do norte) · andando na frente deles, vendo os rostos |
| `fixa((x, y, z), alvo, fov)` | tripé: a melhor para golpe, queda e desabamento. alvo = ator, ponto ou `lambda u: ...` |
| `dentro(a)` | interior e destroços: acha sozinha um canto com visão limpa |
| `segue(a)` · `caminho([p1, p2, p3], alvo)` · `orbita(alvo, raio, de, ate, alt)` | corre junto · drone · gira em volta |
| `pov(a)` · `vertigem(a)` · `chicote(f1, f2, t)` | pelos olhos dele · fundo foge (choque) · virada borrada |
| `na_mao(f)` · `inclina(f, 10)` · `zoom(f, 1, .6, t)` | enfeites por cima de outra câmera |

Em pé (9:16) a largura é pouca: dois atores a mais de 3 m viram formigas. Aproxime-os, use a diagonal ou alterne closes.
Lente: 28 a 35 para rosto, 45 a 60 para ação, 60 a 75 para gigantesco. Câmera baixa (z .4 a .9) dá tamanho.

## 8. Ritmo
```python
c.plano(c.cam.dois(a, b), ate=h + .5, lento=(h - .05, h + .15, .2))   # câmera lenta a 20% em volta do golpe
c.plano(c.cam.rosto(a), ate=t, para=[(t - .1, .4)])                    # congela .4 s
```
- Conversa: plano de 1,5 a 3 s. Luta: .5 a 1,5 s. Paisagem ou desabamento: 2,5 a 4 s. Acima de 6 s só se a câmera viajar.
- Corte para o rosto de quem ouve **antes** de a frase acabar.
- Ordem de uma pancada decisiva: aberto (preparo) → close do olhar (.4 s) → golpe em câmera lenta → aberto do estrago → silêncio.
- `c.funde(abre=.3, fecha=.5)` clareia e escurece as pontas da cena.

## 9. Música, som e letras
Sons de passo, golpe, queda, quebra, poder, portal, pano e ambiente saem da própria cena. Acrescente só o que for de ideia: `c.som("coracao", t)`.
```python
f.prepara()                                   # calcula os tempos do filme
g = f.cenas[0].filme(h)                       # mundo -> segundo do filme
f.musica("misterio", 0, g - 2, .7); f.musica("batalha", g - 2, None, .9, drop=g)
f.texto("A FENDA", .15, 2, "titulo", "#ffb52e", y=.2)     # estilos: titulo, lugar, nome, estrondo, outro
```
Para tempos de cenas seguintes: `f.cenas[1].ini + f.cenas[1].filme(t)`.

## 10. Receitas
**Entrar e sair de um prédio pela porta**
```python
k = c.predio((0, 12), larg=12, andares=3, frente=180)       # parede da frente em y = 12 - 4.25
q = c.entra(a, k, t); pas = c.passou                        # anda até a porta, ela abre, ele entra, ela fecha
c.plano(c.cam.segue(a, tras=3, lado=.5), ate=pas); c.plano(c.cam.dentro(a), ate=q + 1.5)   # corte no batente
q2 = c.sai(a, k, q + 2, jeito="correr", ate=(4, 2)); c.plano(c.cam.corpo(a, 30), ate=q2)
```
A porta não fica no meio da fachada: nunca chute a posição, use `c.entra`, `c.sai` e `c.porta(k)` (`.rua`, `.p`, `.dentro`). Móveis e paredes de dentro abrem caminho para quem passa. `c.abre_porta(k, t0, t1)` deixa aberta. `c.luz_dentro = 1.5` clareia o interior. Andar por uma parede inteira aparece no `conferir`.

**Arremessado por dentro do prédio, e volta explodindo a parede:** veja `exemplos/a-fenda/filme.py`, do comentário "a luta" até "de dentro do prédio para fora".

**Viagem para outro planeta:** cena 1 com `c.fx.portal(...)`, o ator anda para dentro e `a.desfaz(t)`; `c.tela(t, .3, clarao=1)`; cena 2 `f.cena("planeta", "alien")`, `d.planeta("alien")`, abre com plano aberto de 3 s sem fala, `a.materializa(.3)`.

**Gravidade fraca:** `f.cena("lua", "espaco", grav=1.6)` muda a física dos pedaços; use `a.pula(..., altura=4, dur=2.4)`.

**Transformação:** rosto baixo (1 s, silêncio) → `c.som("coracao", t)` → pedrinhas subindo (`a.aura(t, ...)`) → `vertigem` no rosto → `a.posa("poder", t2, 1.5)`, `c.cratera(t2, ...)`, `c.muda_clima(t2, 1, "tempestade")` → aberto.

**Andar de dia, leve:** `exemplos/passeio/filme.py`.

**Multidão:** `for i in range(8): c.ator(dict(FICHA, nome=f"p{i}", detalhe=.45, roupa=...), ...)`, longe da câmera, cada um com `olha` e um `anda` ou `gesto` em tempo diferente.

## 11. Armadilhas
- `cam.rosto` dentro de casa pode nascer atrás de uma parede: ali use `cam.dentro(a, ang)`.
- `c.plano` precisa cobrir o tempo de todas as falas; o `conferir` avisa a que ficou de fora.
- Poste, árvore e ator parado atravessam a frente da câmera. Ao escolher `fixa`, trace a linha até o alvo.
- Aura forte (acima de 1.2) e explosão perto da lente lavam a imagem. Afaste a câmera ou baixe `forca`.
- Explosão solta fumaça por 2 a 3 s: a câmera seguinte fica fora da nuvem.
- Dois `anda` ou `arremessado` que se sobrepõem no tempo: vale o último, e o corpo salta. Encadeie.
- Não mova um ator para trás no tempo depois de já ter marcado o futuro dele: marque tudo em ordem.
- Quem é arremessado para dentro de um prédio precisa cair num cômodo, não numa divisória. A parede de dentro fica perto do meio do fundo: pare o voo antes (`ate=`) e confira onde ele ficou com `a.pos(t)`.

## 12. Cenário com cara de anime
O fundo conta metade da história. Um plano bonito tem **três distâncias**: algo perto e desfocado ou cortado pela borda, quem importa no meio, e o lugar lá atrás, mais claro e mais azulado.
- **Lugar com dono.** Antes de escolher a cena, decida quem vive ali. Loja de quê? O que tem na janela? Troque o `letreiro`, a cor do prédio, a árvore. Uma rua de cerejeiras ao fim da tarde e uma rua de fios sob chuva não são o mesmo lugar.
- **Luz com motivo:** sol quente de um lado, sombra fria do outro, e um fio de luz recortando o cabelo. À noite, a luz vem do que existe: letreiro, janela, poste, poder. Ponha quem fala perto de uma delas.
- **Sombra no chão e no corpo:** rua toda no sol é chapada. Deixe árvore, fio e prédio riscarem o quadro de sombra.
- **Tamanho:** ponha algo que todo mundo conhece (bicicleta, porta, carro) perto do que é enorme.
- **Vento** em toda cena de fora, do mesmo lado para folha, capim, cabelo e fumaça. É o que tira a cara de maquete.
- **Primeiro o lugar, depois a câmera:** faça um plano aberto só para olhar (`$E quadros -t`), ache o canto bonito, e leve os atores até ele.
- **Céu é cenário:** câmera baixa com um terço de céu mostra as nuvens. `c.muda_clima` na virada vale mais que qualquer explosão.
- Limpo onde o rosto está, cheio nas bordas. Se o fundo briga com o rosto, troque o ângulo ou use `c.plano(..., foco=a)`, que desfoca o resto (`desfoque=1.5` aumenta). No `cam.rosto` o fundo já sai de foco sozinho; `foco=False` desliga.
