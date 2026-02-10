# =============================================================================
# YouTube 全棧內容研發矩陣 - Makefile
# Full-Stack Content R&D Matrix - Command Reference
# =============================================================================

.PHONY: help setup up down restart logs ps build clean analyze health

# 預設目標
.DEFAULT_GOAL := help

# 顏色定義
GREEN  := \033[0;32m
YELLOW := \033[0;33m
CYAN   := \033[0;36m
RED    := \033[0;31m
NC     := \033[0m

# =============================================================================
# 📋 幫助 (Help)
# =============================================================================
help: ## 顯示所有可用指令
	@echo ""
	@echo "$(CYAN)╔══════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(CYAN)║  YouTube 全棧內容研發矩陣 - 指令列表                     ║$(NC)"
	@echo "$(CYAN)╚══════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# =============================================================================
# 🚀 啟動與關閉
# =============================================================================
setup: ## 首次安裝: .env + 目錄 + 構建映像
	@echo "$(CYAN)🔧 初始化系統...$(NC)"
	@test -f .env || (cp .env.example .env && echo "$(GREEN)✅ .env 已建立$(NC)")
	@mkdir -p dashboard logs data/reports
	@docker compose build
	@echo "$(GREEN)✅ 設定完成！請編輯 .env 填入 API Key，然後執行 make up$(NC)"

up: ## 啟動所有服務 (10 個容器)
	@echo "$(CYAN)🚀 啟動全棧內容研發矩陣...$(NC)"
	@docker compose up -d
	@echo "$(GREEN)✅ 系統已啟動$(NC)"
	@echo "   📊 Dashboard:    http://localhost:8501"
	@echo "   🎯 Orchestrator: http://localhost:8000"
	@echo "   📦 MinIO:        http://localhost:9001"

up-infra: ## 只啟動基礎設施 (DB + Redis + MinIO)
	@docker compose up -d postgres redis minio

up-agents: ## 只啟動 Agent 層
	@docker compose up -d orchestrator trend-scout visual-critic script-architect audience-profiler style-synthesizer media-downloader

down: ## 關閉所有服務
	@docker compose down

down-clean: ## 關閉並清除所有數據卷
	@echo "$(RED)⚠️  即將清除所有數據！$(NC)"
	@read -p "確認？(y/N) " c && [ "$$c" = "y" ] && docker compose down -v || echo "已取消"

restart: ## 重啟所有服務
	@docker compose restart

# =============================================================================
# 📊 監控
# =============================================================================
ps: ## 顯示容器狀態
	@docker compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

logs: ## 全部日誌 (即時)
	@docker compose logs -f --tail=100

logs-agents: ## Agent 日誌
	@docker compose logs -f trend-scout visual-critic script-architect audience-profiler style-synthesizer

logs-orch: ## 指揮官日誌
	@docker compose logs -f orchestrator

health: ## 健康檢查
	@echo "$(CYAN)🏥 健康檢查...$(NC)"
	@docker compose exec -T postgres pg_isready -U ytmatrix 2>/dev/null && echo "  🐘 PostgreSQL $(GREEN)✅$(NC)" || echo "  🐘 PostgreSQL $(RED)❌$(NC)"
	@docker compose exec -T redis redis-cli -a redis_secure_2026 ping 2>/dev/null | grep -q PONG && echo "  ⚡ Redis      $(GREEN)✅$(NC)" || echo "  ⚡ Redis      $(RED)❌$(NC)"
	@curl -sf http://localhost:9000/minio/health/live >/dev/null 2>&1 && echo "  📦 MinIO      $(GREEN)✅$(NC)" || echo "  📦 MinIO      $(RED)❌$(NC)"

# =============================================================================
# 🎯 分析指令
# =============================================================================
analyze: ## 分析頻道 (make analyze CHANNEL=@name)
	@test -n "$(CHANNEL)" || (echo "$(RED)用法: make analyze CHANNEL=@channelname$(NC)" && exit 1)
	@echo "$(CYAN)🔍 分析: $(CHANNEL)$(NC)"
	@docker compose exec orchestrator python -m src.orchestrator --channel "$(CHANNEL)" --mode full

analyze-quick: ## 快速分析 (Scout + Synthesizer)
	@test -n "$(CHANNEL)" || (echo "$(RED)用法: make analyze-quick CHANNEL=@channelname$(NC)" && exit 1)
	@docker compose exec orchestrator python -m src.orchestrator --channel "$(CHANNEL)" --mode quick

# =============================================================================
# 🔧 開發
# =============================================================================
build: ## 重新構建映像
	@docker compose build --no-cache

shell-orch: ## 進入指揮官 Shell
	@docker compose exec orchestrator /bin/bash

shell-db: ## PostgreSQL Shell
	@docker compose exec postgres psql -U ytmatrix -d yt_content_matrix

shell-redis: ## Redis Shell
	@docker compose exec redis redis-cli -a redis_secure_2026

test: ## 執行測試
	@docker compose exec orchestrator python -m pytest tests/ -v

export-reports: ## 匯出報告到 ./data/reports/
	@mkdir -p data/reports
	@docker cp ytm-style-synthesizer:/app/reports/. ./data/reports/
	@echo "$(GREEN)✅ 報告已匯出$(NC)"
