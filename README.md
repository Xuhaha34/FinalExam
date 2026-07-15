# 企业内部意见反馈系统

## 项目基本信息

| 项目属性 | 值 |
| :--- | :--- |
| **项目名称** | Test_EMPLOYEE_ID |
| **工号** | EMPLOYEE_ID |
| **姓名** | 用户1 |
| **项目描述** | 企业内部意见反馈系统，支持意见提交、列表展示、Redis缓存、RabbitMQ消息通知 |

---

## 技术栈

| 分类 | 技术 | 版本 |
| :--- | :--- | :--- |
| **框架** | Spring Boot | 2.7.18 |
| **语言** | Java | 1.8 |
| **数据库** | MySQL | 8.0.33 |
| **缓存** | Redis | 6.x+ |
| **消息队列** | RabbitMQ | 3.x+ |
| **ORM** | MyBatis-Plus | 3.5.3.1 |
| **模板引擎** | Thymeleaf | 2.7.x |
| **JSON处理** | FastJSON | 1.2.83 |

---

## 项目结构

```
Test_EMPLOYEE_ID/
├── pom.xml                                    # Maven依赖配置
└── src/main/
    ├── java/com/example/finalexam/
    │   ├── TestApplication.java          # 启动类
    │   ├── config/
    │   │   ├── RabbitMQConfig.java            # RabbitMQ配置
    │   │   └── RedisConfig.java               # Redis缓存配置
    │   ├── controller/
    │   │   └── FeedbackController.java        # 控制器
    │   ├── consumer/
    │   │   └── FeedbackNoticeConsumer.java    # 消息消费者
    │   ├── entity/
    │   │   └── Feedback.java                  # 实体类
    │   ├── mapper/
    │   │   └── FeedbackMapper.java            # 数据访问层
    │   └── service/
    │       ├── FeedbackService.java           # 业务接口
    │       └── impl/
    │           └── FeedbackServiceImpl.java   # 业务实现
    └── resources/
        ├── application.properties             # 应用配置
        ├── sql/
        │   └── feedback.sql                   # 数据库脚本
        └── templates/
            ├── submit.html                    # 意见提交页面
            └── list.html                      # 意见列表页面
```

---

## 核心功能

### 1. 意见提交
- 用户填写姓名和意见内容
- 提交后保存到MySQL数据库
- 清除Redis缓存以保证数据一致性
- 发送JSON格式消息到RabbitMQ

### 2. 意见列表展示
- 查询所有意见并按时间降序排列
- 使用Redis缓存机制，首次查询后结果缓存10分钟
- 缓存失效或有新数据时自动更新

### 3. RabbitMQ消息通知
- 使用Fanout交换器广播消息
- 消费者监听队列，收到消息后在控制台打印通知

---

## 关键代码解析

### 启动类

```java
@SpringBootApplication
@EnableCaching  // 启用Redis缓存注解
public class TestApplication {
    public static void main(String[] args) {
        SpringApplication.run(TestApplication.class, args);
    }
}
```

### 控制器层 (FeedbackController)

| 方法 | 路径 | 功能 |
| :--- | :--- | :--- |
| `index()` | GET `/` | 首页重定向到提交页面 |
| `toSubmit()` | GET `/submit` | 显示意见提交表单 |
| `doSubmit()` | POST `/submit` | 处理表单提交 |
| `list()` | GET `/list` | 显示意见列表 |

### 业务层(FeedbackServiceImpl)

**提交意见逻辑**
1. 保存到数据库
2. 使用 `@CacheEvict` 清除缓存
3. 组装JSON消息发送到RabbitMQ

```java
@CacheEvict(value = "feedbackList", allEntries = true)
public boolean submitFeedback(Feedback feedback) {
    // 保存到数据库
    int row = feedbackMapper.insert(feedback);
    
    if (success) {
        // 发送RabbitMQ消息
        rabbitTemplate.convertAndSend("feedback.exchange", "", jsonMessage);
    }
    return success;
}
```

**查询意见逻辑**
```java
@Cacheable(value = "feedbackList")
public List<Feedback> getAllFeedback() {
    QueryWrapper<Feedback> wrapper = new QueryWrapper<>();
    wrapper.orderByDesc("create_time");
    return feedbackMapper.selectList(wrapper);
}
```

### RabbitMQ配置

- **交换器类型**: Fanout（扇形广播）
- **交换器名称**: `feedback.exchange`
- **队列名称**: `feedback.queue`
- **绑定方式**: 队列直接绑定到交换器，无需路由键

### Redis配置

- **缓存序列化**: 使用Jackson2JsonRedisSerializer
- **缓存时长**: 10分钟
- **缓存键名**: `feedbackList`

---

## 配置说明

### 数据库配置(`application.properties`)

```properties
# MySQL连接
spring.datasource.url=jdbc:mysql://localhost:3306/FinalExam?useUnicode=true&characterEncoding=utf-8&useSSL=false&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true
spring.datasource.username=root
spring.datasource.password=123456

# Redis配置
spring.redis.host=localhost
spring.redis.port=6379

# RabbitMQ配置
spring.rabbitmq.host=localhost
spring.rabbitmq.port=5672
spring.rabbitmq.username=guest
spring.rabbitmq.password=guest
```

---

## 数据库Double设置

### feedback 表

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | 主键ID |
| `username` | VARCHAR(50) | NOT NULL | 提交人姓名 |
| `content` | TEXT | NOT NULL | 意见内容 |
| `create_time` | DATETIME | DEFAULT CURRENT_TIMESTAMP | 提交时间 |

---

## 运行步骤

### 1. 启动依赖服务

```bash
# 启动MySQL
# 启动Redis
redis-server

# 启动RabbitMQ
# Windows: 服务管理中启动RabbitMQ
```

### 2. 创建数据库

```sql
CREATE DATABASE FinalExam DEFAULT CHARACTER SET utf8mb4;
USE FinalExam;

CREATE TABLE feedback (
    id INT NOT NULL AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 3. 启动应用

```bash
mvn spring-boot:run
```

### 4. 访问地址

| 页面 | URL |
| :--- | :--- |
| 意见提交 | http://localhost:8080/submit |
| 意见列表 | http://localhost:8080/list |

---

## 测试数据

```sql
INSERT INTO feedback (username, content) VALUES
('用户1_EMPLOYEE_ID', '希望公司能够增加员工培训机会，提升专业技能。'),
('用户1_EMPLOYEE_ID', '建议优化办公室的空调系统，夏天太冷冬天太热。');
```

---

## 流程示意图

```
用户请求 → Controller → Service → Mapper → MySQL
                              ↓
                         RabbitMQ消息
                              ↓
                         Consumer接收
                              ↓
                         控制台打印通知

查询请求 → Controller → Service → Redis(缓存)
                                    ↓(缓存失效)
                              MySQL查询 → 更新缓存
```

---

## 注意事项

1. **Redis必须启动**：否则缓存注解会报错
2. **RabbitMQ必须启动**：否则消息发送会失败
3. **数据库必须存在**：运行前需创建 `FinalExam` 数据库
4. **端口配置**：确保MySQL(3306)、Redis(6379)、RabbitMQ(5672)端口未被占用

---

## 日志输出

启动成功日志：
```
===============================================
  Test_EMPLOYEE_ID 启动成功!
  工号: EMPLOYEE_ID  姓名: 用户1
  访问地址: http://localhost:8080/
===============================================
```

消息消费日志：
```
==================================================
[用户1_EMPLOYEE_ID] 消费者收到来自feedback.queue 的消息
[用户1_EMPLOYEE_ID] message = {"employeeId":"EMPLOYEE_ID","employeeName":"用户1",...}
==================================================
```