.PHONY: help create-network up down logs clean restart shell migrate test

# Variables por defecto
env ?= dev
db ?= false
broker ?= false

# Colores para mensajes
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Muestra esta ayuda
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo "$(GREEN)  🐳 Docker Compose - Sistema de Gestión de Servicios$(NC)"
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo ""
	@echo "$(YELLOW)Uso:$(NC)"
	@echo "  make <comando> [env=<ambiente>] [db=<true|false>] [broker=<true|false>]"
	@echo ""
	@echo "$(YELLOW)Ambientes disponibles:$(NC)"
	@echo "  • dev      - Desarrollo local (por defecto)"
	@echo "  • staging  - Servidor de staging"
	@echo "  • prod     - Producción"
	@echo ""
	@echo "$(YELLOW)Flags opcionales:$(NC)"
	@echo "  • db=true/false      - Incluir PostgreSQL como contenedor"
	@echo "  • broker=true/false  - Incluir RabbitMQ + Celery"
	@echo ""
	@echo "$(YELLOW)Comandos disponibles:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(YELLOW)Ejemplos:$(NC)"
	@echo "  $(GREEN)make up$(NC)                              # Dev con solo Django"
	@echo "  $(GREEN)make up db=true$(NC)                      # Dev con Django + Postgres"
	@echo "  $(GREEN)make up db=true broker=true$(NC)          # Dev completo (Django + Postgres + RabbitMQ + Celery)"
	@echo "  $(GREEN)make up env=staging$(NC)                  # Staging con solo Django"
	@echo "  $(GREEN)make up env=staging broker=true$(NC)      # Staging con Django + Celery"
	@echo "  $(GREEN)make up env=prod$(NC)                     # Producción"
	@echo ""
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"

create-network: ## Crea la red django_network si no existe
	@echo "$(BLUE)🔧 Verificando red docker...$(NC)"
	@docker network inspect django_network >/dev/null 2>&1 || \
		(docker network create django_network && echo "$(GREEN)✓ Red django_network creada$(NC)") || \
		echo "$(GREEN)✓ Red django_network ya existe$(NC)"

up: create-network ## Levanta servicios. Uso: make up [env=dev|staging|prod] [db=true|false] [broker=true|false]
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo "$(GREEN)🚀 Iniciando servicios...$(NC)"
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo "  Ambiente:     $(YELLOW)$(env)$(NC)"
	@echo "  Base de datos: $(YELLOW)$(db)$(NC)"
	@echo "  Broker/Celery: $(YELLOW)$(broker)$(NC)"
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@$(MAKE) _up-service env=$(env) db=$(db) broker=$(broker)

_up-service:
	@COMPOSE_FILES="-f docker-compose.yml -f docker-compose.$(env).yml"; \
	BUILD_FLAGS="--build"; \
	DETACH_FLAG=""; \
	\
	if [ "$(env)" = "prod" ] || [ "$(env)" = "staging" ]; then \
		DETACH_FLAG="-d"; \
	fi; \
	\
	if [ "$(db)" = "true" ]; then \
		echo "$(GREEN)  ✓ Incluyendo PostgreSQL$(NC)"; \
		COMPOSE_FILES="$$COMPOSE_FILES -f docker-compose.postgres.yml"; \
	fi; \
	\
	if [ "$(broker)" = "true" ]; then \
		echo "$(GREEN)  ✓ Incluyendo RabbitMQ + Celery$(NC)"; \
		COMPOSE_FILES="$$COMPOSE_FILES -f docker-compose.rabbitmq.yml -f docker-compose.celery.yml"; \
	fi; \
	\
	echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"; \
	echo "$(YELLOW)🔧 Comando:$(NC) docker compose $$COMPOSE_FILES up $$BUILD_FLAGS $$DETACH_FLAG"; \
	echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"; \
	docker compose $$COMPOSE_FILES up $$BUILD_FLAGS $$DETACH_FLAG

down: ## Detiene y elimina todos los contenedores. Uso: make down [env=dev|staging|prod]
	@echo "$(RED)🛑 Deteniendo servicios del ambiente: $(env)$(NC)"
	@COMPOSE_FILES="-f docker-compose.yml -f docker-compose.$(env).yml -f docker-compose.postgres.yml -f docker-compose.rabbitmq.yml -f docker-compose.celery.yml"; \
	docker compose $$COMPOSE_FILES down

down-volumes: ## Detiene servicios y elimina volúmenes. Uso: make down-volumes [env=dev]
	@echo "$(RED)🛑 Deteniendo servicios y eliminando volúmenes...$(NC)"
	@COMPOSE_FILES="-f docker-compose.yml -f docker-compose.$(env).yml -f docker-compose.postgres.yml -f docker-compose.rabbitmq.yml -f docker-compose.celery.yml"; \
	docker compose $$COMPOSE_FILES down -v

logs: ## Muestra logs de servicios. Uso: make logs [service=django|postgres|rabbitmq|celery]
	@if [ -z "$(service)" ]; then \
		docker compose -f docker-compose.yml logs -f; \
	else \
		docker compose -f docker-compose.yml logs -f $(service); \
	fi

ps: ## Lista los contenedores en ejecución
	@echo "$(BLUE)📋 Contenedores en ejecución:$(NC)"
	@docker compose -f docker-compose.yml ps

restart: down up ## Reinicia todos los servicios

shell: ## Accede al shell de Django. Uso: make shell
	@docker exec -it django_app bash

django-shell: ## Accede al shell de Django (manage.py shell)
	@docker exec -it django_app python manage.py shell

migrate: ## Ejecuta migraciones de Django
	@echo "$(BLUE)🔄 Ejecutando migraciones...$(NC)"
	@docker exec -it django_app python manage.py migrate

makemigrations: ## Crea nuevas migraciones
	@echo "$(BLUE)📝 Creando migraciones...$(NC)"
	@docker exec -it django_app python manage.py makemigrations

superuser: ## Crea un superusuario de Django
	@docker exec -it django_app python manage.py createsuperuser

test: ## Ejecuta tests
	@echo "$(BLUE)🧪 Ejecutando tests...$(NC)"
	@docker exec -it django_app python manage.py test

collectstatic: ## Recolecta archivos estáticos
	@docker exec -it django_app python manage.py collectstatic --noinput

celery-logs: ## Muestra logs de Celery
	@docker logs -f celery_worker

rabbitmq-ui: ## Abre RabbitMQ Management UI
	@echo "$(GREEN)🐰 Abriendo RabbitMQ Management UI en http://localhost:15672$(NC)"
	@echo "$(YELLOW)Usuario: guest | Password: guest$(NC)"

clean: ## Limpia contenedores, imágenes y volúmenes no utilizados
	@echo "$(RED)🧹 Limpiando recursos de Docker...$(NC)"
	@docker system prune -af --volumes

status: ## Muestra el estado de todos los servicios
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@echo "$(GREEN)📊 Estado de Servicios$(NC)"
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"
	@docker compose -f docker-compose.yml -f docker-compose.postgres.yml -f docker-compose.rabbitmq.yml -f docker-compose.celery.yml ps
	@echo "$(BLUE)━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━$(NC)"