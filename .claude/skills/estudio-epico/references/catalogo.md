# Catálogo: o que já existe

## Ficha de personagem
Personagem de anime modelado: um **molde** dá rosto, cabelo e corpo, e a ficha troca altura, cores, cabelo, roupa, acessórios e pintura. O mesmo molde vira pessoas bem diferentes.
```python
KAI = dict(nome="kai", molde="rapaz", altura=1.77, corpo="heroi", pele="pele3", energia="#ffb52e", cor_olho="#ff9a1e",
  cabelo=dict(cor="#2a2030", cor2="#ff7a1e"),                       # cor2 = pontas
  roupa=dict(cima=dict(cor="#d8342c"), baixo=dict(cor="#2b2f45"), extras=["cinto", dict(tipo="cachecol", cor="#ffcf3a", cor2="#ff8a1e")]),
  pinta=[dict(tipo="emblema", forma="raio", cor="#ffcf3a"), dict(tipo="faixas", onde="punho")])
LIA = dict(nome="lia", molde="chanel", altura=1.66, cabelo=dict(cor="#e8508c", cor2="#ffb0d8"), roupa=dict(cima=dict(molde="rapaz", cor="#f6f2f8"), baixo="rapaz"))   # rosto de um, roupa de outro
```
`$E molde` mostra todos numa imagem. **Olhe antes de escolher.**
| Molde | Como é |
|---|---|
| rapaz | cabelo curto bagunçado, moletom com capuz, calça |
| elegante | cabelo curto repicado, colete, camisa e gravata, calça |
| longa · chanel | uniforme com colete e laço; cabelo comprido · cabelo curto |
| coque · marias | vestido de feira com avental · vestido liso, duas marias e orelhas de gato |
| boneca · gotica | vestido claro de babado, rabo de lado · vestido escuro estampado, cabelo curto |
| androide | roupa colada de ficção, cabelo curto, antenas |

| Campo | Opções |
|---|---|
| corpo | normal, heroi, atleta, gigante, esguio, crianca, alto · `medidas=dict(ombro=1.1, perna_c=1.05, cabeca=.95)` ajusta |
| pele, cor_olho | pele1 (clara) a pele6 (escura) ou qualquer cor · uma cor, ou duas para olhos diferentes |
| cabelo | `cor`, `cor2`, `tipo="longa"` (cabelo de outro molde; comprido com capuz fura o pano: olhe de perto) |
| roupa | `cima`, `baixo`, `pes`, `acess` (gravata, laço): `dict(cor=, molde=, sem=True)`. Saia sempre vem com bermuda por baixo |
| extras | cinto, faixa, capa, cachecol, ombreira, bandana, oculos, tapa_olho, visor, mascara, bone, chapeu, coroa, fones, orelhas, capacete, mochila, espada_costas, asas, rabo_animal, brinco: cada um é medido no corpo de quem usa |
| pinta | `faixas` (onde: punho, antebraco, braco, canela, coxa), `emblema` (forma: raio, estrela, chama, lua, circulo, garra, coracao, caveira ou texto curto; onde: peito, costas), `listra` (braco, perna), `barra` (peito, barriga, perna), `cicatriz` (olho, bochecha), `tinta`, `bandeide` |
| manequim | `manequim=True`: boneco neutro todo branco, com risco em cada junta (bom para estudar pose e para mandar a quem anima). `manequim="roupa"`: o personagem inteiro, com roupa e cabelo, em branco |
| armadura | `armadura="armadura_falcao"` ou `dict(modelo=, cor=, cor2=, cor3=, luz=)` por cima da roupa: use `cima="elegante"` com `acess=dict(sem=True)`, porque capuz sobra para fora |

**Modelo próprio:** a pessoa pode desenhar no VRoid Studio (grátis) e mandar o `.vrm`: `$E molde arquivo.vrm nome --filme estudio/<filme>` e use `molde="nome"`. Só com direito de uso.

Cores: `"#rrggbb"` ou nome: preto, branco, cinza, grafite, vermelho, vinho, laranja, amarelo, dourado, verde, musgo, menta, azul, marinho, ciano, roxo, lilas, rosa, marrom, bege, creme, jeans.

**Desenho que funciona:** uma cor dona por personagem, um objeto que balança (cachecol, capa, cabelo comprido), um detalhe que conta a história dele, e uma silhueta diferente da dos outros. Vilão maior, mais escuro, olhos vivos. Duas ou três cores por pessoa, não seis. Nenhum personagem principal com a roupa original do molde na cor original: fica com cara de modelo pronto.

### Boneco de peças (sem molde)
Para o que os moldes não fazem: gente gorda ou idosa, barba, careca, monstro, boneco de bloco, robô. Menos bonito de perto; bom para figurante e criatura. Mesmos movimentos e golpes.
`dict(nome=, corpo="gordo", pele=, rosto=dict(olho="calmo", barba="cheia"), cabelo=dict(tipo="careca"), roupa=dict(tronco=dict(tipo="quimono", cor=, cor2=), pernas=dict(tipo="larga"), pes=dict(tipo="bota")))`
| Campo | Opções |
|---|---|
| corpo | heroi, atleta, heroina, esguio, crianca, gordo, gigante, bloco · `altura` em metros · `medidas=dict(ombro=1.2, braco=1.1)` ajusta |
| pele | pele1 (clara) a pele6 (escura), ou qualquer cor para alien e monstro |
| energia | cor da aura, dos golpes fortes e da legenda |
| rosto.olho | heroi, doce, severo, calmo, crianca, felino, cansado · `tam_olho`, `cor_olho`, `cor_sob` |
| rosto (extras) | `cicatriz=1` ou `"e"`, `sardas=1`, `barba="rala"`, `"bigode"`, `"cavanhaque"`, `"cheia"`, `presas=1`, `brilha=1` (olho aceso), `marca="#ff3b5c"` (riscos no rosto), `pupila`, `esclera` |
| cabelo.tipo | espetado, chama, curto, chanel, longo, rabo, marias, coque, moicano, raspado, black, cachos, dreads, careca · `ponta` (cor da ponta), `volume`, `comprimento`, `franja`: espeta, lado, reta, aberta |
| tronco.tipo | camiseta, regata, top, colante, gola, jaqueta, casaco, moletom, quimono, traje, armadura, terno, nu · `cor`, `cor2`, `camisa`, `manga` (0 a 1), `couro=1` |
| pernas.tipo | calca, cargo, larga, colante, bermuda, short, saia |
| pes.tipo | tenis, bota, botona, sapato, canoalto, espacial, sandalia, descalco |
| maos | `dict(tipo="luva", cor=..., meio=1)` (meio = sem dedos), `bracal=1` |
| extras | cinto, faixa, capa, cachecol, ombreira, bandana, oculos, visor, mascara, bone, chapeu, coroa, fones, orelhas, capacete, mochila, espada_costas, asas, rabo_animal, brinco. Cada um aceita `dict(tipo=..., cor=..., cor2=...)` |
| armadura | `armadura="armadura_falcao"` ou `dict(modelo="armadura_falcao", cor=, cor2=, cor3=, luz=, sem=("cabeca",))`: peças rígidas por cima da roupa, presas em cada osso |
| modelo | `modelo="robo_tita"` ou `dict(modelo="robo_tita", cor=, cor2=, cor3=, luz=)`: o corpo inteiro é um robô; `altura=12.5` faz um gigante |
| outros | `orelha="elfo"`, `chifres=1`, `detalhe=.5` (figurante leve), `musculo=` 0 a 1.5 (quanto o corpo é marcado), `relevo=False` (roupa lisa) |

`$E partes <filme>` mostra o corpo de cada um montado por partes coloridas, com nome e caixa de acerto.

## Lugares
`c = f.cena(nome, clima)` e depois um cenário:
| Cenário | O que é |
|---|---|
| `c.cidade(vazio=(-16, 16), lados=(1, -1), vida=1.0, arvores="verde", carros=True, fiacao=True)` | rua viva: prédios com lojas, letreiros, toldos, varandas e telhado, calçada com árvores e coisas de gente, carros parados, postes com fios, torres ao longe. `vazio` é onde você põe os que quebram. `vida` de 0 (deserta) a 1.5 (apertada) |
| `c.rua()` | só a rua com calçada, faixas, bueiros e travessia |
| `c.campo(tipo=)` · `c.parque(tipo=)` · `c.floresta(tipo=)` | com capim, flores e árvores que mexem no vento |
| `c.praia()` · `c.deserto()` · `c.gelo()` | ao ar livre |
| `c.planeta("marte")` | marte, lua, alien, lava, gelo |
| `c.ilhas()` · `c.dimensao()` · `c.espaco()` | ilhas flutuantes · plataforma no vazio roxo · sem chão (use `base="flutuar"`) |
| `c.arena()` · `c.estacao()` | coliseu · corredor de nave |
| `c.sala("quarto", larg=5.2, fundo=4.6)` | quarto, sala, cozinha, aula, laboratorio, todos mobiliados, com janela, cortina e cidade lá fora. Aberta do lado sul: câmera em y de -2 a -5 |

Árvores (`tipo=`, `arvores=`): verde, escura, cerejeira, outono, jacaranda, alien.

**O que quebra:** `c.predio(p, larg, fundo, andares, estilo, frente, cor_, letreiro=)` (tijolo, reboco, concreto, vidro, casa, loja, pedra, futuro, barraco). Já vem com vitrine, toldo, letreiro, varanda, ar-condicionado e, por dentro, loja no térreo e casa em cima. `letreiro="DOJO KAI"`, `("CAFÉ LUA", "#ffe7b0", "#23324f")` (letra, fundo) ou `False`. `c.muro(a, b, alt)`, `c.torre(p, r, alt)`, `c.carro(p, g, cor_=, tipo="hatch")` (carro, hatch, furgao), `c.poste(p)`, `c.arvore(p, alt=, tipo="cerejeira")`.

**Enfeites:** `c.enfeite(DE.banco(), (x, y), g)` com `from epico import detalhe as DE`: banco, lixeira, hidrante, maquina, correio, placa_rua, cone, vaso(g), canteiro(g), bicicleta, caixas_(g), lampiao, semaforo, abajur, tapete, livros(n, g), bichinho, mochila, relogio, luzinhas(a, b), violao, quadro_negro (`g = rng("nome")`); com desenho impresso: jornaleiro(A), ponto_onibus(A), cavalete(A), cartaz(0, A) (`A = c._atlas()`). O enfeite sai sozinho do caminho de quem anda, da frente da câmera e do meio de uma luta; `fica=True` obriga a ficar, `solto=True` voa quando leva pancada.

Outras peças: `c.placa("TEXTO", p, larg, alt, g, cor_, fundo)`, `c.modelo("arquivo.glb", p, alt=)`, `c.luz((x, y, z), "#ffc27a", raio, forca)` (lâmpada, fogueira, tela). Móveis: `c.objeto(mesa(), p)`, cadeira(), sofa(cor), estante(), monitor(), vaso() (vêm de `from epico.mundo import *`).

**Climas:** dia, manha, tarde, anoitecer, noite, chuva, tempestade, apocalipse, neve, espaco, marte, alien, lava, dimensao, dimensao_luz, sombras, aurora, dentro, dentro_noite.
Ajuste por cima: `f.cena("rua", "tarde", vento=2, nuvens=.6)`. `vento` mexe folha, capim, roupa e nuvem (1 é brisa, 3 é ventania).
Combinam: marte+marte, alien+alien, lava+lava, lua+espaco, ilhas+dimensao_luz, sala+dentro, estacao+dentro.

## Atuação
- **Rostos:** neutro, determinado, serio, raiva, furia, feliz, riso, sorriso, deboche, triste, choro, susto, medo, dor, cansado, vazio, sombrio, maldade, surpreso, pensando, vergonha, sono, grito, poder.
- **Bases** (como fica parado): parado, luta, guarda_baixa, guarda_vilao, confiante, bracos_cruzados, maos_cintura, triste, cansado, flutuar, e qualquer pose.
- **Poses:** confiante, bracos_cruzados, maos_cintura, triste, cansado, guarda, guarda_baixa, guarda_vilao, poder, carrega_lado, dispara_frente, aponta, ergue_mao, maos_cabeca, comemora, da_ombros, explica, pensa, recua_medo, ajoelhado, pouso, agachado, impulso, salto, no_ar, caindo, flutua, voo, voo_rapido, arremesso, arremesso_aberto, deitado, brucos, sentado, cravado, garganta, enforcado.
- **Gestos** (só braços): aponta, explica, ergue_mao, da_ombros, maos_cabeca, comemora, bracos_cruzados, pensa, acena, nega, concorda.
- **Golpes:** direto, jab, cruzado, gancho, gancho_baixo, uppercut, mergulho, direto_longo, martelo, chute_alto, chute_frontal, chute_lateral, chute_baixo, joelhada, giratorio, voadora, corte, corte_alto, estocada. `parte=` cabeca, queixo, pescoco, peito, barriga, quadril, braco, antebraco, mao, coxa, canela, pe.

- **Movimentos inteiros**, com `a.faz(nome, t)`:
  - acrobacia: mortal_tras, mortal_lado, mortal_mao, mortal_chute, estrela, estrela_mortal, parafuso, giro_360, chute_no_ar, rolamento, rolamento_luta, desliza_baixo, pulo_longo, pulo_alto, pulo_frente
  - luta: esquiva, abaixa, defesa, guarda_recua, combo_boxe, kata, espadachim, mao_faca, empurra, arremessa, conjura
  - cair e levantar: queda_costas, queda_frente, queda_girando, levanta_costas, levanta_brucos, levanta_lado (o `arremessado` e o `levanta` já escolhem)
  - gente: explica, discute, briga_fala, ri, gargalha, surpresa, medo, acena, da_de_ombros, comemora, procura, boceja, danca, danca_rua, gorila, senta, toca_aqui, aperta_mao
  - `$E movimento` lista, `$E movimento kata,danca_rua` faz a tira para olhar. `a.faz("arquivo.bvh", t)` usa uma captura de fora (BVH, ossos com nomes comuns), se a pessoa tiver direito a ela; veja antes com `$E movimento arquivo.bvh:2:5`.

## Modelos do Sculta
Peças sólidas, com quina e chanfro, escritas em texto: `motor/modelos/*.sculta`. Os que já vêm prontos (não precisam de mais nada instalado):
| Modelo | Uso |
|---|---|
| robo_tita | `modelo="robo_tita"` na ficha |
| armadura_falcao | `armadura="armadura_falcao"` na ficha |
| espada_aurora (.95 m), espadao_trovao (1.35 m) | `c.espada(a, modelo="espadao_trovao", luz="#ffb52e")` |
| moto_raio, drone_vespa | `c.veiculo("drone_vespa", [(t, (x, y, z)), ...])`; para montar, `a.monta(m, t0, t1)` |
| qualquer um, como objeto | `c.sculta("moto_raio", (3, 1, 0), g=40, cores=dict(c1="#d8342c"), solta=True)` (`solta` = voa quando leva pancada) |

**Criar um novo** (precisa do Node; `$E preparar` baixa o Sculta): escreva `estudio/<filme>/nome.sculta`, olhe com `$E modelo estudio/<filme>/nome.sculta`, corrija, use pelo nome. Parta de um que existe. Regras do estúdio:
- Metros, Z para cima, frente em +Y. Cada peça é uma variável; o nome dela é o que o motor enxerga.
- Materiais `c1`, `c2`, `c3` e `luz` trocam de cor pela ficha; `vidro`, `couro`, `borracha`, `madeira` usam o material do estúdio.
- **Corpo e armadura:** o nome começa pelo osso (`cabeca`, `pescoco`, `peito`, `barriga`, `quadril`, `ponta`, `braco_...`, `antebraco_...`, `mao_...`, `coxa_...`, `canela_...`, `pe_...`). A origem da peça é a junta; faça só o lado direito, o outro é espelhado. Braço corre em +X, perna desce em -Z. Cada placa se mexe inteira: deixe folga nas juntas.
- **Arma:** punho na origem, lâmina em +Z. **Moto:** `corpo`, `rodaF`, `rodaT`. **Drone:** `corpo`, `helice1_pa`...
- Poucas peças bem chanfradas leem melhor de longe que muito detalhe. O Sculta faz sólido; rosto, cabelo, pano e a animação são do motor.

## Cores de energia
azul, vermelho, dourado, roxo, verde, branco, rosa, laranja, negro, ou `"#rrggbb"`.

## Sons avulsos
`c.som(nome, t, volume)` no tempo da cena, `f.som(nome, t, volume)` no tempo do filme.
soco, sopro, lamina, metal, passo, pouso, tombo, quebra, explosao, tremor, carga, aura, feixe, choque, trovao, portal, teleporte, subida, suga, grave, lento, coracao, batida, pop, clique, brilho, moeda, sirene, porta, bate_porta. Gravados: agua, chiado, chuva, chuva_forte, fogo, gota, panico, pop3, torcida, trovao. Ambientes saem sozinhos do lugar e do clima.
`subida` antes de um golpe e `grave` no impacto dão peso. `coracao` pede silêncio em volta.

## Música
`f.musica(estilo, t, ate, volume, drop=)`: batalha, epica, phonk, eletronica, aventura, alegre, passeio, triste, emocao, misterio, terror, tensao, espacial, vitoria, comica. Todas compostas pelo programa, livres para publicar.
Arquivo da pessoa: `f.musica("musica.mp3", drop=<segundo do filme>)` alinha a explosão da música com o golpe; `no=` escolhe qual explosão.
Para vídeos de aura, `phonk` com `drop` no maior golpe. Se a pessoa quer uma música famosa, ela manda o arquivo; não baixe.
