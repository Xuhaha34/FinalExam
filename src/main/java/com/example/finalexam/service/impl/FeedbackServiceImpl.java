package com.example.finalexam.service.impl;

import com.alibaba.fastjson.JSON;
import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import com.example.finalexam.entity.Feedback;
import com.example.finalexam.mapper.FeedbackMapper;
import com.example.finalexam.service.FeedbackService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;

import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class FeedbackServiceImpl implements FeedbackService {

    private static final Logger log = LoggerFactory.getLogger(FeedbackServiceImpl.class);

    @Value("${app.employee-id}")
    private String employeeId;

    @Value("${app.employee-name}")
    private String employeeName;

    @Autowired
    private FeedbackMapper feedbackMapper;

    @Autowired
    private RabbitTemplate rabbitTemplate;

    @Override
    @CacheEvict(value = "feedbackList", allEntries = true)
    public boolean submitFeedback(Feedback feedback) {
        if (feedback.getCreateTime() == null) {
            feedback.setCreateTime(new Date());
        }
        int row = feedbackMapper.insert(feedback);
        boolean success = row > 0;

        if (success) {
            log.info("User {} submitted feedback, id={}", feedback.getUsername(), feedback.getId());

            Map<String, Object> notice = new HashMap<>();
            notice.put("employeeId", employeeId);
            notice.put("employeeName", employeeName);
            notice.put("feedbackId", feedback.getId());
            notice.put("username", feedback.getUsername());
            notice.put("content", feedback.getContent());
            notice.put("createTime", feedback.getCreateTime());
            notice.put("message", "New feedback received, please check.");

            String jsonMessage = JSON.toJSONString(notice);
            log.info("Sending message to feedback.exchange: {}", jsonMessage);

            rabbitTemplate.convertAndSend("feedback.exchange", "", jsonMessage);
        }
        return success;
    }

    @Override
    @Cacheable(value = "feedbackList")
    public List<Feedback> getAllFeedback() {
        log.info("Querying feedback from MySQL");
        QueryWrapper<Feedback> wrapper = new QueryWrapper<>();
        wrapper.orderByDesc("create_time");
        return feedbackMapper.selectList(wrapper);
    }
}