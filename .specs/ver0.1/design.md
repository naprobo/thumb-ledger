# Design Document

## Overview

Thumb Ledger is a Dockerized web application with a FastAPI backend, PostgreSQL database, and Vue 3 frontend. The UX is optimized for phone-sized screens and short one-handed recording flows.

## Architecture

```text
Browser / PWA
  -> Vue 3 SPA
  -> /api/v1 through Vite proxy in development or nginx in production
  -> FastAPI backend
  -> PostgreSQL
```

Production traffic may be routed through Cloudflare Tunnel to the internal nginx service.

## Backend

### Main Modules

- `auth`: registration, login, password reset, profile, password change, account deletion.
- `ledgers`: ledger CRUD, settings, categories, subjects, share codes, share requests, members.
- `transactions`: transaction creation, listing, detail, update, deletion, CSV export.
- `preferences`: user-level ordering for category, item, subject, and location choices.
- `budget`: budget CRUD and monthly progress calculation.
- `recurring`: recurring transaction templates and scheduler-generated transactions.
- `notifications`: in-app notifications and unread counts.
- `suggestions`: user feedback and public voting.
- `admin`: administrator-only views and operations.
- `images`: reserved image attachment API surface; full product usage is deferred.

### API Shape

All application APIs are mounted under `/api/v1`.

Key route groups:

- `/auth/*`
- `/profile` and account-management endpoints
- `/ledgers`
- `/ledgers/{ledger_id}/transactions`
- `/ledgers/{ledger_id}/budget`
- `/ledgers/{ledger_id}/recurring`
- `/ledgers/{ledger_id}/preferences/*`
- `/notifications`
- `/suggestions`
- `/admin/*`

### Data Model

Core entities:

- `User`
- `PasswordResetToken`
- `Ledger`
- `LedgerMember`
- `ShareRequest`
- `Category`
- `Subject`
- `HiddenSubject`
- `Preference`
- `CustomTag`
- `Transaction`
- `TransactionItem`
- `TransactionSubject`
- `TransactionImage`
- `Budget`
- `BudgetCategory`
- `RecurringTransaction`
- `Notification`
- `Suggestion`
- `SuggestionVote`
- `AuditLog`

Important modeling rules:

- Money is stored as integers in the smallest currency unit.
- Ledger currency is fixed per ledger for the MVP.
- System item/category/subject keys are stable keys such as `category.food` or `item.restaurant`.
- UI labels are translated through frontend i18n; stable keys are preserved when saving system labels.
- Location is free text and stored on the transaction.
- Preferences are scoped by ledger and user. Item preferences are additionally scoped by category; location preferences use an empty scope.
- Audit logs are insert-only from the application layer.

### Migrations

Alembic manages schema changes. The backend runs `alembic upgrade head` on startup so containerized environments stay current.

## Frontend

### Main Views

- `LedgerList.vue`: ledger list and ledger creation wizard.
- `LedgerDetail.vue`: ledger home with month navigation, budget panel, monthly summary, compact transaction list, and category breakdown.
- `WizardFlow.vue`: transaction recording flow.
- `TransactionDetail.vue`: transaction detail and edit screen.
- `Settings.vue`: owner-only ledger settings.
- `BudgetWizard.vue`: budget setup and editing.
- `RecurringView.vue`: recurring transaction template management.
- `ProfileView.vue`: nickname and password management.
- `NotificationView.vue`: notification list.
- `SuggestionView.vue`: suggestion submission, own suggestions, and public suggestions.
- `AdminPanel.vue`: admin-only management screens.

### Mobile Interaction Rules

- Recording starts with a custom numeric keypad.
- Each wizard screen should focus on one decision.
- Ledger chrome and transaction history are hidden while recording.
- Tap targets should be large enough for thumb use.
- Icons should use Lucide where available.
- Dialogs and popups should use app-styled components rather than browser-native confirm dialogs.
- Loading states should be used for detail and navigation screens that otherwise visibly jump.

### Transaction Wizard Order

1. Amount and transaction date.
2. Category.
3. Item name when entry mode is item or receipt detail is enabled.
4. Location when location tracking is not disabled.
5. Necessity when necessity tracking is not disabled.
6. Subject when subject tracking is not disabled.
7. Success screen.

Step-mode behavior:

- `required`: show the step without skip.
- `optional`: show the step with a prominent skip option.
- `disabled`: do not show the step.

### Item And Location Inputs

Wizard screens use tag selection. Edit screens use combobox controls so users can either type freely or select suggestions.

System item labels must be displayed in the active language but saved as stable keys. Free-text labels are saved unchanged.

Adding a new location from the wizard appends it to the available tags and waits for the user to tap it.

### Ledger Home

The ledger home is month-based:

- Header row: back action, ledger name, record action, owner-only settings action.
- Month navigation directly under the header.
- Budget panel when budget is enabled.
- Monthly total summary with remembered frontend collapse state.
- Compact daily transaction groups.
- Category amount ratio chart.

The budget warning message must display actual current progress, for example `90%`, not the fixed threshold value.

### Shared Ledger UI

Ledger settings contains one sharing card with:

- hidden-by-default share code,
- visibility toggle,
- disabled copy action until visible,
- pending share requests with refresh action,
- member list with display name and role on one line,
- member detail/edit flow for owner actions.

Shared users cannot open ledger settings.

### Notifications

Authenticated layout includes a bell button near the main menu. Unread notifications show a red dot. Notifications link to relevant pages when possible, including share approvals and shared-ledger transaction details.

### Internationalization And PWA

Locale files own user-facing text. The supported UI languages are English, Simplified Chinese, and Japanese.

PWA manifests provide localized app names, descriptions, and icons for home-screen installation.

## Deployment

Development:

- `docker-compose.dev.yml`
- Vite dev server on port `5173`
- FastAPI on port `8000`
- PostgreSQL on port `5432`
- Mailpit on ports `1025` and `8025`

Production:

- `docker-compose.prod.yml`
- nginx serves frontend static files and proxies API calls.
- Frontend `dist` is prebuilt locally or in CI for the release branch.
- Cloudflare Tunnel may be run as a compose service using a token.

## Testing Strategy

- Backend: pytest and Hypothesis for service rules, API behavior, and data integrity.
- Frontend: Vitest and Vue Test Utils for wizard flow, settings, ledger home, transaction detail, notifications, and sharing behavior.
- Prefer running validation in the dev containers.

## Documentation Rules

- README is user-facing and should stay concise.
- DEV.md holds development, testing, migration, and release details.
- Spec documents are maintained in English.
- Source comments and docstrings are maintained in English.
