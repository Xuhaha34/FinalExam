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

    @GetMapping("/")
    public String index() {
        return "redirect:/submit";
    }

    @GetMapping("/submit")
    public String toSubmit(Model model) {
        model.addAttribute("feedback", new Feedback());
        model.addAttribute("employeeId", employeeId);
        model.addAttribute("employeeName", employeeName);
        return "submit";
    }

    @PostMapping("/submit")
    public String doSubmit(@ModelAttribute Feedback feedback, Model model) {
        log.info("Received feedback: username={}, content={}", feedback.getUsername(), feedback.getContent());
        feedbackService.submitFeedback(feedback);
        model.addAttribute("success", true);
        return "submit";
    }

    @GetMapping("/list")
    public String list(Model model) {
        model.addAttribute("list", feedbackService.getAllFeedback());
        model.addAttribute("employeeId", employeeId);
        model.addAttribute("employeeName", employeeName);
        return "list";
    }
}