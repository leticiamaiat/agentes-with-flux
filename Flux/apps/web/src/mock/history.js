export const mockFolders = [
  { id: 1, name: "Vendas Rio de janeiro" },
  { id: 2, name: "Vendas São Paulo" },
];

export const mockHistory = [
  // Soltos (sem pasta)
  { id: 101, folderId: null, title: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Quisque..." },
  { id: 102, folderId: null, title: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Quisque..." },
  { id: 103, folderId: null, title: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Quisque..." },
  // Na pasta RJ
  { id: 104, folderId: 1, title: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Quisque..." },
  { id: 105, folderId: 1, title: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Quisque..." },
  // Na pasta SP
  { id: 106, folderId: 2, title: "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Quisque..." },
];