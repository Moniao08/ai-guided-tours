package com.linghan.admin.controller;

import com.linghan.admin.service.AnalyticsService;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.Map;

@Controller
@RequiredArgsConstructor
public class AnalyticsController {

    private final AnalyticsService analyticsService;

    /**
     * 游客感受度报告页面
     */
    @GetMapping("/admin/analytics")
    public String analytics(Model model,
                           @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate,
                           @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate endDate) {

        // 默认查询最近30天
        if (startDate == null) startDate = LocalDate.now().minusDays(30);
        if (endDate == null) endDate = LocalDate.now();

        LocalDateTime startDateTime = startDate.atStartOfDay();
        LocalDateTime endDateTime = endDate.plusDays(1).atStartOfDay();

        // 游客关注点分析
        Map<String, Object> focusAnalysis = analyticsService.getVisitorFocusAnalysis(startDateTime, endDateTime);
        model.addAttribute("focusAnalysis", focusAnalysis);

        // 情感趋势（最近30天）
        Map<String, Object> sentimentTrend = analyticsService.getSentimentTrend(30);
        model.addAttribute("sentimentTrend", sentimentTrend);

        // 服务建议
        Map<String, Object> suggestions = analyticsService.getServiceSuggestions();
        model.addAttribute("suggestions", suggestions);

        model.addAttribute("startDate", startDate);
        model.addAttribute("endDate", endDate);

        return "analytics";
    }

    /**
     * API: 获取游客关注点
     */
    @GetMapping("/admin/api/visitor-focus")
    @ResponseBody
    public Map<String, Object> getVisitorFocus(
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate,
            @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate endDate) {

        if (startDate == null) startDate = LocalDate.now().minusDays(30);
        if (endDate == null) endDate = LocalDate.now();

        return analyticsService.getVisitorFocusAnalysis(
                startDate.atStartOfDay(),
                endDate.plusDays(1).atStartOfDay()
        );
    }

    /**
     * API: 获取情感趋势
     */
    @GetMapping("/admin/api/sentiment-trend")
    @ResponseBody
    public Map<String, Object> getSentimentTrend(@RequestParam(defaultValue = "30") int days) {
        return analyticsService.getSentimentTrend(days);
    }

    /**
     * API: 获取服务建议
     */
    @GetMapping("/admin/api/service-suggestions")
    @ResponseBody
    public Map<String, Object> getServiceSuggestions() {
        return analyticsService.getServiceSuggestions();
    }
}