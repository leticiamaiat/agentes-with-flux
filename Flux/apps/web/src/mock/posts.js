export const mockPosts = [
  {
    id: "1",
    title: "Como se preparar mais para uma venda",
    impact: 15,
    modality: "online",
    tags: ["Técnica de Vendas"],
    coverImage: "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
    publishedAt: "há 2 horas",
    readTime: "5 min leitura",
    likes: 1200,
    content: `A preparação é o divisor de águas entre um vendedor comum e um mestre da persuasão. No mercado atual, onde a informação está ao alcance de todos, chegar para uma reunião sabendo apenas o básico sobre o seu produto já não é mais suficiente.

## A Psicologia do Consumidor

Antes de abrir sua apresentação, entenda quem está do outro lado. Quais são as dores reais que esse cliente enfrenta no dia a dia? A venda técnica foca no "como", mas a venda de impacto foca no "porquê". Prepare-se mapeando as objeções antes mesmo delas serem formuladas.

## Dados e Prova Social

Não prometa resultados, mostre-os. Leve estudos de caso que se assemelhem ao cenário do seu prospecto. Quando você demonstra conhecimento profundo sobre o nicho do cliente, a confiança é estabelecida instantaneamente.

## O Roteiro Flexível

Prepare um roteiro, mas nunca seja escravo dele. O vendedor que ouve mais do que fala descobre informações valiosas que transformam uma reunião comum em um fechamento.`,
    author: "Reframe Learning",
  },
  {
    id: "2",
    title: "A importância do follow-up na conversão",
    impact: 25,
    modality: "offline",
    tags: ["Gestão de Vendas"],
    coverImage: "https://images.unsplash.com/photo-1556761175-5973dc0f32e7?w=800&q=80",
    publishedAt: "há 1 dia",
    readTime: "6 min leitura",
    likes: 843,
    content: `A maioria das vendas não acontece no primeiro contato. Estudos mostram que 80% das negociações exigem cinco ou mais follow-ups para serem concluídas — e ainda assim, a maioria dos vendedores desiste após o segundo.

## Por Que o Follow-up É Ignorado

O medo da rejeição é o principal inimigo do follow-up. Vendedores interpretam o silêncio do cliente como desinteresse, quando na maioria das vezes é apenas falta de prioridade momentânea.

## Cadência Inteligente

Crie uma cadência com intervalos estratégicos: 1 dia, 3 dias, 1 semana, 2 semanas. Em cada contato, agregue algo novo — um artigo relevante, um dado do mercado, uma solução para uma dor mencionada anteriormente.

## Canais Múltiplos

Não limite o follow-up ao e-mail. WhatsApp, LinkedIn e até uma ligação rápida podem ser o canal que seu prospect prefere. Diversifique e observe onde ele responde melhor.`,
    author: "Reframe Learning",
  },
  {
    id: "3",
    title: "Análise de concorrência para se destacar",
    impact: 30,
    modality: "hibrido",
    tags: ["Concorrência"],
    coverImage: "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=800&q=80",
    publishedAt: "há 3 dias",
    readTime: "7 min leitura",
    likes: 562,
    content: `Conhecer seus concorrentes é tão importante quanto conhecer seus próprios clientes. Empresas que monitoram ativamente o mercado têm 2x mais chances de identificar oportunidades antes da concorrência.

## Como Mapear o Cenário

Comece listando os 5 principais concorrentes diretos. Para cada um, analise: posicionamento de marca, faixa de preço, pontos fortes percebidos pelo mercado e lacunas nas avaliações de clientes.

## Encontrando o Espaço Branco

O verdadeiro ouro da análise competitiva está nas reclamações dos clientes da concorrência. Leia avaliações negativas no Google, Reclame Aqui e redes sociais — elas revelam as dores que nenhum player está resolvendo bem.

## Transformando em Proposta de Valor

Use os dados coletados para refinar sua comunicação. Se o concorrente é lento no suporte, seja rápido. Se ele é genérico, seja específico. Diferenciação real nasce de entendimento profundo do mercado.`,
    author: "Reframe Learning",
  },
  {
    id: "4",
    title: "Gatilhos mentais que fecham vendas",
    impact: 40,
    modality: "online",
    tags: ["Técnica de Vendas", "Persuasão"],
    coverImage: "https://images.unsplash.com/photo-1559526324-4b87b5e36e44?w=800&q=80",
    publishedAt: "há 5 dias",
    readTime: "8 min leitura",
    likes: 1780,
    content: `A psicologia da decisão pode ser sua maior aliada — ou sua maior adversária. Entender como o cérebro humano decide é o que separa vendedores medianos de consultores de alto impacto.

## Escassez e Urgência

Disponibilidade limitada gera urgência real. Mas atenção: escassez falsa destrói credibilidade. Use apenas quando for verdadeiro — vagas limitadas, condições por tempo determinado, estoques reais.

## Prova Social

Somos seres sociais e buscamos validação nas escolhas alheias. Depoimentos, casos de sucesso e números concretos ("mais de 500 empresas confiam em nós") reduzem o risco percebido na decisão de compra.

## Autoridade

Demonstre expertise antes de pedir a venda. Conteúdo educativo, certificações, cases detalhados e dados de mercado posicionam você como referência — e referências não precisam convencer, apenas apresentar.

## Reciprocidade

Entregue valor genuíno antes de pedir algo em troca. Um diagnóstico gratuito, um insight exclusivo ou um conteúdo personalizado criam uma sensação natural de reciprocidade no prospect.`,
    author: "Reframe Learning",
  },
];

export const getPostById = (id) => mockPosts.find((p) => p.id === id);