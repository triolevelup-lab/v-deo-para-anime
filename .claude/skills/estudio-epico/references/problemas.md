# Problemas, Blender e como ampliar

## Algo deu errado
| Sintoma | O que fazer |
|---|---|
| `preparar` não baixa | a rede precisa liberar pypi.org e files.pythonhosted.org; no Linux, também os pacotes do sistema |
| "O desenhista 3D não abriu" | faltam as bibliotecas de OpenGL (`libegl1 libgl1-mesa-dri libgbm1`); sem placa de vídeo ele usa o processador |
| `ouvir` não baixa o modelo | libere github.com. Sem ele, o programa encaixa pelo ritmo: então peça **um arquivo por fala** e confira os cortes com `quadros` |
| fala cortada ou trocada | nomeie os arquivos `01.mp3`, `02.mp3` na ordem das falas e rode `ouvir` outra vez |
| "termina antes de começar" | o `ate=` de um plano ficou menor que o do anterior; quase sempre o áudio real encurtou uma fala: amarre o tempo à fala |
| ator flutuando | veio de um `voa`, `arremessado(..., depois="flutua")` ou destino com z. Mande `(x, y, 0)` |
| rosto escuro | câmera no norte: passe para o sul, mude `ang` de sinal ou o clima |
| câmera dentro da parede | `c.cam.dentro(a)`, ou `fixa` mais perto |
| prédio não cai | só golpe não derruba estrutura boa, como na vida: mande `c.derruba(k, t, lado)`. O bloco que assentar inteiro vai perdendo o andar de baixo até virar monte; `conferir` acusa se algum ficar de pé |
| "física: 12 de 40 s" andando devagar | é normal em destruição grande: fica guardada e só refaz se a ação mudar. Enquanto ajusta câmera, `quadros --sem-fisica` |
| "O Sculta recusou o modelo" | leia a linha citada; erro comum é lista vazia em `add`, ou chamar de x uma variável de laço usada também como eixo |
| não baixa o Sculta | libere registry.npmjs.org e instale o Node. Sem ele, os modelos prontos continuam funcionando |
| preparo lento | menos prédios de verdade, `interior=False` nos que só aparecem por fora, `tam=1.6` (pedaços maiores), figurantes com `detalhe=.45` |
| mudei algo no desenho do boneco e quero no criador também | a página tem o próprio motor em `motor/criador/*.js` (mesmas contas de `epico/`); mude nos dois. Os shaders são copiados sozinhos. Imagens dos botões: `node motor/criador/miniaturas.js pagina.html saida.json` (precisa do Playwright) |
| "não tenho o molde" | o nome está errado (`$E molde` lista) ou o `.vrm` foi importado em outro filme: copie a pasta `moldes/` |
| rua pesada ou cheia demais | `c.cidade(..., vida=.5, carros=False)`; no fundo de uma luta, `vida=.7` já basta |
| render lento | prévia para aprovar, `--media` (720x1280) se a pressa for grande, `--de` e `--ate` para um pedaço |
| render parou | rode de novo: continua |

Depois de trocar áudio, falas ou `filme.py`, só os trechos afetados são refeitos.

## Sculta ou Blender?
O Sculta (texto que vira sólido) faz armadura, arma, robô, veículo e peça de máquina. Ele **não anima** e não faz rosto nem pano. A animação é do motor do estúdio, com captura de movimento. O Blender entra para abrir a cena, ajustar à mão e fazer capa com luz física.

## Blender
`$E preparar --blender` instala (uns 350 MB). Serve para:
- `$E blend estudio/<filme> --cena 1`: a cena inteira num `.blend`, com ossos, pedaços, câmera e rosto já animados a 24 quadros por segundo. Poeira, fogo e raios ficam de fora. `--glb` gera também um GLB.
- `$E cinema estudio/<filme> 14.9`: um quadro com luz física (Cycles) para capa ou pôster. `--amostras 128` para ficar mais limpo.
- `c.modelo("arquivo.glb", (x, y), alt=1.8, solta=True)`: traz modelo de fora. Use só o que a pessoa tem direito de usar.
O filme continua sendo desenhado pelo motor próprio: é ele que dá a cara de anime, e é muitas vezes mais rápido.

## Fazer o que não existe ainda
Objeto novo é malha em Python, dentro do próprio `filme.py`:
```python
from epico.filme import *      # já traz caixa, cilindro, esfera, tubo, loft, plano, pedra, junta, SDF
def robo_lixeira():
    return junta([cilindro(.35, .8, (0, 0, .1), 20, c="#5a8ad0", mat="metal"), esfera(.30, (0, 0, 1.0), 2, c="#e8eef4", mat="liso"), caixa((.34, .05, .12), (0, .27, 1.02), c="#4ad8ff", mat="luz", aux=.3)])
c.fixo(robo_lixeira().move((2, 1, 0)))                    # parado
c.objeto([robo_lixeira()], (3, 1, 0))                     # pode voar e quebrar
c.movel(robo_lixeira(), lambda u: (rz(u), np.array([2 + u, 1, 0])))   # anda sozinho: u -> (rotação, posição)
```
`caixa(tamanho, centro, chanfro)`, `cilindro(raio, altura, base, lados, r2=)`, `esfera(raio ou (x,y,z), centro, detalhe)`, `tubo(pontos, raios)`. Olhe sempre o resultado num quadro antes de usar.
Pose nova: `a.posa` aceita `pose("parado"...)`; veja os nomes dos campos no topo de `motor/epico/pose.py`. Clima novo: `f.cena("x", dict(CLIMA...))` ou `f.cena("x", "noite", nevoa_dens=.02)`.
Se mudar o motor, trabalhe numa cópia dele no diretório da pessoa, teste com `exemplos/passeio` e conte a ela.

## Origem do material
Motor, cenários, músicas e efeitos: feitos para esta skill.
**Personagens** (`motor/elenco/`): vêm dos modelos de exemplo do VRoid Studio, publicados pela pixiv em domínio público (CC0), com roupa, cor, acessório e movimento refeitos aqui. Modelo `.vrm` de outra pessoa segue a licença dela.
**Estudo de cenário e luz:** o jogo de código aberto Bloodshot (github.com/anomalyco/bloodshot, licença MIT) serviu de aula; nenhum código ou arte dele está aqui.
Gravações em `sons/` são CC0 (`sons/creditos.json`). Fontes: licenças livres em `fontes/`.
**Movimentos** (`motor/epico/movimentos.npz`): adaptados da base de captura da Carnegie Mellon, livre para pesquisa e para ir dentro de produto vendido. Crédito pedido por ela: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217." Versão BVH de Bruce Hahne. Só não se pode vender os dados em si, nem convertidos.
**Sculta** (github.com/wrong-nebula/sculta): programa livre, licença MIT, baixado do npm pelo `preparar`. Os modelos em `motor/modelos/` foram feitos para esta skill.
