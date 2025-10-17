# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Django GraphQL project for user management with support for multiple entity types (Providers, Mayoristas/Wholesalers) and role-based access control. Uses Graphene-Django for GraphQL API and includes OTP authentication support.

## Development Commands

### Environment Setup
- **Start services**: `make up [env=dev|staging|prod] [db=true|false] [broker=true|false]`
  - Default: `make up` (dev environment, Django only)
  - With DB: `make up db=true` (Django + PostgreSQL)
  - Full stack: `make up db=true broker=true` (Django + PostgreSQL + RabbitMQ + Celery)

### Database Management
- **Run migrations**: `make migrate`
- **Create migrations**: `make makemigrations`
- **Create superuser**: `make superuser`

### Development
- **Access Django shell**: `make shell` (bash) or `make django-shell` (Python shell)
- **Run tests**: `make test`
- **View logs**: `make logs [service=django|postgres|rabbitmq|celery]`
- **Check status**: `make status`

### Docker Management
- **Stop services**: `make down [env=dev|staging|prod]`
- **Stop with volumes**: `make down-volumes`
- **View running containers**: `make ps`

## Architecture Patterns

### Layered Architecture
The codebase follows a strict layered architecture with separation of concerns:

1. **Models** (`models.py`) - Django ORM models and database schema
2. **Repositories** (`repositories/`) - Database query layer (read-only operations)
3. **Services** (`services/`) - Business logic layer, orchestrates repositories
4. **GraphQL Layer** (`graphql/`) - API layer with mutations and types
5. **Abstract Base Classes** (`abstracts/`) - Reusable base implementations

### Repository Pattern
- Located in `abstracts/repositories.py` and `users/repositories/`
- `BaseRepositoryBuilder` is a generic repository with standard CRUD operations
- All repositories should extend this base class and add model-specific queries
- Repositories are **query-only** - no business logic or data manipulation
- Each repository defines `__model__` class variable pointing to the Django model
- Methods return `Optional[T]`, `List[T]`, or `QuerySet[T]`
- Use `as_queryset=True` for lazy evaluation when chaining queries

### Service Layer Pattern
- Located in `users/services/`
- Services contain all business logic and validation
- All service methods return `Dict[str, Any]` with structure:
  ```python
  {
      "success": bool,
      "message": str,
      # ... additional data fields (user, provider, etc.)
  }
  ```
- Services use `@transaction.atomic` for operations that modify data
- Services call repositories for database queries
- Services handle validation, error handling, and orchestration

### GraphQL Mutations Pattern
- Located in `users/graphql/mutations.py` and legacy `users/mutations.py`
- All mutations extend `BaseMutation` (from `abstracts/mutations.py`)
- Mutations are **thin wrappers** - they only:
  1. Convert GraphQL inputs to dictionaries
  2. Call the appropriate service method
  3. Use `cls.build(result)` to convert service response to GraphQL response
- `BaseMutation` provides:
  - Standard `success` and `message` fields
  - `build()` method to convert service dict to GraphQL response
  - `_success_response()` and `_error_response()` helper methods

### Models and Inheritance
- Custom User model extends `AbstractUser` with additional fields
- `Traceable` abstract model (in `abstracts/models.py`) provides `created_at`/`updated_at` fields
- User model auto-creates `Profile` on save via signal
- Permission system uses hierarchical categories with `django-treebeard` (AL_Node)

## Key Models

- **User**: Custom user model with role-based access, extends AbstractUser
- **Profile**: One-to-one with User, stores additional profile data
- **Group**: Django's built-in model used for roles (referenced as `role_id` in User)
- **Provider**: Entity representing suppliers, linked to KAM users
- **Mayorista**: Wholesaler entity
- **UserAssociation**: Many-to-many linking users to Providers/Mayoristas
- **PermissionCategory**: Hierarchical permission categories using treebeard
- **PermissionCategoryPermission**: Links categories to Django permissions

## Configuration

- **Settings**: `users_graphl/settings.py`
- **GraphQL Schema**: Configured via `GRAPHENE.SCHEMA = "users.schema.schema"`
- **Custom User Model**: `AUTH_USER_MODEL = "users.User"`
- **Timezone**: America/Mexico_City
- **Language**: es-MX

## Docker Setup

Multi-file docker-compose setup with modular service composition:
- `docker-compose.yml` - Base Django service
- `docker-compose.dev.yml` - Development overrides
- `docker-compose.staging.yml` - Staging configuration
- `docker-compose.prod.yml` - Production configuration
- `docker-compose.postgres.yml` - PostgreSQL database
- `docker-compose.rabbitmq.yml` - RabbitMQ message broker
- `docker-compose.celery.yml` - Celery workers

## When Adding New Features

1. **New Model**: Create in `models.py`, add to `abstracts/models.py` if reusable
2. **New Repository**:
   - Extend `BaseRepositoryBuilder` in `repositories/`
   - Set `__model__` class variable
   - Add model-specific query methods only
3. **New Service**:
   - Create in `services/`
   - Use `@transaction.atomic` for write operations
   - Always return dict with `success`, `message`, and data fields
   - Call repositories for queries, never use ORM directly
4. **New Mutation**:
   - Extend `BaseMutation` in `graphql/mutations.py`
   - Convert GraphQL inputs to dicts
   - Call service method
   - Return `cls.build(service_result)`
5. **Run migrations**: `make makemigrations && make migrate`
