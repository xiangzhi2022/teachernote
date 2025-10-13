# Events Schema Draft

Example Postgres/Timescale schema mapped to the `ClassroomEvent` dataclass:

```sql
CREATE TABLE classroom_events (
    id              BIGSERIAL PRIMARY KEY,
    session_id      TEXT        NOT NULL,
    teacher_id      TEXT        NOT NULL,
    class_id        TEXT        NOT NULL,
    student_id      TEXT        NULL,
    action_type     TEXT        NOT NULL,
    action_value    TEXT        NULL,
    text            TEXT        NOT NULL,
    asr_confidence  NUMERIC(4,3) NOT NULL,
    visibility_scope TEXT       NOT NULL,
    start_index     INTEGER     NULL,
    end_index       INTEGER     NULL,
    start_ms        INTEGER     NULL,
    end_ms          INTEGER     NULL,
    audio_ref       TEXT        NULL,
    metadata        JSONB       NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE classroom_events
    ADD CONSTRAINT ck_classroom_events_action_type CHECK (action_type IN ('speech','wake_word','praise','reminder','question','note','other')),
    ADD CONSTRAINT ck_classroom_events_visibility_scope CHECK (visibility_scope IN ('teacher_only','staff','guardian')),
    ADD CONSTRAINT ck_classroom_events_asr_confidence CHECK (asr_confidence >= 0 AND asr_confidence <= 1);

CREATE INDEX ON classroom_events (session_id, created_at);
CREATE INDEX ON classroom_events (class_id, created_at);
CREATE INDEX ON classroom_events USING GIN (metadata);
```

Use the `metadata` column for dynamic information such as energy scores, model sources, or diagnostic hints that benefit reporting and troubleshooting.
