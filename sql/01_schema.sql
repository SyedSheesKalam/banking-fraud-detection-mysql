-- Banking Fraud Analysis Project (Beginner to Intermediate Level)
-- Tools: MySQL 8.0, Excel, Python (Pandas & NumPy)
-- Simple 3-table relational schema that is easy to explain in interviews.

DROP DATABASE IF EXISTS banking_fraud_simple;
CREATE DATABASE banking_fraud_simple;
USE banking_fraud_simple;

CREATE TABLE customers (
    customer_id    INT PRIMARY KEY,
    full_name      VARCHAR(100) NOT NULL,
    city           VARCHAR(50)  NOT NULL,
    account_type   VARCHAR(20)  NOT NULL, -- current, savings, salary
    monthly_income DECIMAL(12, 2) NOT NULL
);

CREATE TABLE merchants (
    merchant_id   INT PRIMARY KEY,
    merchant_name VARCHAR(100) NOT NULL,
    category      VARCHAR(50)  NOT NULL,
    country       VARCHAR(50)  NOT NULL,
    is_high_risk  TINYINT(1)   NOT NULL DEFAULT 0 -- 1 = high-risk category, 0 = normal
);

CREATE TABLE transactions (
    txn_id      INT PRIMARY KEY,
    customer_id INT NOT NULL,
    merchant_id INT NOT NULL,
    txn_date    DATETIME NOT NULL,
    amount      DECIMAL(12, 2) NOT NULL,
    channel     VARCHAR(25) NOT NULL, -- mobile_app, card_present, web, atm
    city        VARCHAR(50) NOT NULL,
    country     VARCHAR(50) NOT NULL,
    status      VARCHAR(15) NOT NULL, -- approved, declined
    is_fraud    TINYINT(1)  NOT NULL DEFAULT 0, -- 1 = fraud, 0 = normal
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id)
);
