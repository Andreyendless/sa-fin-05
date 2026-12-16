CREATE TABLE checkout_order (
    order_id UUID PRIMARY KEY,
    partner_ref TEXT NOT NULL,
    external_order_ref TEXT NOT NULL,
    UNIQUE (partner_ref, external_order_ref)
);

CREATE TABLE installment_application (
    operation_id UUID PRIMARY KEY,
    order_id UUID NOT NULL REFERENCES checkout_order (order_id),
    bank_ref TEXT NOT NULL,
    bank_application_ref TEXT,
    application_status VARCHAR(24) NOT NULL,
    order_amount NUMERIC(19,4) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    hold_ref TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    UNIQUE (order_id, operation_id)
);

CREATE TABLE payment_confirmation (
    order_id UUID PRIMARY KEY REFERENCES checkout_order (order_id),
    operation_id UUID NOT NULL UNIQUE REFERENCES installment_application (operation_id),
    payment_result_ref TEXT NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL,
    FOREIGN KEY (order_id, operation_id)
        REFERENCES installment_application (order_id, operation_id)
);

CREATE TABLE process_event (
    event_id UUID PRIMARY KEY,
    order_id UUID NOT NULL REFERENCES checkout_order (order_id),
    operation_id UUID REFERENCES installment_application (operation_id),
    event_type VARCHAR(32) NOT NULL,
    event_code VARCHAR(32),
    occurred_at TIMESTAMPTZ NOT NULL,
    FOREIGN KEY (order_id, operation_id)
        REFERENCES installment_application (order_id, operation_id)
);

CREATE TABLE checkout_validation (
    check_id UUID PRIMARY KEY,
    operation_id UUID NOT NULL REFERENCES installment_application (operation_id),
    checked_amount NUMERIC(19,4) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    hold_ref TEXT NOT NULL,
    hold_active BOOLEAN NOT NULL,
    checked_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE consent_record (
    operation_id UUID PRIMARY KEY REFERENCES installment_application (operation_id),
    recorded_at TIMESTAMPTZ NOT NULL,
    text_version TEXT,
    evidence_ref TEXT
);

CREATE TABLE terms_snapshot (
    operation_id UUID NOT NULL REFERENCES installment_application (operation_id),
    terms_kind VARCHAR(24) NOT NULL CHECK (terms_kind IN ('CONFIRMED', 'FINAL')),
    term_value SMALLINT NOT NULL,
    term_unit VARCHAR(12) NOT NULL,
    rate_pct NUMERIC(9,4),
    monthly_payment NUMERIC(19,4) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (operation_id, terms_kind)
);


