import type { PrismaClient } from "@prisma/client";
import type { CreateSessionInput, SendMessageInput, AddFeedbackInput, ListSessionsQuery } from "./agent.schemas.js";
import { AppError } from "../../shared/errors/AppError.js";
import { callChatbotAgent, mapChannelToAgentId } from "../../shared/integrations/chatbotClient.js";

export async function createSession(
  prisma: PrismaClient,
  userId: string,
  data: CreateSessionInput
) {
  const session = await prisma.agentSession.create({
    data: {
      userId,
      channel: data.channel,
      title: data.title || `Session ${new Date().toLocaleDateString()}`,
    },
  });
  return session;
}

export async function listSessions(
  prisma: PrismaClient,
  userId: string,
  query: ListSessionsQuery
) {
  const where: any = { userId };
  if (query.channel) {
    where.channel = query.channel;
  }

  const [sessions, total] = await Promise.all([
    prisma.agentSession.findMany({
      where,
      orderBy: { startedAt: "desc" },
      take: query.limit,
      skip: query.offset,
      include: {
        messages: {
          orderBy: { createdAt: "desc" },
          take: 1,
        },
      },
    }),
    prisma.agentSession.count({ where }),
  ]);

  return {
    sessions,
    total,
    limit: query.limit,
    offset: query.offset,
  };
}

export async function getSession(
  prisma: PrismaClient,
  userId: string,
  sessionId: string
) {
  const session = await prisma.agentSession.findFirst({
    where: {
      id: sessionId,
      userId,
    },
    include: {
      messages: {
        orderBy: { createdAt: "asc" },
      },
      feedback: {
        orderBy: { createdAt: "desc" },
      },
    },
  });

  if (!session) {
    throw new AppError("Session not found", 404, "SESSION_NOT_FOUND");
  }

  return session;
}

export async function sendMessage(
  prisma: PrismaClient,
  userId: string,
  sessionId: string,
  data: SendMessageInput
) {
  const session = await prisma.agentSession.findFirst({
    where: {
      id: sessionId,
      userId,
    },
  });

  if (!session) {
    throw new AppError("Session not found", 404, "SESSION_NOT_FOUND");
  }

  // Salvar mensagem do usuário
  const userMessage = await prisma.agentMessage.create({
    data: {
      sessionId,
      role: "USER",
      content: data.content,
    },
  });

  // Chamar agente para gerar resposta
  const agentId = mapChannelToAgentId(session.channel);
  const agentResponse = await callChatbotAgent(agentId, data.content);

  // Salvar resposta do agente
  const assistantMessage = await prisma.agentMessage.create({
    data: {
      sessionId,
      role: "ASSISTANT",
      content: agentResponse,
    },
  });

  // Atualizar sessão com último acesso
  await prisma.agentSession.update({
    where: { id: sessionId },
    data: {
      lastMessageAt: new Date(),
      status: "ACTIVE",
    },
  });

  return {
    userMessage,
    assistantMessage,
  };
}

export async function addFeedback(
  prisma: PrismaClient,
  userId: string,
  data: AddFeedbackInput
) {
  const session = await prisma.agentSession.findFirst({
    where: {
      id: data.sessionId,
      userId,
    },
  });

  if (!session) {
    throw new AppError("Session not found", 404, "SESSION_NOT_FOUND");
  }

  const feedback = await prisma.agentFeedback.create({
    data: {
      sessionId: data.sessionId,
      messageId: data.messageId,
      rating: data.rating,
      comment: data.comment,
    },
  });

  return feedback;
}

export async function closeSession(
  prisma: PrismaClient,
  userId: string,
  sessionId: string
) {
  const session = await prisma.agentSession.findFirst({
    where: {
      id: sessionId,
      userId,
    },
  });

  if (!session) {
    throw new AppError("Session not found", 404, "SESSION_NOT_FOUND");
  }

  const updatedSession = await prisma.agentSession.update({
    where: { id: sessionId },
    data: {
      endedAt: new Date(),
      status: "CLOSED",
      durationSeconds: Math.floor(
        (new Date().getTime() - session.startedAt.getTime()) / 1000
      ),
    },
  });

  return updatedSession;
}
