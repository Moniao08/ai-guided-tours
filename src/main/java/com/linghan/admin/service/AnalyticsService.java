package com.linghan.admin.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.linghan.admin.model.ChatLog;
import com.linghan.admin.dao.ChatLogMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class AnalyticsService {

    private final ChatLogMapper chatLogMapper;

    /**
     * 获取游客关注点分析
     */
    public Map<String, Object> getVisitorFocusAnalysis(LocalDateTime startDate, LocalDateTime endDate) {
        LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
        if (startDate != null) wrapper.ge(ChatLog::getCreatedAt, startDate);
        if (endDate != null) wrapper.le(ChatLog::getCreatedAt, endDate);

        List<ChatLog> logs = chatLogMapper.selectList(wrapper);

        // 1. 关键词提取（简单分词统计）
        Map<String, Integer> keywordCount = new HashMap<>();
        String[] commonWords = {"门票", "开放", "时间", "地址", "停车", "讲解", "路线",
                "景点", "美食", "住宿", "交通", "天气", "预约", "价格", "优惠",
                "老人", "儿童", "学生", "票", "多少钱", "怎么", "哪里", "什么"};

        for (ChatLog log : logs) {
            String query = log.getQuery();
            if (query != null) {
                for (String word : commonWords) {
                    if (query.contains(word)) {
                        keywordCount.put(word, keywordCount.getOrDefault(word, 0) + 1);
                    }
                }
            }
        }

        // 按频率排序
        List<Map.Entry<String, Integer>> sortedKeywords = keywordCount.entrySet().stream()
                .sorted(Map.Entry.<String, Integer>comparingByValue().reversed())
                .limit(10)
                .collect(Collectors.toList());

        // 2. 分类统计
        Map<String, Integer> categoryCount = new HashMap<>();
        for (ChatLog log : logs) {
            String query = log.getQuery();
            if (query != null) {
                String category = categorizeQuery(query);
                categoryCount.put(category, categoryCount.getOrDefault(category, 0) + 1);
            }
        }

        Map<String, Object> result = new HashMap<>();
        result.put("topKeywords", sortedKeywords);
        result.put("categoryDistribution", categoryCount);
        result.put("totalQueries", logs.size());

        return result;
    }

    /**
     * 简单的问题分类
     */
    private String categorizeQuery(String query) {
        if (query.contains("门票") || query.contains("价格") || query.contains("多少钱") || query.contains("优惠")) {
            return "票务咨询";
        } else if (query.contains("开放") || query.contains("时间") || query.contains("开门")) {
            return "营业时间";
        } else if (query.contains("地址") || query.contains("在哪") || query.contains("怎么走")) {
            return "位置导航";
        } else if (query.contains("停车") || query.contains("交通") || query.contains("地铁") || query.contains("公交")) {
            return "交通出行";
        } else if (query.contains("讲解") || query.contains("介绍") || query.contains("历史")) {
            return "景点讲解";
        } else if (query.contains("美食") || query.contains("吃") || query.contains("餐厅")) {
            return "餐饮服务";
        } else if (query.contains("住宿") || query.contains("酒店") || query.contains("住")) {
            return "住宿服务";
        } else if (query.contains("天气")) {
            return "天气查询";
        } else {
            return "其他问题";
        }
    }

    /**
     * 获取情感趋势报告
     */
    public Map<String, Object> getSentimentTrend(int days) {
        LocalDate today = LocalDate.now();
        List<Map<String, Object>> trendData = new ArrayList<>();

        for (int i = days - 1; i >= 0; i--) {
            LocalDate date = today.minusDays(i);
            LocalDateTime startOfDay = date.atStartOfDay();
            LocalDateTime endOfDay = date.plusDays(1).atStartOfDay();

            LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
            wrapper.between(ChatLog::getCreatedAt, startOfDay, endOfDay);
            List<ChatLog> logs = chatLogMapper.selectList(wrapper);

            int positive = 0, neutral = 0, negative = 0;
            double totalRating = 0;
            int ratingCount = 0;

            for (ChatLog log : logs) {
                if ("positive".equals(log.getSentiment())) positive++;
                else if ("negative".equals(log.getSentiment())) negative++;
                else neutral++;

                if (log.getRating() != null) {
                    totalRating += log.getRating();
                    ratingCount++;
                }
            }

            Map<String, Object> dayData = new HashMap<>();
            dayData.put("date", date.format(DateTimeFormatter.ISO_DATE));
            dayData.put("positive", positive);
            dayData.put("neutral", neutral);
            dayData.put("negative", negative);
            dayData.put("total", logs.size());
            dayData.put("avgRating", ratingCount > 0 ? totalRating / ratingCount : 0);
            dayData.put("satisfaction", logs.size() > 0 ? (positive * 100.0 / logs.size()) : 0);

            trendData.add(dayData);
        }

        // 计算总体趋势
        double avgSatisfaction = trendData.stream()
                .mapToDouble(m -> (double) m.getOrDefault("satisfaction", 0.0))
                .average()
                .orElse(0);

        Map<String, Object> result = new HashMap<>();
        result.put("trendData", trendData);
        result.put("avgSatisfaction", avgSatisfaction);
        result.put("trend", avgSatisfaction > 50 ? "positive" : (avgSatisfaction > 30 ? "neutral" : "negative"));

        return result;
    }

    /**
     * 获取服务建议反馈
     */
    public Map<String, Object> getServiceSuggestions() {
        // 获取最近30天的数据
        LocalDateTime thirtyDaysAgo = LocalDateTime.now().minusDays(30);

        LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
        wrapper.ge(ChatLog::getCreatedAt, thirtyDaysAgo);
        List<ChatLog> logs = chatLogMapper.selectList(wrapper);

        List<String> suggestions = new ArrayList<>();

        // 1. 基于低评分分析
        List<ChatLog> lowRatedLogs = logs.stream()
                .filter(log -> log.getRating() != null && log.getRating() <= 2)
                .collect(Collectors.toList());

        if (!lowRatedLogs.isEmpty()) {
            suggestions.add("近期有 " + lowRatedLogs.size() + " 条低评分反馈，建议关注服务质量");
        }

        // 2. 基于负面情感分析
        long negativeCount = logs.stream()
                .filter(log -> "negative".equals(log.getSentiment()))
                .count();

        if (negativeCount > 0) {
            suggestions.add("检测到 " + negativeCount + " 条负面情感反馈，建议分析原因并改进");
        }

        // 3. 基于高频问题分析
        Map<String, Long> queryCount = logs.stream()
                .filter(log -> log.getQuery() != null)
                .collect(Collectors.groupingBy(ChatLog::getQuery, Collectors.counting()));

        long totalQueries = logs.size();
        for (Map.Entry<String, Long> entry : queryCount.entrySet()) {
            if (entry.getValue() > 5 && totalQueries > 0) {
                double ratio = entry.getValue() * 100.0 / totalQueries;
                if (ratio > 10) {
                    suggestions.add("问题「" + entry.getKey() + "」出现频繁(" + entry.getValue() + "次)，建议优化FAQ或增加导览内容");
                }
            }
        }

        // 4. 基于响应时间分析
        double avgDuration = logs.stream()
                .filter(log -> log.getDuration() != null)
                .mapToDouble(ChatLog::getDuration)
                .average()
                .orElse(0);

        if (avgDuration > 10) {
            suggestions.add("平均响应时间较长(" + String.format("%.1f", avgDuration) + "秒)，建议优化响应速度");
        }

        // 5. 满意度统计
        long positiveCount = logs.stream()
                .filter(log -> "positive".equals(log.getSentiment()))
                .count();

        double satisfactionRate = totalQueries > 0 ? positiveCount * 100.0 / totalQueries : 0;

        Map<String, Object> result = new HashMap<>();
        result.put("suggestions", suggestions);
        result.put("totalFeedbacks", totalQueries);
        result.put("satisfactionRate", satisfactionRate);
        result.put("negativeCount", negativeCount);
        result.put("avgResponseTime", avgDuration);

        if (suggestions.isEmpty()) {
            suggestions.add("服务运行良好，暂无改进建议");
        }

        return result;
    }
}