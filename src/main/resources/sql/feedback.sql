-- ============================================================
-- 建表 SQL: feedback 表

-- ============================================================


CREATE DATABASE IF NOT EXISTS finalexam DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE finalexam;


DROP TABLE IF EXISTS feedback;


CREATE TABLE feedback (
    id INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    username VARCHAR(50) NOT NULL COMMENT '提交人姓名',
    content TEXT NOT NULL COMMENT '意见内容',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='员工意见反馈表';


INSERT INTO feedback (username, content, create_time) VALUES
('测试用户1', '希望公司能够增加员工培训机会，提升专业技能。', NOW()),
('测试用户2', '建议优化办公室的空调系统，夏天太冷冬天太热。', NOW());


SELECT * FROM feedback;