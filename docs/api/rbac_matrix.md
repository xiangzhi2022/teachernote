# RBAC Permission Matrix

_Last updated: 2025-09-30_

## Role Overview

| Role   | Scope Description |
|--------|-------------------|
| Teacher | Classroom instructors managing live sessions and post-class review. |
| Admin | School administrators handling configuration, reporting, and device oversight. |
| Parent | Guardians with access to curated post-class summaries within consent scope. |

## Permissions by Capability

| Capability | Action | Teacher | Admin | Parent | Notes |
|------------|--------|---------|-------|--------|-------|
| Events | Read | ✅ | ✅ | ❌ | Parents view only curated summaries via analytics. |
| Events | Write | ✅ | ❌ | ❌ | Includes create/update/delete classroom events. |
| Events | Export | ❌ | ✅ | ❌ | Bulk export restricted to Admin for compliance. |
| Analytics | View | ✅ | ✅ | ✅ | Parents see scoped summaries; Teachers/Admin full dashboards. |
| Analytics | Configure | ❌ | ✅ | ❌ | Covers metric thresholds, widgets, and alert rules. |
| Config | Modify | ❌ | ✅ | ❌ | Includes behavior labels, weights, retention policies. |
| Students | View | ✅ | ✅ | ✅ | Parents limited to their child/consent scope. |
| Students | Update | ✅ | ❌ | ❌ | Teacher can annotate notes, statuses; Admin edits via config workflows. |
| Auditing | View | ✅ | ✅ | ❌ | Teacher sees session-level audit, Admin full audit console. |
| Auditing | Export | ❌ | ✅ | ❌ | Audit export requires Admin approval chain. |

## Audit Requirements

- **Teacher**
  - Log event creation, manual edits, deletes (session_id, actor_id, device_id, app_version).
  - Capture local timestamp and confidence metrics for traceability.
  - Retain audit trails for **180 days** with classroom-level scoping.
- **Admin**
  - Record configuration changes with before/after diff, approver_id, and IP address.
  - Include SSO subject and multi-tenant tenant_id for each action.
  - Retain records for **365 days**, replicate to cold storage per compliance.
- **Parent**
  - Log summary views with student_id scope and consent_token reference.
  - Store channel metadata (web/app) and anonymized device fingerprint.
  - Retain access logs for **90 days** or until consent revoked.

## Distribution Checklist

1. Reference this matrix in Taskmaster task notes for RBAC hardening.
2. Share document link in Slack `#m0-m1-daily` with highlight of any changes.
3. Notify client/mobile/audio teams to ensure API usage aligns with permitted scopes.
4. Update OpenAPI `security` sections and GraphQL directives to match this matrix.

