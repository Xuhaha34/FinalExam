package com.example.finalexam.service;

import com.example.finalexam.entity.Feedback;

import java.util.List;

public interface FeedbackService {

    boolean submitFeedback(Feedback feedback);

    List<Feedback> getAllFeedback();
}