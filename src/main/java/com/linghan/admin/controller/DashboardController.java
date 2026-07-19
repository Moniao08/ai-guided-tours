package com.linghan.admin.controller;

import com.linghan.admin.service.ChatLogService;
import com.linghan.admin.service.KnowledgeService;
import com.linghan.admin.service.StatsService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

import java.util.List;
import java.util.Map;

@Controller
@RequiredArgsConstructor
public class DashboardController {

    private final StatsService statsService;
    private final KnowledgeService knowledgeService;
    private final ChatLogService chatLogService;

    @GetMapping("/admin/dashboard")
    public String dashboard(Model model) {
        // Today stats
        Map<String, Object> todayStats = statsService.getTodayStats();
        model.addAttribute("todayStats", todayStats);

        // Week stats
        Map<String, Object> weekStats = statsService.getWeekStats();
        model.addAttribute("weekStats", weekStats);

        // Total requests
        Long totalRequests = statsService.getTotalRequests();
        model.addAttribute("totalRequests", totalRequests);

        // Knowledge count
        long knowledgeCount = knowledgeService.countAll();
        model.addAttribute("knowledgeCount", knowledgeCount);

        // Hot questions
        List<Map<String, Object>> hotQuestions = chatLogService.getHotQuestions(10);
        model.addAttribute("hotQuestions", hotQuestions);

        // Trend data (7 days)
        List<Map<String, Object>> trendData = statsService.getTrendData(7);
        model.addAttribute("trendData", trendData);

        return "dashboard";
    }

    @GetMapping("/admin")
    public String index() {
        return "redirect:/admin/dashboard";
    }
}