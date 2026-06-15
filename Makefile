ENGINE := $(or $(ENGINE),$(shell command -v podman >/dev/null 2>&1 && echo podman || echo docker))

# ─── Container Configuration ──────────────────────────────────────

PG_NAME     := quaestio-postgres
PG_IMAGE    := docker.io/library/postgres:16
PG_PORT     := 5432
PG_VOLUME   := quaestio-pgdata
PG_USER     := quaestio
PG_PASSWORD := secure_password_here
PG_DB       := quaestio

QDRANT_NAME   := quaestio-qdrant
QDRANT_IMAGE  := docker.io/qdrant/qdrant:v1.14.0
QDRANT_PORT   := 6333
QDRANT_VOLUME := quaestio-qdrant

# ─── Paths ─────────────────────────────────────────────────────────

BACKEND_DIR  := backend
FRONTEND_DIR := frontend-admin
ENV_FILE     := .env
ENV_TEMPLATE := .env.example

# ─── Styling ───────────────────────────────────────────────────────

BOLD  := \033[1m
DIM   := \033[2m
GREEN := \033[32m
YELLOW := \033[33m
CYAN  := \033[36m
RED   := \033[31m
NC    := \033[0m

# ─── Targets ──────────────────────────────────────────────────────

.PHONY: help setup env infra infra-pull infra-stop infra-clean \
        db-init db-reset backend-install backend-dev \
        frontend-install frontend-dev test

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
	awk 'BEGIN {FS = ":.*?## "}; {printf "$(CYAN)%-18s$(NC) %s\n", $$1, $$2}'

# ─── Environment ──────────────────────────────────────────────────

env: ## Create .env from .env.example if missing
	@if [ ! -f $(ENV_FILE) ]; then \
		cp $(ENV_TEMPLATE) $(ENV_FILE); \
		echo "$(GREEN)✓$(NC) Created $(ENV_FILE) from template."; \
		echo "$(YELLOW)⚠$(NC) Edit $(BOLD)ADMIN_PASSWORD_HASH$(NC) and $(BOLD)JWT_SECRET_KEY$(NC) before production use."; \
	else \
		echo "$(DIM).env already exists, skipping.$(NC)"; \
	fi

# ─── Container Helpers ────────────────────────────────────────────

define run_container
	@if $(ENGINE) ps -a --format '{{.Names}}' | grep -qx '$(1)'; then \
		echo "  $(DIM)[$(1)]$(NC) container exists, starting..."; \
		$(ENGINE) start $(1) > /dev/null; \
	else \
		echo "  $(DIM)[$(1)]$(NC) creating..."; \
		$(ENGINE) run -d --name $(1) $(2) > /dev/null; \
	fi
endef

define wait_for_health
	@echo "  $(DIM)Waiting for $(1)...$(NC)"
	@for i in $$(seq 1 30); do \
		if $(ENGINE) exec $(1) $(2) >/dev/null 2>&1; then \
			echo "  $(GREEN)✓$(NC) $(1) is ready."; \
			exit 0; \
		fi; \
		if [ $$i -eq 30 ]; then \
			echo "  $(RED)✗$(NC) $(1) health check timed out."; \
			exit 1; \
		fi; \
		sleep 2; \
	done
endef

# ─── Infrastructure ───────────────────────────────────────────────

infra-pull: ## Pull all required container images
	$(ENGINE) pull $(PG_IMAGE)
	$(ENGINE) pull $(QDRANT_IMAGE)

infra: env ## Start PostgreSQL and Qdrant containers
	@echo "$(BOLD)Starting infrastructure...$(NC)"
	$(call run_container,$(PG_NAME), \
		-p $(PG_PORT):5432 \
		-e POSTGRES_USER=$(PG_USER) \
		-e POSTGRES_PASSWORD=$(PG_PASSWORD) \
		-e POSTGRES_DB=$(PG_DB) \
		-v $(PG_VOLUME):/var/lib/postgresql/data \
		--health-cmd="pg_isready -U $(PG_USER)" \
		--health-interval=3s \
		--health-timeout=3s \
		--health-retries=10 \
		$(PG_IMAGE))
	$(call run_container,$(QDRANT_NAME), \
		-p $(QDRANT_PORT):6333 \
		-p 6334:6334 \
		-v $(QDRANT_VOLUME):/qdrant/storage \
		--health-cmd="curl -sf http://localhost:6333/healthz" \
		--health-interval=3s \
		--health-timeout=3s \
		--health-retries=10 \
		$(QDRANT_IMAGE))
	@echo "$(GREEN)✓$(NC) Infrastructure is running."

infra-stop: ## Stop all infrastructure containers
	-$(ENGINE) stop $(PG_NAME) $(QDRANT_NAME) 2>/dev/null
	@echo "$(DIM)Containers stopped.$(NC)"

infra-clean: ## Stop and remove containers + volumes (destructive)
	-$(ENGINE) rm -f -v $(PG_NAME) $(QDRANT_NAME) 2>/dev/null
	-$(ENGINE) volume rm $(PG_VOLUME) $(QDRANT_VOLUME) 2>/dev/null
	@echo "$(YELLOW)⚠$(NC) Containers and volumes removed."

# ─── Database ─────────────────────────────────────────────────────

db-init: infra ## Wait for PostgreSQL and create database tables
	$(call wait_for_health,$(PG_NAME),pg_isready -U $(PG_USER))
	@echo "  $(DIM)Creating database tables...$(NC)"
	@cd $(BACKEND_DIR) && uv run python -c "\
from app.db.models import create_tables; \
create_tables(); \
print('  $(GREEN)✓$(NC) Database tables created.'); \
" 2>/dev/null || echo "  $(YELLOW)⚠$(NC) Skipped (run $(BOLD)make backend-install$(NC) first if deps are missing)."

db-reset: infra-clean ## Reset database (removes containers, volumes, cached data)
	rm -rf $(BACKEND_DIR)/data
	@echo "$(YELLOW)⚠$(NC) Run $(BOLD)make db-init$(NC) to recreate."

# ─── Backend ──────────────────────────────────────────────────────

backend-install: ## Install backend Python dependencies (uv sync)
	@echo "$(BOLD)Installing backend dependencies...$(NC)"
	cd $(BACKEND_DIR) && uv sync

backend-dev: ## Run the backend dev server (uvicorn --reload)
	@echo "$(BOLD)Starting backend on http://localhost:8000$(NC)"
	cd $(BACKEND_DIR) && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# ─── Frontend ─────────────────────────────────────────────────────

frontend-install: ## Install frontend Node.js dependencies (npm install)
	@echo "$(BOLD)Installing frontend dependencies...$(NC)"
	cd $(FRONTEND_DIR) && npm install

frontend-dev: ## Run the frontend dev server (npm run dev)
	@echo "$(BOLD)Starting frontend on http://localhost:3000$(NC)"
	cd $(FRONTEND_DIR) && npm run dev

# ─── Testing ──────────────────────────────────────────────────────

test: ## Run backend tests (requires infra + backend-install)
	cd $(BACKEND_DIR) && uv run pytest

# ─── Setup ────────────────────────────────────────────────────────

setup: env infra backend-install db-init frontend-install ## Full project setup (env → infra → deps → db → frontend)
	@echo ""
	@echo "$(GREEN)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo "$(BOLD)$(GREEN)  Quaestio setup complete!$(NC)"
	@echo "$(GREEN)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo ""
	@echo "  Run in separate terminals:"
	@echo ""
	@echo "    $(CYAN)make backend-dev$(NC)   →  http://localhost:8000"
	@echo "    $(CYAN)make frontend-dev$(NC)  →  http://localhost:3000"
	@echo ""
