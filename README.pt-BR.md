# game-character-pipeline

Uma skill do Claude para produzir um personagem 3D de jogo completo: desenho, modelo, esqueleto, animação e os efeitos das skills.

O Claude trabalha como líder técnico. Ele passa cada etapa, confere o resultado e manda para um crítico que só vê imagens e precisa dar uma nota. A etapa avança quando a nota chega na nota de corte.

[Read in English](README.md)

## Por que eu fiz isso

Eu faço jogos na [Sheep Arcade](https://sheeparcadegames.com). Os geradores por IA me entregam o modelo de um personagem em um minuto, e mesmo assim eu perdia dias em cada um. O modelo parecia ótimo até precisar dobrar. A caminhada escorregava no chão. O efeito do ataque era uma nuvem de partículas que ninguém entendia.

Um gerador melhor não resolveu. Dividir o trabalho resolveu. Quem constrói uma coisa é mau juiz dela, então aqui quem constrói nunca dá nota no próprio trabalho, e o crítico nunca fica sabendo o que o construtor quis fazer. Esta skill é o jeito que eu trabalho hoje, escrito para o Claude conduzir com você.

## Como funciona

Ela começa com uma entrevista curta: o jogo, a câmera, o que o personagem faz, jogos cujo visual você gosta, quanto quer gastar. Antes de perguntar ela lê o seu projeto, então só pergunta o que os arquivos não respondem. Se você ainda não fechou um estilo, ela desenha o personagem em três direções diferentes e você escolhe uma.

Depois ela conduz as etapas que o seu projeto precisa:

| Etapa | O que sai | Quem aprova |
|---|---|---|
| Desenho | desenho de frente e de costas, ficha do personagem | você |
| Forma | o modelo 3D bruto | você |
| Acabamento | modelo limpo, leve para o jogo, com rosto que funciona | críticos de desenho e de técnica |
| Esqueleto e animação | o esqueleto e as animações que o seu jogo usa | crítico de animação |
| Skills | o efeito de cada ação, dentro do motor | crítico de skills, depois você jogando |
| Conjunto | o personagem ao lado dos já aprovados | crítico de conjunto |

Algumas regras que ela segue:

- Usa os nomes, as ações e os controles do seu jogo. Um personagem sem skills para depois da animação, e um modelo que você já tem entra na etapa dele.
- As notas de corte recomendadas são 8 para desenho e 7 para animação e skills. Nos meus projetos foi onde uma rodada a mais parou de compensar. Você pode mudar.
- Você define um teto de gastos. No teto ela termina o que está rodando, mostra o placar e pergunta o que fazer.
- Se a nota parar de subir depois de quatro rodadas, ela para e explica o motivo.
- Tudo fica salvo em arquivos, então você pode limpar o chat em qualquer etapa e continuar depois. Um chat por personagem.
- O primeiro personagem aprovado vira o guia de estilo dos próximos.
- Ela mantém um arquivo de créditos com o que foi gerado por IA e em qual ferramenta. A Steam pede isso na página da loja.

O placar é assim:

```
| Personagem  | Desenho                  | Técnica | Animação | Skills               |
|-------------|--------------------------|---------|----------|----------------------|
| Moss Golem  | 8,0 ✓                    | 7,6 ✓   | 7,3 ✓    | 7,1 ✓                |
| Lantern Fox | 8,1 ✓                    | 7,2 ✓   | -        | -                    |
| Salt Heron  | 7,5 (você aceitou)       | 7,4 ✓   | 6,0 ✗    | 7,1 ✗ (timing 6,4)   |
| Tin Beetle  | 7,9 (falta você decidir) | -       | 6,1 ✗    | 5,3 ✗ (não refeita)  |

Tin Beetle: Gasto 205 de 200 créditos  TETO ATINGIDO
Tin Beetle / Animação: parou de subir (5 rodadas; melhor antes 6,1, duas últimas 6,1; travado em: pés escorregando)
```

## Requisitos

- Blender 4.3 ou mais novo. É grátis, e o acabamento, o esqueleto e as imagens de revisão rodam nele por roteiro.
- Python 3.9 ou mais novo, com Pillow.
- Unity, ou um jogo de navegador em three.js. Se ainda não existe jogo, a skill monta uma cena de teste pequena para ver o personagem.
- Um gerador de imagens para os desenhos e as máscaras dos efeitos. Eu uso o Canva.
- Um gerador 3D. Eu uso a Tripo, e o Meshy está no mesmo nível. É o único ponto em que pagar muda o resultado. Existe caminho grátis (planos gratuitos, ou modelos abertos como Hunyuan3D e TRELLIS na sua própria placa de vídeo), e a skill explica o que você perde nele.

Para conferir a sua máquina:

```
python scripts/preflight.py --test-blender
```

Leva cerca de um minuto. Testado no Windows com Blender 4.3 e 5.3.

Os personagens saem em 3D. Se o seu jogo é 2D, a skill passa pelas opções com você antes de construir qualquer coisa.

## Instalação

No Claude Code, para todos os projetos:

```
git clone https://github.com/CaioSensini/game-character-pipeline ~/.claude/skills/game-character-pipeline
```

Para um projeto só, clone dentro de `.claude/skills/` nesse projeto. Nos aplicativos do Claude, compacte a pasta e envie nas configurações de skills.

Depois é só pedir: "quero um inimigo completo para o meu jogo na Unity", ou "minha caminhada está dura, pode avaliar?". A skill começa pela entrevista, ou continua dos arquivos se já houver um personagem em andamento.

A skill está escrita em inglês, mas conversa com você na sua língua.

## O que tem na pasta

| | |
|---|---|
| `SKILL.md` | as instruções do líder: o fluxo, os críticos, as notas de corte, o teto, o placar |
| `references/` | a entrevista, as etapas passo a passo, ferramentas (pagas e grátis), como um efeito é montado, motores |
| `critics/` | uma régua por crítico: planejamento, desenho, técnica, animação, skills, conjunto |
| `templates/` | projeto, ficha do personagem, guia de estilo, passagem de bastão, pedido ao construtor, estado, créditos |
| `scripts/` | o placar, a folha de revisão, a checagem da máquina e três roteiros do Blender |

## Os roteiros funcionam sozinhos

Dá para usar sem a skill.

```
blender -b -P scripts/blender_turnaround.py -- modelo.glb vistas/ --wire
python scripts/contact_sheet.py vistas/ --names --out giro.jpg
```

![Um modelo visto de todos os lados, na câmera do jogo e no tamanho do jogo](docs/turnaround.jpg)

```
blender -b -P scripts/blender_clip_frames.py -- modelo.glb quadros/ --clip walk --step 0.1
python scripts/contact_sheet.py quadros/ --step 0.1 --out caminhada.jpg
```

![Uma caminhada, um quadro a cada décimo de segundo, com a linha do chão](docs/walk-side.jpg)

O `blender_measure.py` escreve os números que uma revisão técnica precisa: triângulos, texturas, altura, ponto mais baixo, ossos por vértice, animações. O `scoreboard.py` imprime a tabela acima a partir dos arquivos de estado (com `--lang pt` ela sai em português).

## Preços e licenças

Preços, cotas grátis e licenças dos geradores mudam muito. A skill lê tudo de novo com você antes de pagar qualquer coisa ou publicar um jogo em cima disso.

## Sobre

Feito por Caio Sensini na [Sheep Arcade](https://sheeparcadegames.com), com o Claude Code.

Licença MIT. Veja [LICENSE](LICENSE).
