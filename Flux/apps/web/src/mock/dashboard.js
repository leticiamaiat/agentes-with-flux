export const mockDashboardStats = [
  { id: "1", label: "Aulas concluídas", value: 24, icon: "check-circle", change: "+3 esta semana" },
  { id: "2", label: "Horas de estudo", value: 47, icon: "clock", change: "+5h esta semana" },
  { id: "3", label: "Sequência atual", value: 7, icon: "flame", change: "7 dias seguidos" },
  { id: "4", label: "Pontos acumulados", value: 1280, icon: "star", change: "+120 esta semana" },
];

export const mockProgressData = [
  { day: "Seg", minutes: 45 },
  { day: "Ter", minutes: 30 },
  { day: "Qua", minutes: 60 },
  { day: "Qui", minutes: 20 },
  { day: "Sex", minutes: 75 },
  { day: "Sáb", minutes: 50 },
  { day: "Dom", minutes: 35 },
];

export const mockRecentActivity = [
  {
    id: "1",
    action: "Concluiu aula",
    item: "React Hooks — useState e useEffect",
    time: "2 horas atrás",
    icon: "play-circle",
  },
  {
    id: "2",
    action: "Leu artigo",
    item: "Design Thinking aplicado à Educação",
    time: "4 horas atrás",
    icon: "file-text",
  },
  {
    id: "3",
    action: "Conversa com iVibe",
    item: "Tirou 5 dúvidas sobre JavaScript",
    time: "ontem",
    icon: "message-circle",
  },
  {
    id: "4",
    action: "Conquista desbloqueada",
    item: "7 dias consecutivos de estudo",
    time: "ontem",
    icon: "trophy",
  },
];

export const mockLearningPath = [
  { id: "1", title: "Fundamentos de JavaScript", progress: 100, total: 10, completed: 10 },
  { id: "2", title: "React do Zero ao Avançado", progress: 60, total: 20, completed: 12 },
  { id: "3", title: "Node.js & APIs REST", progress: 20, total: 15, completed: 3 },
  { id: "4", title: "Banco de Dados com PostgreSQL", progress: 0, total: 12, completed: 0 },
];

export const dashboardData = {
  userStats: {
    xp: 12450,
    xpNext: 15000,
    level: "Ouro 5",
    levelNext: "Ouro 6",
    score: 12450,
    interactions: 842,
    salesGrowth: "+15,4%"
  },
  interactionsChart: [
    { d: "Seg", v: 60 }, { d: "Ter", v: 80 }, { d: "Qua", v: 55 },
    { d: "Qui", v: 90 }, { d: "Sex", v: 70 }, { d: "Sab", v: 95 },
    { d: "Dom", v: 75 },
  ],
  salesChart: [
    { d: "Seg", v: 30 }, { d: "Ter", v: 45 }, { d: "Qua", v: 40 },
    { d: "Qui", v: 55 }, { d: "Sex", v: 65 }, { d: "Sab", v: 80 },
    { d: "Dom", v: 95 },
  ]
};