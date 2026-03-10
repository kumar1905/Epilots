-- Run these commands in your MySQL client (e.g., MySQL Workbench or Command Line)
-- First, ensure you are using the correct database
USE epilots;

-- Update the Remote_User_epilots_landing_type table to match the new UI requirements
ALTER TABLE Remote_User_epilots_landing_type 
ADD COLUMN Confidence_Score DOUBLE DEFAULT 0.0,
ADD COLUMN Risk_Level VARCHAR(100) DEFAULT 'Low',
ADD COLUMN Stability_Score DOUBLE DEFAULT 0.0,
ADD COLUMN Weight_Impact DOUBLE DEFAULT 0.0,
ADD COLUMN Hard_Landing_Prob DOUBLE DEFAULT 0.0,
ADD COLUMN Soft_Landing_Prob DOUBLE DEFAULT 0.0,
ADD COLUMN Timestamp DATETIME(6) DEFAULT CURRENT_TIMESTAMP(6);

-- Note: If the columns already exist from a previous attempt, you might get an error.
-- You can safely ignore individual "Duplicate column" errors if you run them one by one.
