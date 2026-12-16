# V21 — Developer Interface

## Identidade

Uma identidade editorial de engenharia: um painel de operação compacto, grafite, com um único acento verde-lima e um monograma de pixels V21 original. Não é um clone de outro perfil nem uma reprodução da interface do GitHub. O monograma substitui qualquer retrato: nenhuma fotografia pessoal foi fornecida.

### Tokens

| Uso | Cor |
|---|---|
| Fundo dos SVGs | `#10161A` |
| Módulos | `#192229` |
| Contorno | `#38484E` |
| Texto principal | `#F3F5EE` |
| Texto secundário | `#ABBBC0` |
| Acento principal | `#C6F174` |
| Acentos de projetos (pontuais) | `#F3BB78`, `#8ED1DC` |

Tipografia: sans-serif do sistema para nome e títulos; família monoespaçada do sistema para labels técnicos. Não há fontes externas, JavaScript em SVG, filtros pesados, ilustrações copiadas, estatísticas inventadas, gradientes ou sons. Grid modular e cantos discretos reforçam a estética de terminal. O texto profissional, os links e títulos essenciais também existem no Markdown nativo.

## Componentes

- `hero.svg` / `hero-mobile.svg`: identidade, nome, função, localização e monograma em matriz de 5 × 7 pixels. O desktop divide informação e símbolo; o mobile empilha os elementos.
- `history.svg` / `history-mobile.svg`: trajetória conceitual inspirada em `git log --graph --oneline`, sem hashes falsos ou datas inventadas.
- `stack.svg` / `stack-mobile.svg`: módulos com ícones originais feitos de traços geométricos; a lista nativa distingue experiência, prática e aprendizagem.
- `projects/*.svg`: três cards clicáveis com links reais no Markdown. O código de projetos privados não é vinculado; somente o destino público de V21 Lab, autorizado no pedido, é exibido.
- `activity/public*.svg`: inventário público com data de referência. O gráfico nativo de contribuições continua disponível no GitHub; não se deduz senioridade de contagens ou linguagens.
- `footer.svg`: assinatura visual.

## Responsividade e temas

A técnica usa `<picture>` / `<source media="(max-width: 560px)">` com um `<img>` de fallback. O painel escuro é intencional e autocontido, com texto e borda próprios tanto no tema claro como no escuro. As dimensões e `viewBox` mantêm escala proporcional. O Markdown permanece legível mesmo quando uma imagem falha. Em GitHub: confirmar o suporte à variante por largura e à transformação de `srcset` relativo na branch de teste; a documentação oficial exemplifica `picture` para temas, mas o comportamento exato deste breakpoint não foi validado ao vivo.

Há uma única animação CSS de opacidade, de 2,8 s e uma repetição, em um traço não essencial no hero. Ela respeita `prefers-reduced-motion` dentro do SVG. Onde a CSS for ignorada, a composição permanece estática. Sem loop contínuo, flashing ou atividade falsa.

## Princípios de conteúdo

Sem e-mail pessoal, sem dados de clientes, sem gênero/idade/salário, sem retrato fictício, sem projetos privados não autorizados. A formação mantém “conclusão prevista” até confirmação. Os projetos públicos são identificados pelo tipo real. Não chamar o desenvolvedor de sênior nem sugerir fluência em inglês. A seção em inglês é resumo escrito, não certificado de proficiência.
