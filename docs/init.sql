CREATE TABLE tickets (
    id VARCHAR(36) NOT NULL,
    passenger_name VARCHAR(100) NOT NULL,
    passenger_email VARCHAR(120) NOT NULL,
    origin VARCHAR(80) NOT NULL,
    destination VARCHAR(80) NOT NULL,
    travel_date DATE NOT NULL,
    price FLOAT NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (id)
);

CREATE INDEX ix_tickets_status ON tickets (status);

CREATE TABLE validations (
    id SERIAL NOT NULL,
    ticket_id VARCHAR(36),
    gate_id VARCHAR(50) NOT NULL,
    result VARCHAR(30) NOT NULL,
    message VARCHAR(200) NOT NULL,
    validated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    PRIMARY KEY (id)
);

CREATE INDEX ix_validations_ticket_id ON validations (ticket_id);

CREATE INDEX ix_validations_result ON validations (result);
