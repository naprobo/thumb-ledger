# Requirements Document

## Introduction

Thumb Ledger is a mobile-first bookkeeping web app for fast daily expense recording. The product prioritizes one-handed phone use, short step-by-step entry screens, multilingual UI, multiple ledgers, shared ledgers, budgets, recurring expenses, notifications, and user suggestions.

The current MVP uses FastAPI, Vue 3, PostgreSQL, Docker Compose, and a one-currency-per-ledger model.

## Glossary

- **User**: A registered account holder. A user may set an optional nickname; nickname is preferred over email for display.
- **Owner**: The user who created a ledger and has full management permissions for it.
- **Ledger**: A bookkeeping container with settings, transactions, budget configuration, members, and recurring templates.
- **Transaction**: One recorded expense, either one receipt or one item depending on ledger mode.
- **Entry Mode**: Ledger-level setting. `receipt` means one receipt per transaction; `item` means one item per transaction.
- **Category**: System-provided budget/statistics dimension such as food, housing, transport, or utilities.
- **Item Name**: Concrete spending name under a category, such as restaurant, rice, rent, taxi, or a user-defined free-text label.
- **Location**: Optional spending location text. Previously used locations are suggested by preference.
- **Subject**: Optional spending target such as self, family, child, or a custom subject.
- **Necessity**: Optional transaction label that indicates whether the expense was unavoidable or could have been skipped.
- **Step Mode**: Ledger-level setting for optional wizard steps. Supported values are `required`, `optional`, and `disabled`.
- **Budget**: Optional ledger-level monthly and annual spending plan.
- **Recurring Transaction**: A template that generates transactions on a schedule.
- **Share Request**: A user request to join another user's ledger.
- **Share Role**: Shared-ledger permission, either `read-only` or `read-write`.
- **Notification**: In-app message for share requests, approvals, shared-ledger activity, and other account events.
- **Suggestion**: User-submitted product feedback that may optionally be public and voted on.
- **Admin**: System administrator with access to admin-only management screens.

## Functional Requirements

### 1. Authentication And Profile

1. The system shall allow registration with unique email, password, and optional nickname.
2. The system shall allow login with email and password and return a JWT access token.
3. Login failures shall not reveal whether email or password was wrong.
4. JWT tokens shall expire according to backend settings.
5. The user profile page shall allow viewing email, editing nickname, and changing password.
6. Password changes shall invalidate previously issued tokens.
7. Password reset shall use a short-lived single-use token sent by email.
8. Users shall be able to delete their own account after confirming their current password.

### 2. Ledger Management

1. Users shall be able to create, list, open, edit, and delete ledgers.
2. A ledger shall have a name, entry mode, default currency, optional budget, and configurable wizard step modes.
3. A ledger shall use one default currency. Mixed-currency transactions are out of scope for the current MVP.
4. Only ledger owners shall be able to open the ledger settings page.
5. Shared users shall be able to open shared ledgers according to their role.
6. Ledger deletion shall remove dependent transactions, members, share requests, subjects, categories, budgets, preferences, and recurring templates.

### 3. Ledger Creation Flow

1. Ledger creation shall be presented as a touch-friendly multi-step wizard.
2. The wizard shall collect ledger name, entry mode, receipt-detail preference when relevant, subject tracking, necessity tracking, location tracking, currency, and budget enablement.
3. If entry mode is `receipt`, the user shall choose whether receipt detail is occasionally recorded or never recorded.
4. Subject, necessity, and location tracking shall each be configured as `required`, `optional`, or `disabled`.
5. The currency step shall use a built-in currency selection list and shall not expose timezone setup in the normal UI.
6. If budget is enabled during ledger creation, the budget wizard shall open after ledger creation.

### 4. Transaction Recording Wizard

1. The transaction wizard shall hide ledger home actions, settings controls, budget panels, and transaction history while recording.
2. The first screen shall be a custom numeric keypad for amount entry, not the system keyboard.
3. The amount screen shall show the selected date and allow date changes through previous-day navigation and a large calendar picker.
4. The calendar picker shall allow today, past dates, and future dates.
5. The wizard shall collect category, optional item name, optional location, optional necessity, and optional subjects according to ledger settings.
6. The location step shall appear after category/item and before necessity.
7. Optional item and location steps shall show a prominent skip option at the top.
8. System item names shall be translated in the UI but saved using stable `item.*` keys.
9. Free-text item and location values shall be saved as user-entered labels.
10. Adding a new location from the wizard shall add it to the list first; the user must then tap it to select and continue.
11. Subject selection shall support multiple selections.
12. Custom subjects shall have a per-user limit of 20 custom labels.
13. Hidden preset subjects shall be hidden only for the current user; custom subjects may be fully deleted.
14. Required step modes shall not show skip actions.
15. After a successful save, the wizard shall show a success screen with large actions to record another transaction or return to the ledger home.

### 5. Transaction Detail And Editing

1. Users with write access shall be able to edit transaction amount, date, category, item name, location, necessity, note, and subjects.
2. Item name and location editing shall support both free text and selecting from suggestions.
3. Transaction detail screens shall use loading states to avoid visible layout jumping during navigation.
4. Returning from detail to ledger home shall not create unstable content jumps.

### 6. Categories, Items, Locations, And Preferences

1. Categories shall be treated as stable budget/statistics groups.
2. The normal user flow shall not encourage one-off category creation for item-level costs.
3. Default categories shall include food, dining, daily goods, clothing, housing, utilities, communication, transport, vehicle, medical, insurance, education, childcare, entertainment, travel, digital goods, subscriptions, social gifts, beauty, taxes/fees, and other.
4. Item suggestions shall be scoped by category.
5. Location suggestions shall be ledger-wide.
6. Suggestions shall be ordered by the current user's selection history where possible.

### 7. Ledger Home

1. The ledger home shall show ledger title, back action, record action, owner-only settings action, month navigation, budget panel, monthly total, transaction list, and category share chart.
2. Month navigation shall be month-based, not page-based.
3. Transaction rows shall be compact and suitable for small mobile screens.
4. The monthly summary collapse state shall be remembered on the frontend while the user navigates months.
5. The budget panel shall show current monthly spending percentage based on actual spending, not a fixed warning threshold.

### 8. Budget

1. Budgets shall be ledger-level and optional.
2. The budget wizard shall support monthly budget, annual budget, and optional category breakdown.
3. If annual budget is skipped, it shall default to monthly budget multiplied by 12.
4. If category breakdown is skipped, default category budgets shall be evenly allocated from the monthly budget.
5. Category breakdown totals may exceed the monthly total, but the UI shall warn before saving.
6. Budget progress shall be calculated from transactions in the selected calendar month.
7. Reaching or exceeding 80% shall produce a soft warning.
8. Exceeding 100% shall produce an over-budget warning.
9. Soft-warning text shall display the actual current percentage.

### 9. Recurring Transactions

1. Users shall be able to create, edit, disable, re-enable, and delete recurring transaction templates.
2. Disabled templates shall remain available for later reactivation.
3. Templates with past or current due dates shall generate due transactions as soon as the scheduler or relevant backend logic processes them.
4. The recurring transaction UI shall use compact actions suitable for mobile screens.

### 10. Shared Ledgers

1. A ledger owner shall be able to display and copy a share code.
2. Share code text shall be hidden by default and only copyable when visible.
3. A user shall be able to request read-only or read-write access with a share code.
4. After submitting a share request, the requester shall return to the ledger list and see a pending notification.
5. Owners shall be able to approve or reject share requests.
6. Shared-member rows shall show display name and role on one line where possible.
7. Owners shall be able to change a member's role and remove shared access.
8. When a shared user records a transaction, the owner shall receive a notification that can open the transaction detail.

### 11. Notifications

1. Authenticated pages shall show a notification bell near the main menu.
2. Unread notifications shall show a visible unread indicator.
3. Notification lists shall include share requests, approval results, pending request status, and shared-ledger activity.
4. Toast messages shall float near the top under the app bar and remain visually centered.

### 12. Suggestions

1. Users shall be able to submit product suggestions from the authenticated menu.
2. Suggestions may be private or public.
3. Users shall be able to view their own suggestions.
4. Public suggestions shall support one current support/opposition vote per user.
5. Administrators shall be able to view submitted suggestions in the admin panel.

### 13. Admin

1. Administrators shall be able to enter the admin panel from the authenticated menu when their account has admin privileges.
2. The admin panel shall support user management, audit views, system configuration where implemented, and suggestion review.

### 14. Internationalization And PWA

1. The UI shall support English, Simplified Chinese, and Japanese.
2. Language selection shall be a user-level setting, not a ledger setting.
3. The selected language shall be remembered on the frontend.
4. PWA metadata shall provide localized names and icons for home-screen installation.
5. Source comments and project Markdown documentation shall be maintained in English.

### 15. Security And Audit

1. Passwords shall be hashed using bcrypt with a sufficiently strong work factor.
2. Authentication endpoints shall use precise rate limiting.
3. Security headers shall be applied to backend responses.
4. Important events such as login, failed login, share changes, admin actions, and account deletion shall be audit logged.
5. Audit logs shall be insert-only from application code.

## Deferred Or Out Of Scope

- Image attachments are deferred.
- Mixed-currency transactions inside a single ledger are deferred.
- Multi-item receipt entry is deferred; receipt mode records one receipt-level transaction with optional detail fields.
