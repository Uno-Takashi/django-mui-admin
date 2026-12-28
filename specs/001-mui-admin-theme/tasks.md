# Tasks: Material UI theme for the Django admin

**Input**: spec.md, plan.md, research.md, data-model.md, contracts/public-api.md

**Tests**: requested by the user; each story includes them.

## Phase 1: Setup

- [x] T001 Package metadata and tool configuration in pyproject.toml, noxfile.py
- [x] T002 Dev Container in .devcontainer/
- [x] T003 Feasibility: the look of Material UI without React, research.md R6
- [x] T004 Asset build (Material UI, icons, Roboto, Chart.js) in frontend/

## Phase 2: Foundational

- [x] T005 [P] Domain rules in src/mui_admin/domain/
- [x] T006 Use cases and ports in src/mui_admin/application/
- [x] T007 Django adapters, compat.py, sites.py, apps.py, checks.py
- [x] T008 First template tags in src/mui_admin/templatetags/mui_admin.py
- [x] T009 Example project in tests/example/
- [x] T010 [P] Unit tests, including the dependency rule, in tests/unit/

## Phase 3: User Story 1 - A themed admin without code changes (P1)

- [x] T011 [US1] Page frame: base, sidebar, header, theme switch in templates/admin/base.html
- [x] T012 [US1] List, form, inline, delete, history, index, login and password templates
- [x] T013 [US1] Bridge CSS for Django's generated markup in frontend/src/bridge.css
- [x] T014 [US1] Page tests with plain admin classes in tests/integration/test_frame.py, test_lists.py and test_other_pages.py

## Phase 4: User Story 2 - Several Django versions (P1)

- [x] T015 [US2] Nonce tags and change form actions, tests in tests/integration/test_compat.py
- [x] T016 [US2] Run the version matrix with nox

## Phase 5: User Story 3 - Branding and navigation (P2)

- [x] T017 [US3] Settings-driven branding, colours, navigation, tabs, languages, login
- [x] T018 [US3] Tests in tests/integration/test_settings.py

## Phase 6: User Story 4 - Actions (P2)

- [x] T019 [US4] Actions and dialogs in admin/actions.py, decorators.py
- [x] T020 [US4] Tests in tests/integration/test_actions.py

## Phase 7: User Story 5 - Finding records (P2)

- [x] T021 [US5] Display decorator, sections, paginator, ordering
- [x] T022 [US5] Filters in contrib/filters/
- [x] T023 [US5] Tests in tests/integration/test_list_options.py and test_filters.py

## Phase 8: User Story 6 - Forms (P2)

- [x] T024 [US6] Tabs, conditional fields, unsaved warning, widgets
- [x] T025 [US6] Inline options and inlines without a foreign key
- [x] T026 [US6] Tests in tests/integration/test_forms.py and test_inlines.py

## Phase 9: User Story 7 - Command search (P3)

- [x] T027 [US7] Search use case, endpoint, dialog and tests

## Phase 10: User Story 8 - Dashboard (P3)

- [x] T028 [US8] Components, charts and tests

## Phase 11: Polish

- [x] T029 Translations
- [x] T030 Browser tests with a strict policy in tests/e2e/
- [x] T031 Pictures of the parts beside the real components in tests/e2e/test_looks.py; review in light, dark and mobile
- [x] T032 README, docs/, docs/limits.md, THIRD_PARTY_NOTICES.md, CHANGELOG.md, CI workflow
- [x] T033 Build the wheel and install it into an empty project

## Dependencies

Setup, then Foundational, then US1. US2 to US8 depend on US1 only. Polish comes last.
