package com.example.finalexam;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cache.annotation.EnableCaching;

@SpringBootApplication
@EnableCaching
public class TestApplication {

    public static void main(String[] args) {
        SpringApplication.run(TestApplication.class, args);
        System.out.println("================================================");
        System.out.println("  FinalExam Started Successfully!");
        System.out.println("  URL: http://localhost:8080/");
        System.out.println("================================================");
    }
}