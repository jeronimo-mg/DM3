# **Análise Compreensiva de Arquiteturas de Software e Algoritmos para Geração Procedural de Cartografia Local: Assentamentos, Ecossistemas e Infraestrutura Viária**

## **Introdução: A Complexidade da Escala na Geração Procedural**

A geração procedural de conteúdo (PCG) no domínio da cartografia digital representa um dos desafios mais intrincados da ciência da computação aplicada ao design de jogos e à simulação geográfica. A consulta central deste relatório — identificar quais softwares são capazes de criar mapas locais contendo vilas, florestas e trilhas — toca no cerne de um problema fundamental de engenharia de software: a dicotomia de escala. Enquanto a geração de mapas-múndi lida com placas tectônicas, circulação atmosférica global e fronteiras geopolíticas macroscópicas, a "cartografia local" exige uma granularidade de dados radicalmente diferente. Ela demanda a resolução de problemas de empacotamento espacial para edifícios, a simulação de sucessão ecológica para florestas e o cálculo de custos de travessia de terreno para a plotagem realista de trilhas.

Este documento constitui uma análise técnica e crítica exaustiva das ferramentas, bibliotecas e algoritmos identificados na pesquisa, avaliando sua aptidão para gerar o microcosmo geográfico. A análise transcende a mera catalogação de funcionalidades; investiga-se a arquitetura subjacente — de autômatos celulares a diagramas de Voronoi relaxados — para compreender não apenas o que essas ferramentas criam, mas como a escolha algorítmica dita a estética, a utilidade e a verossimilhança do "mapa local".

O escopo "local" é aqui definido como a representação espacial que abrange desde o layout imediato de um assentamento humano (vila ou cidade) até a região selvagem circundante (florestas, colinas), incluindo as artérias de conexão (trilhas e estradas) que ligam esses pontos. Diferente de mapas globais, onde uma floresta é uma mancha verde, no mapa local a floresta é um conjunto de obstáculos, clareiras e densidade variável que impacta a navegação tática.

## ---

**Parte I: A Morfologia dos Assentamentos: Geradores de Vilas e Cidades**

A geração de ambientes construídos requer algoritmos que simulem a intencionalidade humana e o crescimento orgânico, muitas vezes em oposição à aleatoriedade pura. As ferramentas analisadas demonstram uma evolução clara de grids rígidos para geometrias baseadas em vetores e grafos.

### **1\. A Suíte Watabou: Padrão Ouro em Geração Vetorial Local**

A análise dos artefatos de software desenvolvidos por Oleg Dolya, conhecido como Watabou, revela a coleção mais robusta e especializada para a criação de mapas locais focados em assentamentos medievais e de fantasia. Diferente de motores que renderizam pixels (raster), as ferramentas de Watabou operam fundamentalmente sobre vetores e grafos, permitindo uma precisão geométrica essencial para definir "vilas" e "trilhas".1

#### **Medieval Fantasy City Generator (MFCG)**

Embora a nomenclatura sugira "cidade", a arquitetura do MFCG é vital para a compreensão da geração local de alta densidade. O software não desenha casas aleatoriamente; ele executa uma simulação de partição espacial baseada em regiões arbitrárias, evitando a artificialidade de grades retangulares perfeitas que caracterizam geradores mais simples.1

A lógica algorítmica do MFCG baseia-se em um processo de *Warped Voronoi* ou *Relaxed Voronoi*. Inicialmente, o espaço é dividido em polígonos irregulares. Através de iterações de relaxamento (provavelmente relaxamento de Lloyd), esses polígonos são regularizados para formar quarteirões urbanos que parecem orgânicos, mas ordenados.

* **Infraestrutura Viária:** As estradas no MFCG não são apenas linhas de conexão; elas são as arestas dos polígonos de geração. O algoritmo prioriza certas arestas para formar avenidas principais que conectam portões e castelos, enquanto arestas secundárias formam vielas. Isso cria uma hierarquia viária realista, essencial para a navegação em um mapa local.  
* **Integração com o Entorno:** O software gera "fazendas" e campos ao redor da mancha urbana. Estes elementos são cruciais para a definição de "mapa local", pois contextualizam a cidade no seu ambiente produtivo, fazendo a transição entre o urbano denso e a "floresta" ou "campo" abstrato circundante.

#### **Village Generator: A Especialização Rural**

Respondendo diretamente à necessidade de "vilas" especificada na consulta, o **Village Generator** 2 é uma derivação do motor do MFCG, recalibrado para densidades populacionais menores e layouts não fortificados.

* **Morfologia de Aldeia:** Diferente da cidade murada, a vila gerada por esta ferramenta tende a ser nucleada ou linear. O algoritmo dispersa edifícios ao longo de uma estrada principal (a "trilha" que atravessa o mapa) ou ao redor de um ponto focal, como um poço ou praça.  
* **Micro-Topografia:** O gerador de vilas introduz elementos de terreno local como riachos e colinas suaves. A lógica de posicionamento garante que as casas não sejam geradas dentro da água, respeitando a topografia.  
* **Vegetação e Agricultura:** Para satisfazer o requisito de "florestas" e "campos", o gerador preenche os interstícios entre as construções com polígonos texturizados que representam hortas, pomares ou pequenos bosques. Embora não simule árvores individuais em nível tático, ele define claramente as zonas de vegetação em relação à zona habitada.  
* **Costumização Semântica:** O usuário pode definir parâmetros como "densidade", "caos" (irregularidade das ruas) e presença de elementos específicos (moinhos, templos). Isso permite gerar desde uma vila agrícola ordenada até um assentamento mineiro caótico nas montanhas.

### **2\. Fantasy Town Generator: Simulação Demográfica Profunda**

Enquanto o Watabou foca na geometria visual, o **Fantasy Town Generator** 3 aborda a geração de mapas locais a partir de uma perspectiva de simulação social. A premissa técnica aqui é que a forma da vila deve seguir a função de seus habitantes.

* **Geração Orientada a Agentes:** O mapa é o resultado final de uma simulação onde cidadãos (NPCs) com profissões, rotinas e relações sociais "exigem" certas estruturas. Se a simulação determina que há muitos fazendeiros, o mapa gerado terá mais fazendas e granjas; se há um foco militar, haverá quartéis e paliçadas.  
* **Interatividade e Zoom:** O software permite um nível de detalhe que vai do layout geral da vila até o interior de edifícios individuais. Isso satisfaz o requisito de "mapa local" em múltiplos níveis de abstração.  
* **Ambiente Natural:** O gerador posiciona a vila em contextos geográficos variados (costa, floresta, montanha), ajustando a paleta visual e os recursos disponíveis (ex: docas em vilas costeiras, madeireiras em vilas de floresta), integrando o assentamento à "floresta" ou "trilha" requisitada.

### **3\. Donjon: A Abordagem Funcional e Esquemática**

A plataforma **Donjon** 4, venerável no campo de RPG, oferece geradores de cidades e vilas ("Random Town Generator") que priorizam a utilidade imediata para Mestres de Jogo sobre a estética visual moderna.

* **Estética Esquemática:** Os mapas gerados assemelham-se a plantas baixas técnicas ou esboços antigos. Eles mostram claramente a disposição de muralhas, ruas e edifícios principais, mas abstraem a "floresta" e as "trilhas" externas em representações simbólicas ou textuais.  
* **Riqueza de Metadados:** Onde o Donjon brilha é na geração de *conteúdo* para o mapa. Juntamente com o layout gráfico, ele fornece listas de NPCs, rumores locais, nomes de tavernas e inventários de lojas. Para um usuário que precisa de uma vila "jogável" instantaneamente, o Donjon cria a infraestrutura narrativa que acompanha o mapa físico.

### **Comparativo de Geradores de Assentamentos**

| Característica | Watabou (Village Gen.) | Fantasy Town Generator | Donjon (Town Gen.) |
| :---- | :---- | :---- | :---- |
| **Foco Principal** | Geometria, Layout Visual, Estética | Simulação Social, Demografia, Interatividade | Utilidade Rápida, Metadados, Texto |
| **Representação de Vila** | Excelente (Formas orgânicas, campos) | Excelente (Baseada em população real) | Bom (Esquemático, funcional) |
| **Representação de Floresta** | Abstrata (Manchas de árvores, polígonos) | Contextual (Bioma define o cenário) | Limitada (Geralmente ausente ou simbólica) |
| **Representação de Trilhas** | Alta (Estradas orgânicas, conexões) | Alta (Ruas detalhadas) | Média (Ruas principais apenas) |
| **Tecnologia** | Haxe/OpenFL (Vetorial) | Web/Simulação de Agentes | HTML5/Gerador de Imagem Server-Side |

## ---

**Parte II: O Domínio Selvagem: Geradores de Florestas, Terrenos e Ecossistemas**

O requisito de "florestas" e "trilhas" em um mapa local exige uma classe diferente de software. Aqui, a lógica de arquitetura urbana dá lugar à lógica de sistemas naturais: hidrologia, erosão e biomas.

### **1\. Mapgen4: A Referência em Simulação de Terreno Selvagem**

O **Mapgen4**, desenvolvido por Red Blob Games 6, é indiscutivelmente a ferramenta tecnicamente mais avançada para a criação de ambientes naturais procedurais acessíveis via web. Embora capaz de gerar mapas mundiais, sua arquitetura de dados permite um zoom e detalhamento que cobre perfeitamente a escala "local selvagem" (uma região de floresta ou vale).

* **Dual Mesh e Voronoi:** Ao contrário de mapas baseados em *tiles* (quadrados), o Mapgen4 utiliza uma estrutura de dados de malha dupla (polígonos de Voronoi \+ triangulação de Delaunay). Isso permite representar a curvatura de rios, a linha costeira e as bordas de florestas com uma suavidade natural impossível em grids tradicionais.6  
* **Hidrologia como Gerador de Trilhas:** O Mapgen4 simula o fluxo de água de forma realista. A água da chuva cai, acumula-se em bacias de drenagem e flui para o mar. Em mapas de natureza, os leitos de rios secos ou as margens de rios ativos são as "trilhas" naturais mais comuns. A visualização do software permite identificar claramente esses caminhos naturais.  
* **Biomas Dinâmicos:** O software calcula a umidade e a temperatura para cada célula da malha. Onde há umidade suficiente e temperatura amena, ele gera "florestas". O usuário pode interagir com o mapa em tempo real ("pintando" umidade ou elevação), e o sistema regenera instantaneamente a vegetação. Isso permite criar especificamente um "mapa de floresta densa com uma clareira no centro" manipulando os parâmetros de chuva localmente.7  
* **Estilo Visual "Hand-Drawn":** A renderização do Mapgen4 imita o estilo de mapas de fantasia desenhados à mão, com montanhas em perspectiva e árvores individuais ou aglomeradas, tornando-o ideal para visualizar a região selvagem ao redor de uma vila.

### **2\. Perilous Shores: Cartografia Regional e Exploração**

Complementando os geradores de cidades, o **Perilous Shores** de Watabou 8 foca na escala intermediária: a região de aventura.

* **O Hexágono como Unidade Local:** Utiliza uma grade hexagonal disfarçada para gerar regiões costeiras. Cada hexágono pode conter um tipo de terreno específico (floresta, pântano, colina).  
* **Florestas Nomeadas e Trilhas:** O gerador cria explicitamente entidades geográficas nomeadas. Uma grande mancha verde não é apenas "floresta", mas "Bosque dos Sussurros". Além disso, ele gera rotas marítimas e terrestres pontilhadas (trilhas) que conectam pontos de interesse, satisfazendo diretamente o requisito de mostrar caminhos de viagem.  
* **Interoperabilidade:** Um recurso poderoso é a capacidade de "clicar" em um ícone de assentamento no Perilous Shores e ser levado ao gerador de cidades/vilas correspondente, criando uma ponte perfeita entre o mapa selvagem (com florestas e trilhas) e o mapa urbano.

### **3\. TerraForgePro e Scripts Python: Geração Personalizada**

Para usuários com inclinação técnica, bibliotecas e scripts como **TerraForgePro** 11 e implementações em Python 12 oferecem controle total sobre a geração de terrenos.

* **Ruído de Perlin e Simplex:** A base matemática para gerar florestas "realistas" em código é o ruído (noise). Como explicado nos tutoriais analisados 12, múltiplas camadas (oitavas) de ruído são sobrepostas.  
  * *Elevação:* Uma camada de ruído define onde estão as colinas.  
  * *Umidade:* Outra camada define onde chove.  
  * *Bioma:* A intersecção (Alta Umidade \+ Temperatura Média) gera a "Floresta".  
* **Aplicação em Mapas Locais:** Desenvolvedores podem usar scripts simples para gerar uma matriz onde 1 representa uma árvore e 0 representa uma trilha, criando mapas de batalha de floresta densa (dungeon crawl na selva) usando bibliotecas como pygame ou matplotlib para visualização.13

## ---

**Parte III: O Nível Tático: Battlemaps e Masmorras (Micro-Local)**

Quando a consulta do usuário refere-se a um mapa "com trilhas", pode estar implicando um mapa tático de batalha (battlemap), onde a posição de cada árvore e a largura da trilha importam para o movimento de miniaturas (grid de 1,5m ou 5ft).

### **1\. Dungeon Scrawl: O Desenho Tático "Old School"**

O **Dungeon Scrawl** 15 destaca-se como uma ferramenta híbrida. Embora seja uma ferramenta de desenho, possui algoritmos procedurais embutidos que facilitam a criação de mapas locais naturais.

* **Geradores de Caverna/Labirinto:** O usuário pode selecionar uma área e aplicar um algoritmo de geração procedural (geralmente autômatos celulares ou crescimento de labirinto) para preencher essa área com paredes de caverna ou vegetação densa intransponível.  
* **Estilo Visual:** Famoso pelo estilo hachurado (cross-hatching) que emula o desenho à mão clássico de módulos de D\&D antigos. É ideal para criar rapidamente o layout de uma "trilha na floresta" onde a clareira é o foco do combate.

### **2\. One Page Dungeon: A Abordagem de Grafos**

O **One Page Dungeon** 16, também de Watabou, opera numa lógica de grafos (nós e arestas). Embora o nome diga "Dungeon" (Masmorra), a abstração geométrica permite que ele represente qualquer complexo de áreas conectadas.

* **Interpretação Local:** Um "corredor" pode ser interpretado visualmente como uma "trilha na floresta", e uma "sala" como uma "clareira". A geometria de árvore (ramificações) usada pelo algoritmo 16 é análoga a caminhos naturais que se dividem.  
* **Notas Procedurais:** O gerador preenche o mapa com descrições de conteúdo, o que pode ser recontextualizado para ambientes externos (ex: "sala com armadilha" torna-se "clareira com areia movediça").

### **3\. Ferramentas Comerciais de Alta Fidelidade (DungeonFog, Dungeon Alchemist)**

Para o nível mais alto de detalhe visual (luzes, texturas realistas), ferramentas como **DungeonFog** 17 e **Dungeon Alchemist** 18 utilizam algoritmos avançados, muitas vezes assistidos por IA.

* **Pincéis Procedurais:** No DungeonFog, o usuário não precisa colocar cada árvore individualmente. Ele usa um "pincel de floresta" que espalha árvores, pedras e arbustos organicamente enquanto arrasta o mouse, usando algoritmos de dispersão (scattering) que evitam sobreposições não naturais.  
* **Geração Assistida por IA (Dungeon Alchemist):** Esta ferramenta revolucionou o mercado ao usar IA para povoar salas e áreas. O usuário desenha um quadrado e diz "Floresta"; a IA preenche o espaço com árvores, cria uma trilha de terra no meio, adiciona iluminação filtrada pelas folhas e até coloca fauna local.18 Isso atende perfeitamente ao requisito de criar um mapa local completo (vila, floresta, trilha) em segundos com qualidade visual de videogame.

## ---

**Parte IV: Análise Algorítmica e Bibliotecas de Desenvolvimento**

Para compreender as limitações e potenciais dessas ferramentas, devemos examinar os blocos de construção fundamentais disponíveis para desenvolvedores que desejam criar soluções próprias. A pesquisa identificou bibliotecas críticas e os algoritmos que elas implementam.

### **1\. rot.js e a Web Procedural**

A biblioteca **rot.js** 19 é a espinha dorsal de muitos geradores de mapas baseados em navegador. Escrita em TypeScript/JavaScript, ela fornece implementações prontas de algoritmos essenciais.

* **Autômatos Celulares (ROT.Map.Cellular):** Este é o algoritmo definitivo para gerar **florestas** e **cavernas** em escala tática.  
  * *Mecanismo:* O algoritmo inicializa um grid com ruído aleatório (árvores/paredes e espaço vazio). Em seguida, aplica regras de "nascimento" e "sobrevivência" repetidamente (ex: se uma célula vazia tem 5 vizinhos árvores, ela vira árvore; se uma árvore tem menos de 2 vizinhos, ela morre/vira clareira).  
  * *Resultado:* Isso cria formas orgânicas, aglomerados naturais de vegetação e clareiras irregulares, simulando muito bem a distribuição de uma floresta densa.20  
* **Geração de Masmorras (ROT.Map.Dungeon):** Utiliza escavação de salas e corredores, ideal para gerar as estruturas subterrâneas ou porões dentro de um mapa de vila.  
* **Sistema de Ruído e RNG:** O rot.js inclui geradores de números aleatórios semeáveis (ROT.RNG), permitindo que um mapa complexo seja recriado exatamente apenas compartilhando uma "seed" (semente textual).22

### **2\. libtcod e a Tradição Roguelike**

A biblioteca **libtcod** 23, frequentemente usada com C++ ou Python, oferece ferramentas robustas para geração de terrenos baseada em altura (heightmaps).

* **Mapas de Altura e Biomas:** Tutoriais indicam o uso do *toolkit* de ruído da libtcod para gerar mapas de altura. Aplicando limiares a esses valores (ex: altura \< 0.2 \= água; altura \> 0.8 \= neve), desenvolvedores criam a base geográfica para mapas locais.  
* **Árvores Binárias de Partição (BSP):** A libtcod facilita o uso de BSP para dividir espaços. Isso é frequentemente usado para gerar o layout de **vilas** ou edifícios grandes, subdividindo um retângulo grande (a cidade) em retângulos menores (quarteirões) e depois em lotes individuais.26

### **3\. Algoritmos Específicos de Natureza**

A pesquisa destacou algoritmos que não dependem de uma biblioteca única, mas são conceitos universais na geração de mapas locais naturais:

* **Árvores L-System (Lindenmayer Systems):** Embora primariamente usados para gerar a geometria de uma única planta, a lógica de ramificação dos L-Systems é aplicada para gerar redes de rios e, por extensão, redes de **trilhas** que se bifurcam em uma floresta.27  
* **Caminhada Aleatória (Drunkard's Walk):** Um algoritmo simples onde um agente "bêbado" caminha aleatoriamente por um grid. É excelente para escavar **trilhas** sinuosas e imperfeitas dentro de uma floresta gerada por autômatos celulares, garantindo que haja um caminho conectando o ponto A ao ponto B.28

## ---

**Parte V: Lacunas, Integração e Fluxo de Trabalho**

Nenhum software único identificado na pesquisa satisfaz *perfeitamente* todos os requisitos (Vila detalhada \+ Floresta densa \+ Trilhas navegáveis) em um único clique com a mesma profundidade. A solução ideal reside na integração de ferramentas, um conceito fortemente apoiado pela interoperabilidade dos dados (JSON, SVG).

### **O Problema das Trilhas**

Uma lacuna identificada é a geração explícita de "trilhas" em mapas de batalha de floresta.

* *Geradores de Vila* criam ruas, mas não trilhas selvagens complexas.  
* *Geradores de Floresta (Mapgen4)* criam a topografia para trilhas, mas não desenham o caminho tático (grid).  
* *Solução:* O uso de ferramentas de pintura sobre o gerador (como no Dungeon Scrawl ou editores de imagem) é frequentemente necessário para definir a "trilha" lógica sobre o terreno procedural gerado. Alternativamente, algoritmos de "custo de terreno" (Pathfinding) podem ser rodados sobre o mapa gerado para traçar a rota ideal, que se torna a trilha visual.

### **Fluxo de Trabalho Recomendado: Do Macro ao Micro**

Com base na capacidade de exportação e integração 10, um fluxo de trabalho profissional para criar o mapa local solicitado seria:

1. **Contexto Regional:** Gerar a região no **Perilous Shores** ou **Azgaar**. Identificar uma área de floresta próxima a um rio. (Satisfaz: Localização da Floresta).  
2. **O Assentamento:** Usar o **Village Generator (Watabou)**. Exportar o mapa da vila. (Satisfaz: Vila).  
3. **A Região Selvagem:** Usar o **Mapgen4** para visualizar a topografia 3D ao redor da vila, definindo onde ficam as colinas e a densidade da floresta. (Satisfaz: Floresta/Relevo).  
4. **O Encontro Tático (Trilha):** Para um combate na estrada entre a vila e a floresta, importar o layout ou desenhar no **Dungeon Scrawl** ou **Dungeon Alchemist**, usando autômatos celulares para gerar a densidade de árvores nas bordas e deixando o centro livre para a trilha. (Satisfaz: Trilhas/Battlemap).

### **Tabela de Capacidades por Escala**

| Software | Escala | Vilas | Florestas | Trilhas | Formato de Saída |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **Watabou Village Gen.** | Local (Assentamento) | **Excelente** (Orgânico, detalhado) | Abstrato (Polígonos) | **Excelente** (Ruas/Estradas) | SVG, PNG, JSON |
| **Mapgen4** | Local/Regional (Natureza) | Baixo (Pontos abstratos) | **Excelente** (Biomas, Hidrologia) | Implícito (Rios, Vales) | PNG, 3D Render |
| **Fantasy Town Gen.** | Local (Assentamento) | **Excelente** (Simulação social) | Contextual (Arredores) | Bom (Layout urbano) | Interativo, Imagem |
| **Dungeon Alchemist** | Micro (Tático/Batalha) | **Excelente** (Interiores 3D) | **Excelente** (Vegetação 3D) | **Excelente** (Caminhos detalhados) | VTT (Foundry, etc), Imagem |
| **Dungeon Scrawl** | Micro (Tático/Batalha) | Bom (Layout desenhado) | Bom (Via algoritmos ou assets) | Manual/Assistido | PNG, Exporte VTT |
| **Perilous Shores** | Regional | Médio (Ícones) | Bom (Regiões nomeadas) | **Excelente** (Rotas de viagem) | SVG, PNG, JSON |

## ---

**Conclusão**

A criação de um mapa local contendo vilas, florestas e trilhas é plenamente viável com o conjunto de softwares analisados, embora exija a seleção da ferramenta correta para a escala desejada.

Para a representação imediata e estética de **vilas**, o **Village Generator de Watabou** permanece insuperável em sua capacidade de criar layouts orgânicos e verossímeis instantaneamente. Para a representação de **florestas e terrenos**, o **Mapgen4** oferece a melhor simulação bio-geográfica, criando ambientes que "fazem sentido" hidrologicamente. Para o detalhamento tático de **trilhas** e encontros de combate, ferramentas modernas como **Dungeon Alchemist** ou a aplicação de algoritmos de autômatos celulares via **rot.js** e **Dungeon Scrawl** são as soluções definitivas.

A tendência futura aponta para uma maior fusão dessas escalas, onde a simulação demográfica (Fantasy Town Generator) informará a erosão do terreno (Mapgen4) e a decoração tática (Dungeon Alchemist) em um único pipeline contínuo, mas, por enquanto, o domínio dessas ferramentas especializadas é o caminho para a cartografia procedural de excelência.

### **Referências Cruzadas de Software e Bibliotecas**

* **Ecossistema Watabou:** 1  
* **Simulação de Natureza (Mapgen4):** 6  
* **Simulação de Assentamentos (Azgaar, Fantasy Town, Donjon):** 32  
* **Mapeamento Tático e Comercial:** 17  
* **Bibliotecas e Algoritmos de Código:** 12

#### **Referências citadas**

1. Medieval Fantasy City Generator by watabou \- Itch.io, acessado em janeiro 5, 2026, [https://watabou.itch.io/medieval-fantasy-city-generator](https://watabou.itch.io/medieval-fantasy-city-generator)  
2. Village Generator by watabou, acessado em janeiro 5, 2026, [https://watabou.itch.io/village-generator](https://watabou.itch.io/village-generator)  
3. Fantasy Town Generator, acessado em janeiro 5, 2026, [https://www.fantasytowngenerator.com/](https://www.fantasytowngenerator.com/)  
4. donjon; RPG Tools, acessado em janeiro 5, 2026, [https://donjon.bin.sh/](https://donjon.bin.sh/)  
5. Fantasy Town Generator \- Donjon, acessado em janeiro 5, 2026, [https://donjon.bin.sh/fantasy/town/](https://donjon.bin.sh/fantasy/town/)  
6. redblobgames/mapgen4: Mapgen4 procedural wilderness map generator \- GitHub, acessado em janeiro 5, 2026, [https://github.com/redblobgames/mapgen4](https://github.com/redblobgames/mapgen4)  
7. Mapgen4 \- Red Blob Games, acessado em janeiro 5, 2026, [https://www.redblobgames.com/maps/mapgen4/](https://www.redblobgames.com/maps/mapgen4/)  
8. watabou \- itch.io, acessado em janeiro 5, 2026, [https://watabou.itch.io/](https://watabou.itch.io/)  
9. Watabou's Procgen Arcana: Realm, acessado em janeiro 5, 2026, [https://watabou.github.io/realm.html](https://watabou.github.io/realm.html)  
10. Perilous Shores by watabou \- Itch.io, acessado em janeiro 5, 2026, [https://watabou.itch.io/perilous-shores](https://watabou.itch.io/perilous-shores)  
11. TerraForgePro — Procedural Map Generator Code Library (Biome, Island, Dungeon) for Python \- CodeQuest, acessado em janeiro 5, 2026, [https://codequest3.gumroad.com/l/fgoaey](https://codequest3.gumroad.com/l/fgoaey)  
12. How to Generate a Procedural Elevation Map with Python | by CodeQuest \- Medium, acessado em janeiro 5, 2026, [https://medium.com/@codequest4/how-to-generate-a-procedural-elevation-map-with-python-a8fe1f64ece5](https://medium.com/@codequest4/how-to-generate-a-procedural-elevation-map-with-python-a8fe1f64ece5)  
13. GitHub \- Eeman1113/Procedural\_Generation\_Python, acessado em janeiro 5, 2026, [https://github.com/Eeman1113/Procedural\_Generation\_Python](https://github.com/Eeman1113/Procedural_Generation_Python)  
14. buxtonpaul/dungeontools: Python based tools for generating and rendering a dungeon map, acessado em janeiro 5, 2026, [https://github.com/buxtonpaul/dungeontools](https://github.com/buxtonpaul/dungeontools)  
15. mathias-brandewinder/DungeonScrawlVault: RPG maps using Dungeon Scrawl \- GitHub, acessado em janeiro 5, 2026, [https://github.com/mathias-brandewinder/DungeonScrawlVault](https://github.com/mathias-brandewinder/DungeonScrawlVault)  
16. One Page Dungeon by watabou \- Itch.io, acessado em janeiro 5, 2026, [https://watabou.itch.io/one-page-dungeon](https://watabou.itch.io/one-page-dungeon)  
17. DUNGEONFOG | Free RPG Battle map editor for D\&D, acessado em janeiro 5, 2026, [https://www.dungeonfog.com/](https://www.dungeonfog.com/)  
18. Dungeon Alchemist | Amazing Maps in Seconds, acessado em janeiro 5, 2026, [https://www.dungeonalchemist.com/](https://www.dungeonalchemist.com/)  
19. ondras/rot.js: ROguelike Toolkit in JavaScript. Cool dungeon-related stuff, interactive manual, documentation, tests\! \- GitHub, acessado em janeiro 5, 2026, [https://github.com/ondras/rot.js/](https://github.com/ondras/rot.js/)  
20. liam-ilan/forest-generation-cellular-automata \- GitHub, acessado em janeiro 5, 2026, [https://github.com/liam-ilan/forest-generation-cellular-automata](https://github.com/liam-ilan/forest-generation-cellular-automata)  
21. Cellular Automata \- Excalibur.js, acessado em janeiro 5, 2026, [https://excaliburjs.com/blog/Cellular%20Automata/](https://excaliburjs.com/blog/Cellular%20Automata/)  
22. rot.js interactive manual, acessado em janeiro 5, 2026, [http://ondras.github.io/rot.js/manual/\#rng](http://ondras.github.io/rot.js/manual/#rng)  
23. Forest Map Maker for RPGs \- Dungeons and Divisors \- YouTube, acessado em janeiro 5, 2026, [https://www.youtube.com/watch?v=slbK3aqm5PY](https://www.youtube.com/watch?v=slbK3aqm5PY)  
24. python and libtcod: generating terrain using perlin noise \- Stack Overflow, acessado em janeiro 5, 2026, [https://stackoverflow.com/questions/16406181/python-and-libtcod-generating-terrain-using-perlin-noise](https://stackoverflow.com/questions/16406181/python-and-libtcod-generating-terrain-using-perlin-noise)  
25. Creating/Importing A Custom Map in Python using Libtcod? \- Stack Overflow, acessado em janeiro 5, 2026, [https://stackoverflow.com/questions/27750977/creating-importing-a-custom-map-in-python-using-libtcod](https://stackoverflow.com/questions/27750977/creating-importing-a-custom-map-in-python-using-libtcod)  
26. Adrian104/Dungeon-Generator: Free and open-source BSP-based procedural 2D dungeon map generator. \- GitHub, acessado em janeiro 5, 2026, [https://github.com/Adrian104/Dungeon-Generator](https://github.com/Adrian104/Dungeon-Generator)  
27. Algorithms for procedural generation and display of trees \- ResearchGate, acessado em janeiro 5, 2026, [https://www.researchgate.net/publication/334427060\_Algorithms\_for\_procedural\_generation\_and\_display\_of\_trees](https://www.researchgate.net/publication/334427060_Algorithms_for_procedural_generation_and_display_of_trees)  
28. Notes on Procedural Map Generation Techniques \- Christian Mills, acessado em janeiro 5, 2026, [https://christianjmills.com/posts/procedural-map-generation-techniques-notes/](https://christianjmills.com/posts/procedural-map-generation-techniques-notes/)  
29. If you like world-building you can generate fantasy maps with ChatGPT and Azgaar map generator \- Reddit, acessado em janeiro 5, 2026, [https://www.reddit.com/r/ChatGPT/comments/1k7p7gy/if\_you\_like\_worldbuilding\_you\_can\_generate/](https://www.reddit.com/r/ChatGPT/comments/1k7p7gy/if_you_like_worldbuilding_you_can_generate/)  
30. I Built Complete Azgaar → Unreal Engine Integration | Fantasy Maps to Playable Game Worlds : r/FantasyMapGenerator \- Reddit, acessado em janeiro 5, 2026, [https://www.reddit.com/r/FantasyMapGenerator/comments/1oegy1t/i\_built\_complete\_azgaar\_unreal\_engine\_integration/](https://www.reddit.com/r/FantasyMapGenerator/comments/1oegy1t/i_built_complete_azgaar_unreal_engine_integration/)  
31. Perilous Icons by watabou \- Itch.io, acessado em janeiro 5, 2026, [https://watabou.itch.io/icons](https://watabou.itch.io/icons)  
32. Azgaar/Fantasy-Map-Generator: Web application ... \- GitHub, acessado em janeiro 5, 2026, [https://github.com/Azgaar/Fantasy-Map-Generator](https://github.com/Azgaar/Fantasy-Map-Generator)  
33. Polygonal Map Generation for Games \- Stanford, acessado em janeiro 5, 2026, [http://www-cs-students.stanford.edu/\~amitp/game-programming/polygon-map-generation/](http://www-cs-students.stanford.edu/~amitp/game-programming/polygon-map-generation/)  
34. Cellular Automata \- MCell, acessado em janeiro 5, 2026, [https://mcell.ca/pages/ca.html](https://mcell.ca/pages/ca.html)  
35. The Cellular Automaton Method for Cave Generation \- Math ∩ Programming, acessado em janeiro 5, 2026, [https://www.jeremykun.com/2012/07/29/the-cellular-automaton-method-for-cave-generation/](https://www.jeremykun.com/2012/07/29/the-cellular-automaton-method-for-cave-generation/)  
36. Procedural Forest Generation \- The ramblings of Wesley Kerr, acessado em janeiro 5, 2026, [https://www.wesley-kerr.com/forest/](https://www.wesley-kerr.com/forest/)