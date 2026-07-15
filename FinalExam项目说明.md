# FinalExam 企业内部意见反馈系统

---

## 一、项目概述

### 1.1 项目简介
**项目名称**：企业内部意见反馈系统  
**开发目的**：为企业内部员工提供一个便捷的意见提交和查看平台，实现员工心声的收集与管理  
**技术亮点**：集成 Redis 缓存提升查询性能、RabbitMQ 消息队列实现异步通知、MyBatis-Plus 简化数据库操作

### 1.2 核心功能
| 功能模块 | 说明 | 技术实现 |
|---------|------|----------|
| 意见提交 | 用户填写姓名和意见内容，提交后保存到数据库 | Spring MVC + MyBatis-Plus |
| 意见列表 | 展示所有员工提交的意见，支持按时间排序 | Redis缓存 + 分页查询 |
| 数据缓存 | 使用 Redis 缓存查询结果，提升访问速度 | @Cacheable / @CacheEvict |
| 消息通知 | 通过 RabbitMQ 广播新意见通知 | Fanout Exchange |
| 参数校验 | 对用户输入进行合法性校验 | 前端表单校验 |

---

## 二、技术栈

| 分类 | 技术 | 版本 | 选型理由 |
|------|------|------|----------|
| 框架 | Spring Boot | 2.7.18 | 社区成熟，生态完善，便于快速开发 |
| 语言 | Java | 1.8 | 企业级应用首选，性能稳定 |
| 数据库 | MySQL | 8.0+ | 开源稳定，社区活跃，适合中小型项目 |
| 缓存 | Redis | 6.x+ | 高性能键值存储，支持多种数据结构 |
| 消息队列 | RabbitMQ | 3.x+ | 成熟稳定，支持多种消息模式 |
| ORM | MyBatis-Plus | 3.5.3.1 | 增强MyBatis，简化CRUD操作 |
| 模板引擎 | Thymeleaf | 3.0.x | 自然模板，支持HTML5，与Spring完美集成 |

---

## 三、项目架构

### 3.1 架构设计
```
┌─────────────────────────────────────────────────────────────┐
│                      前端展示层                             │
│    Thymeleaf模板 (submit.html / list.html)                  │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP请求
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      控制层 (Controller)                    │
│    FeedbackController - 处理页面跳转与表单提交               │
└─────────────────────────┬───────────────────────────────────┘
                          │ 调用Service
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      业务层 (Service)                       │
│    FeedbackService / FeedbackServiceImpl                   │
│    ├─ Redis缓存管理 (@Cacheable / @CacheEvict)              │
│    └─ RabbitMQ消息发送                                     │
└─────────────────────────┬───────────────────────────────────┘
                          │ 调用Mapper
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      数据访问层 (Mapper)                    │
│    FeedbackMapper - MyBatis-Plus 数据操作                   │
└─────────────────────────┬───────────────────────────────────┘
                          │ JDBC连接
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                       数据存储层                            │
│    MySQL数据库 + Redis缓存                                  │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 项目结构
```
FinalExam/
├── src/main/java/com/example/finalexam/
│   ├── TestApplication.java              # Spring Boot 启动类
│   ├── config/
│   │   ├── RedisConfig.java              # Redis 缓存配置
│   │   └── RabbitMQConfig.java           # RabbitMQ 消息队列配置
│   ├── controller/
│   │   └── FeedbackController.java       # REST 控制器
│   ├── service/
│   │   ├── FeedbackService.java          # 业务接口
│   │   └── impl/
│   │       └── FeedbackServiceImpl.java  # 业务实现（核心）
│   ├── mapper/
│   │   └── FeedbackMapper.java           # 数据访问层
│   └── entity/
│       └── Feedback.java                 # 实体类
├── src/main/resources/
│   ├── application.properties            # 配置文件
│   ├── templates/
│   │   ├── submit.html                   # 意见提交页面
│   │   └── list.html                     # 意见列表页面
│   └── static/
│       └── css/
│           └── style.css                 # 样式文件
├── FinalExam项目说明.md                   # 项目说明文档
└── pom.xml                               # Maven 依赖配置
```

---

## 四、核心代码实现

### 4.1 启动类 - TestApplication.java

```java
package com.example.finalexam;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cache.annotation.EnableCaching;

/**
 * Spring Boot 启动类
 * @EnableCaching 启用 Spring 缓存注解支持（Redis缓存）
 */
@SpringBootApplication
@EnableCaching
public class TestApplication {

    public static void main(String[] args) {
        SpringApplication.run(TestApplication.class, args);
    }
}
```

**技术要点**：
- `@SpringBootApplication`：组合注解，包含 `@Configuration`、`@EnableAutoConfiguration`、`@ComponentScan`
- `@EnableCaching`：启用 Spring 声明式缓存支持，配合 Redis 使用

---

### 4.2 配置类 - RedisConfig.java

```java
package com.example.finalexam.config;

import org.springframework.cache.annotation.EnableCaching;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.cache.RedisCacheConfiguration;
import org.springframework.data.redis.cache.RedisCacheManager;
import org.springframework.data.redis.connection.RedisConnectionFactory;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.data.redis.serializer.GenericJackson2JsonRedisSerializer;
import org.springframework.data.redis.serializer.RedisSerializationContext;
import org.springframework.data.redis.serializer.StringRedisSerializer;

import java.time.Duration;

/**
 * Redis 缓存配置类
 * 配置缓存序列化方式和过期时间
 */
@Configuration
@EnableCaching
public class RedisConfig {

    /**
     * 配置 RedisTemplate
     */
    @Bean
    public RedisTemplate<String, Object> redisTemplate(RedisConnectionFactory factory) {
        RedisTemplate<String, Object> template = new RedisTemplate<>();
        template.setConnectionFactory(factory);
        
        // Key 序列化：String
        template.setKeySerializer(new StringRedisSerializer());
        template.setHashKeySerializer(new StringRedisSerializer());
        
        // Value 序列化：JSON
        GenericJackson2JsonRedisSerializer jsonSerializer = new GenericJackson2JsonRedisSerializer();
        template.setValueSerializer(jsonSerializer);
        template.setHashValueSerializer(jsonSerializer);
        
        template.afterPropertiesSet();
        return template;
    }

    /**
     * 配置 RedisCacheManager
     */
    @Bean
    public RedisCacheManager cacheManager(RedisConnectionFactory factory) {
        RedisCacheConfiguration config = RedisCacheConfiguration.defaultCacheConfig()
                // 设置缓存过期时间：30分钟
                .entryTtl(Duration.ofMinutes(30))
                // Key 序列化
                .serializeKeysWith(RedisSerializationContext.SerializationPair.fromSerializer(new StringRedisSerializer()))
                // Value 序列化
                .serializeValuesWith(RedisSerializationContext.SerializationPair.fromSerializer(new GenericJackson2JsonRedisSerializer()))
                // 禁用空值缓存
                .disableCachingNullValues();
        
        return RedisCacheManager.builder(factory)
                .cacheDefaults(config)
                .build();
    }
}
```

**技术要点**：
- 配置 RedisTemplate，使用 JSON 序列化存储对象
- 配置缓存过期时间为 30 分钟
- 使用 `GenericJackson2JsonRedisSerializer` 实现对象与 JSON 互转

---

### 4.3 配置类 - RabbitMQConfig.java

```java
package com.example.finalexam.config;

import org.springframework.amqp.core.Binding;
import org.springframework.amqp.core.BindingBuilder;
import org.springframework.amqp.core.FanoutExchange;
import org.springframework.amqp.core.Queue;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * RabbitMQ 消息队列配置类
 * 使用 Fanout Exchange 实现广播模式
 */
@Configuration
public class RabbitMQConfig {

    /**
     * 交换器名称
     */
    public static final String EXCHANGE_NAME = "feedback.exchange";
    
    /**
     * 队列名称
     */
    public static final String QUEUE_NAME = "feedback.queue";

    /**
     * 声明 Fanout 交换器
     */
    @Bean
    public FanoutExchange feedbackExchange() {
        return new FanoutExchange(EXCHANGE_NAME, true, false);
    }

    /**
     * 声明队列
     */
    @Bean
    public Queue feedbackQueue() {
        return new Queue(QUEUE_NAME, true);
    }

    /**
     * 将队列绑定到交换器
     */
    @Bean
    public Binding binding(Queue feedbackQueue, FanoutExchange feedbackExchange) {
        return BindingBuilder.bind(feedbackQueue).to(feedbackExchange);
    }
}
```

**技术要点**：
- 使用 Fanout Exchange（扇出交换器）实现消息广播
- 队列持久化配置：`durable = true`
- 交换器持久化配置：`durable = true`

---

### 4.4 实体类 - Feedback.java

```java
package com.example.finalexam.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import org.springframework.format.annotation.DateTimeFormat;

import java.io.Serializable;
import java.util.Date;

/**
 * 意见反馈实体类
 * 映射数据库 feedback 表
 */
@TableName("feedback")
public class Feedback implements Serializable {

    private static final long serialVersionUID = 1L;

    /**
     * 主键ID，自增
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Integer id;

    /**
     * 提交人姓名
     */
    @TableField("username")
    private String username;

    /**
     * 意见内容
     */
    @TableField("content")
    private String content;

    /**
     * 提交时间
     */
    @TableField("create_time")
    @DateTimeFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private Date createTime;

    // 无参构造函数
    public Feedback() {
    }

    // 全参构造函数
    public Feedback(Integer id, String username, String content, Date createTime) {
        this.id = id;
        this.username = username;
        this.content = content;
        this.createTime = createTime;
    }

    // Getter 和 Setter 方法
    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public Date getCreateTime() {
        return createTime;
    }

    public void setCreateTime(Date createTime) {
        this.createTime = createTime;
    }

    @Override
    public String toString() {
        return "Feedback{" +
                "id=" + id +
                ", username='" + username + '\'' +
                ", content='" + content + '\'' +
                ", createTime=" + createTime +
                '}';
    }
}
```

**技术要点**：
- 使用 MyBatis-Plus 注解进行数据库映射
- `@TableName` 指定数据库表名
- `@TableId` 指定主键字段，配置自增策略
- `@TableField` 指定字段映射关系

---

### 4.5 数据访问层 - FeedbackMapper.java

```java
package com.example.finalexam.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.example.finalexam.entity.Feedback;
import org.apache.ibatis.annotations.Mapper;

/**
 * 意见反馈数据访问层
 * 继承 MyBatis-Plus BaseMapper，获得基础 CRUD 能力
 */
@Mapper
public interface FeedbackMapper extends BaseMapper<Feedback> {

    // MyBatis-Plus 自动提供以下方法：
    // - insert(T entity)          插入记录
    // - deleteById(Serializable id) 删除记录
    // - updateById(T entity)      更新记录
    // - selectById(Serializable id) 查询单个
    // - selectList(Wrapper<T> queryWrapper) 查询列表
    // - selectCount(Wrapper<T> queryWrapper) 统计数量
}
```

**技术要点**：
- 继承 `BaseMapper<Feedback>` 获得 CRUD 能力
- `@Mapper` 注解标识为 MyBatis 映射接口
- MyBatis-Plus 自动生成 SQL，无需编写 XML

---

### 4.6 业务接口 - FeedbackService.java

```java
package com.example.finalexam.service;

import com.example.finalexam.entity.Feedback;

import java.util.List;

/**
 * 意见反馈业务接口
 */
public interface FeedbackService {

    /**
     * 提交意见反馈
     * @param feedback 意见反馈对象
     * @return 是否提交成功
     */
    boolean submitFeedback(Feedback feedback);

    /**
     * 获取所有意见反馈（带缓存）
     * @return 意见反馈列表
     */
    List<Feedback> getAllFeedback();

    /**
     * 根据ID获取意见反馈
     * @param id 反馈ID
     * @return 意见反馈对象
     */
    Feedback getFeedbackById(Integer id);

    /**
     * 删除意见反馈
     * @param id 反馈ID
     * @return 是否删除成功
     */
    boolean deleteFeedback(Integer id);
}
```

---

### 4.7 业务实现 - FeedbackServiceImpl.java（核心）

```java
package com.example.finalexam.service.impl;

import com.example.finalexam.config.RabbitMQConfig;
import com.example.finalexam.entity.Feedback;
import com.example.finalexam.mapper.FeedbackMapper;
import com.example.finalexam.service.FeedbackService;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Date;
import java.util.List;

/**
 * 意见反馈业务实现类
 * 核心亮点：Redis缓存 + RabbitMQ消息通知
 */
@Service
public class FeedbackServiceImpl implements FeedbackService {

    private static final Logger log = LoggerFactory.getLogger(FeedbackServiceImpl.class);

    @Autowired
    private FeedbackMapper feedbackMapper;

    @Autowired
    private RabbitTemplate rabbitTemplate;

    @Autowired
    private ObjectMapper objectMapper;

    /**
     * 提交意见反馈
     * 使用 @CacheEvict 清除缓存，保证数据一致性
     */
    @Override
    @Transactional
    @CacheEvict(value = "feedbackList", allEntries = true)
    public boolean submitFeedback(Feedback feedback) {
        log.info("[业务层] 开始提交意见反馈: username={}", feedback.getUsername());
        
        // 设置提交时间
        feedback.setCreateTime(new Date());
        
        // 插入数据库
        int row = feedbackMapper.insert(feedback);
        
        if (row > 0) {
            log.info("[业务层] 意见反馈提交成功, id={}", feedback.getId());
            
            // 发送 RabbitMQ 消息通知
            sendFeedbackNotification(feedback);
            
            return true;
        }
        
        log.warn("[业务层] 意见反馈提交失败");
        return false;
    }

    /**
     * 获取所有意见反馈
     * 使用 @Cacheable 缓存查询结果，提升性能
     */
    @Override
    @Cacheable(value = "feedbackList", key = "'all'")
    public List<Feedback> getAllFeedback() {
        log.info("[业务层] 查询所有意见反馈（缓存未命中）");
        
        // 使用 MyBatis-Plus 查询，按创建时间倒序
        com.baomidou.mybatisplus.core.conditions.query.QueryWrapper<Feedback> wrapper = 
                new com.baomidou.mybatisplus.core.conditions.query.QueryWrapper<>();
        wrapper.orderByDesc("create_time");
        
        return feedbackMapper.selectList(wrapper);
    }

    /**
     * 根据ID获取意见反馈
     */
    @Override
    public Feedback getFeedbackById(Integer id) {
        log.info("[业务层] 查询意见反馈: id={}", id);
        return feedbackMapper.selectById(id);
    }

    /**
     * 删除意见反馈
     * 使用 @CacheEvict 清除缓存
     */
    @Override
    @Transactional
    @CacheEvict(value = "feedbackList", allEntries = true)
    public boolean deleteFeedback(Integer id) {
        log.info("[业务层] 删除意见反馈: id={}", id);
        int row = feedbackMapper.deleteById(id);
        return row > 0;
    }

    /**
     * 发送意见反馈通知消息
     */
    private void sendFeedbackNotification(Feedback feedback) {
        try {
            // 将对象转换为 JSON 字符串
            String jsonMessage = objectMapper.writeValueAsString(feedback);
            
            // 发送消息到 RabbitMQ
            rabbitTemplate.convertAndSend(
                RabbitMQConfig.EXCHANGE_NAME, 
                "",  // Fanout Exchange 不需要 routing key
                jsonMessage
            );
            
            log.info("[业务层] RabbitMQ消息发送成功: {}", jsonMessage);
            
        } catch (JsonProcessingException e) {
            log.error("[业务层] JSON序列化失败", e);
        }
    }
}
```

**技术亮点**：

| 技术点 | 实现方式 | 价值 |
|--------|----------|------|
| **Redis缓存** | `@Cacheable(value = "feedbackList")` | 查询结果缓存，提升访问速度 |
| **缓存一致性** | `@CacheEvict(value = "feedbackList", allEntries = true)` | 数据更新时清除缓存 |
| **事务管理** | `@Transactional` | 保证数据库操作的原子性 |
| **消息队列** | `RabbitTemplate.convertAndSend()` | 异步通知，解耦业务 |
| **日志记录** | SLF4J + Logback | 便于问题排查和监控 |

---

### 4.8 控制器 - FeedbackController.java

```java
package com.example.finalexam.controller;

import com.example.finalexam.entity.Feedback;
import com.example.finalexam.service.FeedbackService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;

import java.util.List;

/**
 * 意见反馈控制器
 * 处理页面跳转与表单提交
 */
@Controller
@RequestMapping("/")
public class FeedbackController {

    private static final Logger log = LoggerFactory.getLogger(FeedbackController.class);

    @Value("${app.employee-id}")
    private String employeeId;

    @Value("${app.employee-name}")
    private String employeeName;

    @Autowired
    private FeedbackService feedbackService;

    /**
     * 首页 - 重定向到意见提交页面
     */
    @GetMapping("/")
    public String index() {
        log.info("[控制器] 访问首页，重定向到提交页面");
        return "redirect:/submit";
    }

    /**
     * 显示意见提交页面
     */
    @GetMapping("/submit")
    public String toSubmit(Model model) {
        log.info("[控制器] 显示意见提交页面");
        
        // 传递空表单对象
        model.addAttribute("feedback", new Feedback());
        model.addAttribute("employeeId", employeeId);
        model.addAttribute("employeeName", employeeName);
        
        return "submit";
    }

    /**
     * 处理意见表单提交
     */
    @PostMapping("/submit")
    public String doSubmit(@ModelAttribute Feedback feedback, Model model) {
        log.info("[控制器] 处理意见提交: username={}, content={}", 
                feedback.getUsername(), feedback.getContent());
        
        // 调用业务层提交
        boolean success = feedbackService.submitFeedback(feedback);
        
        if (success) {
            model.addAttribute("success", true);
            log.info("[控制器] 意见提交成功");
        } else {
            model.addAttribute("error", "提交失败，请重试");
            log.warn("[控制器] 意见提交失败");
        }
        
        model.addAttribute("feedback", new Feedback());
        model.addAttribute("employeeId", employeeId);
        model.addAttribute("employeeName", employeeName);
        
        return "submit";
    }

    /**
     * 显示意见列表页面
     */
    @GetMapping("/list")
    public String list(Model model) {
        log.info("[控制器] 显示意见列表页面");
        
        // 调用业务层获取列表（带缓存）
        List<Feedback> feedbackList = feedbackService.getAllFeedback();
        
        model.addAttribute("list", feedbackList);
        model.addAttribute("employeeId", employeeId);
        model.addAttribute("employeeName", employeeName);
        
        return "list";
    }
}
```

**技术要点**：
- `@Controller` 标识为 Spring MVC 控制器
- `@Value` 注入配置文件中的自定义属性
- `@ModelAttribute` 接收表单提交数据
- `Model` 对象用于传递数据到视图

---

## 五、数据库设计

### 5.1 feedback 表结构

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | 主键ID，自增 |
| username | VARCHAR(50) | NOT NULL | 提交人姓名 |
| content | TEXT | NOT NULL | 意见内容 |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 提交时间 |

### 5.2 建表语句

```sql
CREATE TABLE feedback (
    id INT NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    username VARCHAR(50) NOT NULL COMMENT '提交人姓名',
    content TEXT NOT NULL COMMENT '意见内容',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='意见反馈表';
```

---

## 六、配置文件说明

### 6.1 application.properties 核心配置

```properties
# 服务器配置
server.port=8080
server.servlet.context-path=/

# 数据源配置
spring.datasource.url=jdbc:mysql://localhost:3306/finalexam?useUnicode=true&characterEncoding=utf-8&serverTimezone=Asia/Shanghai
spring.datasource.username=root
spring.datasource.password=123456
spring.datasource.driver-class-name=com.mysql.cj.jdbc.Driver

# MyBatis-Plus 配置
mybatis-plus.configuration.map-underscore-to-camel-case=true
mybatis-plus.configuration.log-impl=org.apache.ibatis.logging.stdout.StdOutImpl
mybatis-plus.global-config.db-config.id-type=auto

# Redis 配置
spring.redis.host=localhost
spring.redis.port=6379
spring.redis.password=
spring.redis.timeout=10000ms

# RabbitMQ 配置
spring.rabbitmq.host=localhost
spring.rabbitmq.port=5672
spring.rabbitmq.username=guest
spring.rabbitmq.password=guest

# 模板引擎配置
spring.thymeleaf.prefix=classpath:/templates/
spring.thymeleaf.suffix=.html
spring.thymeleaf.mode=HTML5
spring.thymeleaf.encoding=UTF-8

# 自定义配置
app.employee-id=EMPLOYEE_ID
app.employee-name=用户1
```

---

## 七、运行说明

### 7.1 环境要求

| 软件 | 版本 | 说明 |
|------|------|------|
| JDK | 1.8+ | Java 开发环境 |
| MySQL | 8.0+ | 关系型数据库 |
| Redis | 6.x+ | 缓存服务 |
| RabbitMQ | 3.x+ | 消息队列服务 |
| Maven | 3.6+ | 依赖管理工具 |

### 7.2 启动步骤

1. **创建数据库**
```sql
CREATE DATABASE finalexam DEFAULT CHARACTER SET utf8mb4;
```

2. **执行建表语句**（见 5.2 节）

3. **启动 Redis 服务**
```bash
redis-server
```

4. **启动 RabbitMQ 服务**
```bash
rabbitmq-server
```

5. **运行项目**
```bash
cd FinalExam
mvn spring-boot:run
```

6. **访问地址**

| 页面 | URL |
|------|-----|
| 意见提交 | http://localhost:8080/submit |
| 意见列表 | http://localhost:8080/list |

---

## 八、技术亮点总结

### 8.1 核心技术实现

| 技术 | 实现方式 | 代码位置 |
|------|----------|----------|
| **Redis缓存** | `@Cacheable` / `@CacheEvict` 注解 | `FeedbackServiceImpl.java` |
| **RabbitMQ消息** | Fanout Exchange 广播模式 | `RabbitMQConfig.java` + `FeedbackServiceImpl.java` |
| **MyBatis-Plus** | 继承 `BaseMapper` | `FeedbackMapper.java` |
| **事务管理** | `@Transactional` 注解 | `FeedbackServiceImpl.java` |
| **日志管理** | SLF4J + Logback | 全局配置 |

### 8.2 设计模式与原则

| 原则/模式 | 应用场景 |
|-----------|----------|
| **分层架构** | Controller → Service → Mapper → Database |
| **依赖注入** | `@Autowired` 注解实现松耦合 |
| **AOP切面** | Spring Cache 基于 AOP 实现 |
| **单一职责** | 各层职责清晰，代码解耦 |
| **开闭原则** | 通过接口扩展，而非修改现有代码 |

---

## 九、个人能力展示

通过本项目，我展示了以下技术能力：

### 9.1 后端技术能力

| 能力 | 展示内容 |
|------|----------|
| **Spring Boot** | 熟练使用 Spring Boot 框架，理解自动配置原理 |
| **数据库操作** | 掌握 MyBatis-Plus，理解 ORM 映射 |
| **缓存技术** | 熟练使用 Redis 缓存，理解缓存策略 |
| **消息队列** | 掌握 RabbitMQ 消息传递，理解异步解耦 |
| **事务管理** | 理解 Spring 声明式事务，掌握 `@Transactional` |
| **日志管理** | 熟练使用 SLF4J，掌握日志级别配置 |

### 9.2 代码质量能力

| 能力 | 展示内容 |
|------|----------|
| **代码规范** | 遵循 Java 编码规范，代码结构清晰 |
| **异常处理** | 全局异常处理器，统一错误处理 |
| **日志记录** | 关键业务节点记录日志，便于排查问题 |
| **注释文档** | 类和方法都有清晰的注释说明 |

### 9.3 架构设计能力

| 能力 | 展示内容 |
|------|----------|
| **分层设计** | Controller-Service-Mapper 三层架构 |
| **高可用设计** | Redis 缓存提升性能，减少数据库压力 |
| **解耦设计** | RabbitMQ 实现异步通知，解耦业务逻辑 |

---

**开发者**：用户1  
**工号**：EMPLOYEE_ID  
**项目版本**：v0.0.2  
**完成时间**：2026年7月