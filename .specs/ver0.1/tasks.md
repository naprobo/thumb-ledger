# Implementation Plan

## Overview

Implement Thumb Ledger in layered order: project foundation, database schema, authentication, audit/security foundations, ledger management, preferences, transaction recording, budgets, recurring transactions, exports/statistics, admin tooling, frontend SPA, sharing/profile/notifications, and final integration.

## Tasks

- [x] 1. Project structure and Docker development environment
  - Create the monorepo structure: `backend/`, `frontend/`, `nginx/`, `.devcontainer/`.
  - Add backend and frontend Dockerfiles with development and production targets.
  - Add `docker-compose.dev.yml` and `docker-compose.prod.yml`.
  - Add VS Code Dev Container configuration.
  - Add nginx reverse proxy configuration.
  - Add `.env.example`.
  - Initialize backend and frontend dependency files.
  - Requirements: 14, 15.

- [x] 2. Database models and migrations
  - Implement SQLAlchemy ORM models for users, ledgers, transactions, preferences, budgets, recurring transactions, suggestions, notifications, and audit logs.
  - Store money as integer minor units.
  - Configure cascade deletion and database foreign keys.
  - Add Alembic migration scripts.
  - Requirements: 2, 6, 8, 9, 10, 15.

- [x] 3. Authentication and account lifecycle
  - Implement registration, login, JWT validation, current-user dependency, and admin dependency.
  - Add optional nickname support.
  - Implement password reset and password change token invalidation.
  - Implement account deletion.
  - Add authentication and account property tests.
  - Requirements: 1, 13, 15.

- [x] 4. Audit log and common API security
  - Add audit log writing helpers.
  - Log important authentication and admin events.
  - Add strict content-type validation where appropriate.
  - Add security response headers.
  - Add precise authentication rate limiting.
  - Requirements: 15.

- [x] 5. Ledger management
  - Implement ledger CRUD.
  - Add owner-only settings.
  - Add subject and category setup.
  - Add ledger deletion cascade behavior.
  - Requirements: 2, 3, 6.

- [x] 6. Default catalog and preference engine
  - Add system categories and item suggestions.
  - Add preference counters for category, item, subject, and location choices.
  - Add hidden preset subject and custom tag behavior.
  - Requirements: 6.

- [x] 7. Transaction core APIs
  - Implement create, list, detail, update, delete, and CSV export APIs.
  - Support receipt mode and item mode.
  - Support transaction date, category, item name, location, necessity, note, and multiple subjects.
  - Preserve stable system item keys while allowing free-text labels.
  - Requirements: 4, 5.

- [x] 8. Transaction wizard frontend
  - Build custom numeric keypad amount entry.
  - Add large calendar date picker.
  - Add category, item, location, necessity, and subject steps.
  - Hide ledger home UI while recording.
  - Add success screen actions.
  - Requirements: 4.

- [x] 9. Budget module
  - Implement budget CRUD.
  - Implement monthly progress calculation.
  - Implement 80% soft warning and 100% over-budget warning.
  - Ensure warning text displays the actual current percentage.
  - Add backend and frontend tests.
  - Requirements: 8.

- [x] 10. Recurring transactions
  - Implement recurring transaction templates.
  - Implement scheduler generation behavior.
  - Support disable, re-enable, edit, and delete.
  - Improve mobile action layout.
  - Requirements: 9.

- [x] 11. Export and statistics
  - Add CSV export.
  - Add monthly totals and category spending summaries.
  - Add category ratio display on ledger home.
  - Requirements: 5, 7.

- [x] 12. Admin panel
  - Add admin-only route protection.
  - Add user, audit, and suggestion views where implemented.
  - Requirements: 13.

- [x] 13. Frontend app shell and i18n
  - Add authenticated layout, app menu, language selection, and notification entry point.
  - Add English, Simplified Chinese, and Japanese locale files.
  - Persist frontend language selection.
  - Add PWA metadata and icons.
  - Requirements: 11, 14.

- [x] 14. Ledger home mobile UX
  - Add title row actions.
  - Move month navigation under the title.
  - Remove page-based transaction navigation.
  - Keep transaction rows compact.
  - Remember monthly summary collapse state on the frontend.
  - Requirements: 7.

- [x] 15. Settings UX
  - Group saveable ledger settings.
  - Keep language outside ledger settings.
  - Use app-styled confirmation popup for ledger deletion.
  - Add compact budget and recurring entry points.
  - Add sharing card layout.
  - Requirements: 2, 8, 9, 10.

- [x] 16. User suggestions
  - Add suggestion submission.
  - Add own/public suggestion tabs.
  - Add public voting.
  - Add admin suggestion review.
  - Requirements: 12.

- [x] 17. Shared ledger backend
  - Add share code support.
  - Add share request workflow.
  - Add read-only and read-write member roles.
  - Add owner approval/rejection APIs.
  - Add member role update and removal.
  - Requirements: 10.

- [x] 18. Profile and notifications
  - Add nickname to registration and profile.
  - Add password change flow.
  - Add notification bell, unread state, list, and deep links.
  - Add share request and shared-transaction notifications.
  - Requirements: 1, 10, 11.

- [x] 19. Shared ledger frontend
  - Add copyable share code UI with hidden default state.
  - Add share request submission flow.
  - Add owner request approval UI.
  - Add shared member list and member management UI.
  - Prevent non-owners from entering ledger settings.
  - Requirements: 10.

- [x] 20. Transaction detail editing
  - Add edit support for item name and location using combobox inputs.
  - Allow both suggestion selection and free text.
  - Preserve system item keys on save.
  - Add tests for translated system labels and free-text locations.
  - Requirements: 5.

- [x] 21. Location and receipt-detail flow
  - Add ledger-level receipt detail setting for receipt mode.
  - Add ledger-level location step mode.
  - Add transaction `location_name`.
  - Add location preference APIs.
  - Add migration and tests.
  - Requirements: 3, 4, 5, 6.

- [x] 22. Documentation split and language cleanup
  - Keep README focused on user-facing overview and quick start.
  - Move developer setup, validation, migrations, and release notes to `DEV.md`.
  - Maintain Markdown spec files in English.
  - Maintain source comments and docstrings in English.
  - Requirements: 14.

## Deferred

- Image attachment user flow.
- Mixed-currency transactions within one ledger.
- Multi-item receipt entry.
- Production CI pipeline automation.
