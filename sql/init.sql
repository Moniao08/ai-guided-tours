-- 灵山胜境管理后台数据库初始化脚本
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 创建数据库
CREATE DATABASE IF NOT EXISTS linghan_admin DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE linghan_admin;

-- 管理员用户表
CREATE TABLE IF NOT EXISTS `admin_users` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `username` VARCHAR(50) NOT NULL UNIQUE,
  `password_hash` VARCHAR(255) NOT NULL,
  `nickname` VARCHAR(100) DEFAULT NULL,
  `role` VARCHAR(20) DEFAULT 'editor',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `last_login` DATETIME DEFAULT NULL,
  INDEX `idx_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 知识库表
CREATE TABLE IF NOT EXISTS `knowledge_base` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `category` VARCHAR(50) NOT NULL,
  `question` TEXT NOT NULL,
  `question_variants` TEXT,
  `answer` TEXT NOT NULL,
  `keywords` TEXT,
  `interest_tags` TEXT,
  `confidence` FLOAT DEFAULT 0.95,
  `difficulty` VARCHAR(20) DEFAULT 'easy',
  `status` TINYINT DEFAULT 1,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX `idx_category` (`category`),
  INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 聊天记录表
CREATE TABLE IF NOT EXISTS `chat_logs` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `session_id` VARCHAR(100) DEFAULT NULL,
  `user_id` VARCHAR(100) DEFAULT NULL,
  `query` TEXT NOT NULL,
  `answer` TEXT,
  `sentiment` VARCHAR(20) DEFAULT NULL,
  `rating` TINYINT DEFAULT NULL,
  `duration` FLOAT DEFAULT NULL,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX `idx_session_id` (`session_id`),
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 每日统计表
CREATE TABLE IF NOT EXISTS `daily_stats` (
  `id` BIGINT PRIMARY KEY AUTO_INCREMENT,
  `stat_date` DATE NOT NULL UNIQUE,
  `voice_requests` INT DEFAULT 0,
  `text_requests` INT DEFAULT 0,
  `total_requests` INT DEFAULT 0,
  `avg_response_time` FLOAT DEFAULT 0,
  `satisfaction_score` FLOAT DEFAULT 0,
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX `idx_stat_date` (`stat_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 插入默认管理员账号 (密码: <请自行设置强密码，见 README>)
-- BCrypt hash: $2a$10$REPLACEME_GENERATE_YOUR_OWN_BCRYPT_HASH_xxxxxxxxxxxxxxxxxx
INSERT INTO `admin_users` (`username`, `password_hash`, `nickname`, `role`) VALUES
('admin', '$2a$10$REPLACEME_GENERATE_YOUR_OWN_BCRYPT_HASH_xxxxxxxxxxxxxxxxxx', '系统管理员', 'admin');

-- 插入示例知识库数据
INSERT INTO `knowledge_base` (`category`, `question`, `question_variants`, `answer`, `keywords`, `interest_tags`, `confidence`, `difficulty`, `status`) VALUES
('scenic_overview', '灵山胜境在哪里？', '["灵山地址", "怎么去灵山"]', '灵山胜境位于江苏省无锡市滨湖区马山镇，是国家5A级旅游景区、世界佛教论坛永久会址。', '["位置", "地址", "无锡"]', '["实用"]', 0.98, 'easy', 1),
('scenic_overview', '灵山胜境开放时间？', '["开门时间", "几点开门"]', '灵山胜境开放时间为07:00-17:30。建议上午9点前入园，可避开人流高峰。', '["开放", "时间"]', '["实用"]', 0.95, 'easy', 1),
('scenic_overview', '门票多少钱？', '["票价", "门票价格"]', '门票价格约210元/人，包含灵山大佛、九龙灌浴、灵山梵宫、五印坛城等景点。', '["门票", "价格"]', '["实用"]', 0.95, 'easy', 1),
('spot_introduction', '灵山大佛有多高？', '["大佛高度", "佛像高度"]', '灵山大佛是目前世界上最高的户外青铜佛像，总高88米（佛体79米，莲花座9米），共用铜725吨。', '["灵山大佛", "高度", "88米"]', '["景点", "建筑"]', 0.98, 'medium', 1),
('spot_introduction', '什么是九龙灌浴？', '["九龙灌浴介绍"]', '九龙灌浴是灵山胜境最具代表性的动态景观，依据佛祖诞生传说而建，是大型音乐喷泉雕塑，呈现"花开见佛、九龙灌浴"的壮观场景。', '["九龙灌浴", "佛祖诞生"]', '["景点", "佛教文化"]', 0.98, 'medium', 1),
('spot_introduction', '灵山梵宫有什么特色？', '["梵宫介绍"]', '灵山梵宫被誉为"佛教艺术殿堂"，建筑面积7.2万平方米，投资18亿元，内部有东阳木雕、敦煌壁画等艺术珍品。', '["灵山梵宫", "艺术", "木雕"]', '["景点", "建筑"]', 0.98, 'medium', 1),
('history_culture', '灵山胜境是怎么来的？', '["历史", "起源"]', '灵山胜境历史可追溯至唐代，玄奘法师取经归来后，赐名"小灵山"，由此得名。', '["历史", "玄奘", "唐代"]', '["历史"]', 0.98, 'medium', 1),
('history_culture', '为什么叫"东方佛国"？', '["佛教圣地"]', '灵山胜境是国家5A级旅游景区、世界佛教论坛永久会址，被誉为"东方佛国"、"太湖佛国"。', '["佛教", "5A"]', '["历史", "佛教文化"]', 0.95, 'medium', 1),
('faq', '可以摸佛脚吗？', '["摸佛", "登顶"]', '可以的！登顶后可以摸佛脚，这是灵山两大祈福体验之一（另一个是摸"天下第一掌"）。', '["佛脚", "祈福"]', '["实用", "祈福"]', 0.98, 'easy', 1),
('faq', '有素斋吗？', '["素食", "餐饮"]', '有的，景区内有多家素食餐厅：梵宫素斋自助（50元）、如意面馆套餐（35元）、灵山精舍素斋（环境优雅）。', '["素食", "餐饮"]', '["实用", "美食"]', 0.95, 'easy', 1),
('personalized', '带小朋友怎么游玩？', '["亲子路线", "儿童"]', '亲子路线（4小时）：南门→九龙灌浴→摸"天下第一掌"→百子戏弥勒→梵宫→五印坛城→出口。体验：登佛脚、观"吉祥颂"演出。', '["亲子", "路线", "儿童"]', '["个性化", "亲子"]', 0.95, 'easy', 1);

-- 插入示例每日统计数据
INSERT INTO `daily_stats` (`stat_date`, `voice_requests`, `text_requests`, `total_requests`, `avg_response_time`, `satisfaction_score`) VALUES
(DATE_SUB(CURDATE(), INTERVAL 6 DAY), 45, 32, 77, 2.5, 4.2),
(DATE_SUB(CURDATE(), INTERVAL 5 DAY), 52, 38, 90, 2.3, 4.5),
(DATE_SUB(CURDATE(), INTERVAL 4 DAY), 38, 28, 66, 2.8, 4.1),
(DATE_SUB(CURDATE(), INTERVAL 3 DAY), 61, 45, 106, 2.1, 4.6),
(DATE_SUB(CURDATE(), INTERVAL 2 DAY), 48, 35, 83, 2.4, 4.3),
(DATE_SUB(CURDATE(), INTERVAL 1 DAY), 55, 40, 95, 2.2, 4.4),
(CURDATE(), 30, 25, 55, 2.6, 4.2);

-- 插入示例聊天记录
INSERT INTO `chat_logs` (`session_id`, `user_id`, `query`, `answer`, `sentiment`, `rating`, `duration`, `created_at`) VALUES
('session_001', 'user_001', '灵山胜境在哪里？', '灵山胜境位于江苏省无锡市滨湖区马山镇...', 'positive', 5, 1.8, NOW() - INTERVAL 2 HOUR),
('session_002', 'user_002', '门票多少钱？', '门票价格约210元/人...', 'positive', 4, 1.5, NOW() - INTERVAL 1 HOUR),
('session_003', 'user_003', '大佛有多高？', '灵山大佛是目前世界上最高的户外青铜佛像，总高88米...', 'positive', 5, 2.1, NOW() - INTERVAL 30 MINUTE);

-- 完成
SELECT '数据库初始化完成！' AS message;
SELECT '默认管理员账号: admin / <请自行设置强密码，见 README>' AS account;