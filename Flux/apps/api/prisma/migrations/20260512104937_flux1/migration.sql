-- CreateEnum
CREATE TYPE "UserRole" AS ENUM ('ADMIN', 'USER');

-- CreateEnum
CREATE TYPE "IndicatorSourceType" AS ENUM ('PAP_PREMIUM', 'PRODUTIVIDADE_PAP_MASSIVOS', 'UNKNOWN');

-- CreateEnum
CREATE TYPE "IndicatorSourceStatus" AS ENUM ('PENDING', 'PROCESSING', 'PROCESSED', 'FAILED');

-- CreateEnum
CREATE TYPE "AlertSeverity" AS ENUM ('INFO', 'WARNING', 'CRITICAL');

-- CreateEnum
CREATE TYPE "HistoryEventType" AS ENUM ('LOGIN', 'UPLOAD', 'PROCESSING', 'DASHBOARD_VIEW', 'ALERT_GENERATED', 'INSIGHT_GENERATED', 'DIAGNOSTIC_STARTED');

-- CreateTable
CREATE TABLE "User" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "passwordHash" TEXT NOT NULL,
    "role" "UserRole" NOT NULL DEFAULT 'USER',
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updatedAt" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "User_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "IndicatorSource" (
    "id" TEXT NOT NULL,
    "filename" TEXT NOT NULL,
    "originalName" TEXT NOT NULL,
    "sourceType" "IndicatorSourceType" NOT NULL DEFAULT 'UNKNOWN',
    "period" TEXT,
    "status" "IndicatorSourceStatus" NOT NULL DEFAULT 'PENDING',
    "uploadedById" TEXT,
    "rowsImported" INTEGER NOT NULL DEFAULT 0,
    "errorsCount" INTEGER NOT NULL DEFAULT 0,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "processedAt" TIMESTAMP(3),

    CONSTRAINT "IndicatorSource_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "IndicatorMetric" (
    "id" TEXT NOT NULL,
    "sourceId" TEXT NOT NULL,
    "period" TEXT NOT NULL,
    "regional" TEXT,
    "market" TEXT,
    "partner" TEXT,
    "agency" TEXT,
    "channel" TEXT,
    "product" TEXT,
    "seller" TEXT,
    "metricName" TEXT NOT NULL,
    "metricValue" DECIMAL(14,4) NOT NULL,
    "targetValue" DECIMAL(14,4),
    "achievementRate" DECIMAL(8,2),
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "IndicatorMetric_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "IndicatorImportError" (
    "id" TEXT NOT NULL,
    "sourceId" TEXT NOT NULL,
    "rowNumber" INTEGER,
    "field" TEXT,
    "message" TEXT NOT NULL,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "IndicatorImportError_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "Alert" (
    "id" TEXT NOT NULL,
    "type" TEXT NOT NULL,
    "severity" "AlertSeverity" NOT NULL DEFAULT 'INFO',
    "title" TEXT NOT NULL,
    "description" TEXT NOT NULL,
    "period" TEXT,
    "regional" TEXT,
    "partner" TEXT,
    "agency" TEXT,
    "product" TEXT,
    "metricName" TEXT,
    "read" BOOLEAN NOT NULL DEFAULT false,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "Alert_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "HistoryEvent" (
    "id" TEXT NOT NULL,
    "userId" TEXT,
    "type" "HistoryEventType" NOT NULL,
    "title" TEXT NOT NULL,
    "metadata" JSONB,
    "createdAt" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "HistoryEvent_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "User_email_key" ON "User"("email");

-- CreateIndex
CREATE INDEX "IndicatorSource_period_idx" ON "IndicatorSource"("period");

-- CreateIndex
CREATE INDEX "IndicatorSource_status_idx" ON "IndicatorSource"("status");

-- CreateIndex
CREATE INDEX "IndicatorSource_sourceType_idx" ON "IndicatorSource"("sourceType");

-- CreateIndex
CREATE INDEX "IndicatorMetric_period_idx" ON "IndicatorMetric"("period");

-- CreateIndex
CREATE INDEX "IndicatorMetric_metricName_idx" ON "IndicatorMetric"("metricName");

-- CreateIndex
CREATE INDEX "IndicatorMetric_partner_idx" ON "IndicatorMetric"("partner");

-- CreateIndex
CREATE INDEX "IndicatorMetric_agency_idx" ON "IndicatorMetric"("agency");

-- CreateIndex
CREATE INDEX "Alert_period_idx" ON "Alert"("period");

-- CreateIndex
CREATE INDEX "Alert_severity_idx" ON "Alert"("severity");

-- CreateIndex
CREATE INDEX "Alert_read_idx" ON "Alert"("read");

-- CreateIndex
CREATE INDEX "HistoryEvent_type_idx" ON "HistoryEvent"("type");

-- CreateIndex
CREATE INDEX "HistoryEvent_createdAt_idx" ON "HistoryEvent"("createdAt");

-- AddForeignKey
ALTER TABLE "IndicatorSource" ADD CONSTRAINT "IndicatorSource_uploadedById_fkey" FOREIGN KEY ("uploadedById") REFERENCES "User"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "IndicatorMetric" ADD CONSTRAINT "IndicatorMetric_sourceId_fkey" FOREIGN KEY ("sourceId") REFERENCES "IndicatorSource"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "IndicatorImportError" ADD CONSTRAINT "IndicatorImportError_sourceId_fkey" FOREIGN KEY ("sourceId") REFERENCES "IndicatorSource"("id") ON DELETE CASCADE ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "HistoryEvent" ADD CONSTRAINT "HistoryEvent_userId_fkey" FOREIGN KEY ("userId") REFERENCES "User"("id") ON DELETE SET NULL ON UPDATE CASCADE;
