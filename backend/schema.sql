CREATE TABLE IF NOT EXISTS analysis_logs (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    created_at_utc DATETIME(6) NOT NULL,
    model_id VARCHAR(64) NOT NULL,
    outcome ENUM('identified', 'undecided', 'error') NOT NULL,
    connector VARCHAR(48),
    top_score DOUBLE,
    score_margin DOUBLE,
    elapsed_ms INT UNSIGNED NOT NULL,
    http_status SMALLINT UNSIGNED NOT NULL,
    INDEX analysis_logs_model_time (model_id, created_at_utc)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
