# Copilot Instructions

## Repository layout

This repository is a set of independently deployable services:

- `auth/`: Spring Boot Java authentication API.
- `email/`: Python Redis worker that renders and sends localized email.
- `products/`: small FastAPI product service.
- `mobile/`: Expo Router / React Native application.
- `mariadb/` and `redis/`: container images used by local Compose or Ansible deployments.
- `deploy/terraform/`: Google Cloud infrastructure.
- `deploy/ansible/`: host provisioning and Docker Compose deployment.
- `.github/workflows/`: GHCR image builds for `auth` and `email`.

Run service-specific commands from the service directory. Deployment commands run from `deploy/terraform/` or `deploy/ansible/`.

## Commands

### Local Docker Compose

From the repository root:

```bash
docker compose config
docker compose up --build
docker compose up --build -d
docker compose logs -f auth email
docker compose down
```

The Compose stack expects environment values for database and SMTP credentials. Copy the matching files from `deploy/secrets/*.env.example` to the `.env` names used by the deployment scripts; never commit real secrets.

### Auth service

Java 25 is required by `auth/build.gradle`.

```bash
cd auth
./gradlew bootRun
./gradlew test
./gradlew test --tests 'me.elordenador.tienda.auth.<ClassName>'
./gradlew bootJar
```

There is currently no test source directory; add tests under `auth/src/test/java/` when creating coverage.

With Docker:

```bash
docker build -t tienda-auth ./auth
docker compose up --build auth mariadb redis
```

The auth service uses MariaDB migrations, Redis, Jetty, JPA, Flyway, Spring Security, and JJWT. Flyway migrations are in `auth/src/main/resources/db/migration/`; use the next numeric `V<n>__<description>.sql` name.

### Email worker

The worker requires Python 3.15 and `uv`.

```bash
cd email
uv sync --frozen
uv run python main.py
```

Docker validation/build:

```bash
docker build -t tienda-email ./email
docker compose up --build email redis
```

The email service has no configured test or lint command. It consumes Redis and has no HTTP port.

### Products service

```bash
cd products
uv sync --frozen
uv run fastapi dev src/app.py --host 0.0.0.0 --port 8080
```

The products service has no configured test or lint command.

### Mobile app

The mobile app uses pnpm (`pnpm-lock.yaml`) and Expo Router.

```bash
cd mobile
pnpm install --frozen-lockfile
pnpm start
pnpm lint
pnpm exec tsc --noEmit
```

Run `pnpm lint` and `pnpm exec tsc --noEmit` after changes in `mobile/`. Routes belong in `src/app/`; `_layout.tsx` files configure navigation and providers. Keep non-route code outside `src/app/`.

Native `ios/` and `android/` directories are not checked in. Configure native behavior in `app.json` and do not create or edit generated native projects by hand. Expo SDK 58 APIs and package versions change frequently; before changing Expo, React Native, or native dependencies, read the versioned Expo docs for SDK 58 and use `npx expo install` for SDK-compatible dependencies.

### Terraform

Run from `deploy/terraform/`:

```bash
terraform init
terraform fmt -check
terraform validate
terraform plan
terraform apply
```

Do not print or add `terraform.tfvars`, credential files, private keys, or real project values to the instructions or source control.

### Ansible

Run from `deploy/ansible/`:

```bash
ansible-galaxy collection install -r requirements.yml
python3 inventory/generate.py
ansible-playbook --syntax-check site.yml
ansible-playbook site.yml --check
ansible-playbook site.yml
```

`inventory/generate.py` reads Terraform outputs and creates `inventory/hosts.json` using IAP SSH tunneling. Individual role test playbooks can be syntax-checked or executed from the role directory, for example:

```bash
ansible-playbook --syntax-check -i tests/inventory tests/test.yml
```

Ansible role secrets are copied from `deploy/secrets/<inventory_hostname>.env` to `/opt/<host>/.env` with mode `0600`.

## Architecture

### Auth request flow

Auth is the Java API exposed on port `8080` in Compose and on port `80` in the production Ansible Compose template. Public controller methods must carry `@PublicEndpoint`; `SecurityConfig` discovers these annotations dynamically and permits only the matching paths. Other paths require JWT authentication.

The service has two controller areas:

- `/api/auth`: registration and login.
- `/api/internal`: internal user lookups by email, ID, or username.

`User` is the JPA entity and Spring `UserDetails` implementation. Passwords are BCrypt-encoded in `setPassword()`. JPA validates Flyway-managed schema state and has `open-in-view` disabled.

Global API errors are returned by `GlobalExceptionHandler` and use `ErrorCode` status/code conventions. Validation errors add a structured `errors` map.

### Redis email pipeline

Auth publishes email work through `EmailQueuePublisher`:

1. It writes an email payload hash at `message:email: <uuid>`.
2. It pushes a JSON pointer onto the `alarm_queue` Redis list.
3. The Python worker in `email/main.py` uses `BRPOP`, validates the pointer type, loads the hash, and parses it into `EmailMessage`.

Keep the queue pointer shape and Redis key format aligned across `EmailQueuePublisher` and `email/main.py`. The worker maps `EmailType` values to Jinja templates and resolves locales by exact locale, language prefix, then `en` fallback.

The deployed email worker and auth service are separate hosts/containers. Redis is the shared asynchronous boundary.

### Infrastructure deployment

Terraform creates a private GCP network, gateway VM, and one VM per `microservices` map entry. Private instances use a default route through the gateway and IAP for SSH. Ansible reads Terraform outputs to generate host inventory, provisions Docker/secrets, creates MariaDB/Auth networking, and deploys the Auth and Email Compose configurations.

CI builds only `auth` and `email`; pushes to GHCR create `latest` and `sha-*` tags. The Ansible defaults pin deployed images to `ghcr.io/dsaub/tienda_microservicios/<service>-service:latest`.

## Key conventions

- Public Auth endpoints are marked with `@PublicEndpoint`; do not bypass this mechanism for `/api/auth/**` or internal public paths.
- Preserve `/api/auth` and `/api/internal` URL prefixes and `ErrorCode` response conventions.
- Use Flyway for database schema changes; do not replace `ddl-auto: validate` with schema mutation in application code.
- Inject Redis configuration through Spring/Pydantic environment settings. The email worker uses Pydantic frozen settings and strict template undefined handling.
- Email template additions require matching `EmailType`, `TEMPLATES`, a locale entry under `locales/<locale>.yml`, and HTML/text Jinja templates.
- Locale files are resolved as `es-ES` / `es_ES` / `es` to available files, with `en` fallback.
- Keep secrets in `deploy/secrets/*.env`, add only `*.env.example` versions to source control, and preserve `0600` for deployed environment files.
- In Ansible, keep role defaults in `defaults/main.yml`, template Compose files under each role's `templates/`, and use `no_log: true` plus `diff: false` for credential-bearing tasks.
- Mobile routes use Expo Router. Use React Native Paper for existing UI primitives and `useWindowDimensions` for responsive layout; `_layout.tsx` owns the app theme/provider.
