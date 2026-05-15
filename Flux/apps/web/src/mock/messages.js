export const mockMessages = [
  {
    id: "1",
    role: "assistant",
    content: "Olá, como posso ajudá-lo?",
    timestamp: new Date(Date.now() - 60000 * 5).toISOString(),
  },
];

export const mockBotResponses = [
  "Ótima pergunta! Posso te ajudar com isso. Vamos explorar esse tema juntos.",
  "Interessante! Com base no que você disse, aqui está o que precisa saber...",
  "Claro! Esse é um conceito fundamental. Deixa eu explicar de forma simples.",
  "Entendido! Para aprender isso de forma eficiente, recomendo começar pelos fundamentos.",
  "Excelente dúvida! Muitas pessoas têm essa mesma dificuldade. Veja como resolver:",
  "Com certeza posso ajudar! Vamos abordar isso passo a passo.",
  "Boa pergunta! Existem algumas abordagens para isso. Deixa eu te mostrar as melhores.",
];

export const getRandomBotResponse = () => {
  return mockBotResponses[Math.floor(Math.random() * mockBotResponses.length)];
};