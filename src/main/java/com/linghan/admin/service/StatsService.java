package com.linghan.admin.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.linghan.admin.model.ChatLog;
import com.linghan.admin.model.DailyStats;
import com.linghan.admin.dao.ChatLogMapper;
import com.linghan.admin.dao.DailyStatsMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.*;

@Service
@RequiredArgsConstructor
public class StatsService extends ServiceImpl<DailyStatsMapper, DailyStats> {

    private final ChatLogMapper chatLogMapper;

    public Map<String, Object> getTodayStats() {
        LocalDate today = LocalDate.now();
        return getStatsByDate(today);
    }

    public Map<String, Object> getWeekStats() {
        LocalDate today = LocalDate.now();
        LocalDate weekAgo = today.minusDays(7);
        
        LambdaQueryWrapper<DailyStats> wrapper = new LambdaQueryWrapper<>();
        wrapper.ge(DailyStats::getStatDate, weekAgo);
        wrapper.le(DailyStats::getStatDate, today);
        
        List<DailyStats> stats = this.list(wrapper);
        
        int totalVoice = 0, totalText = 0, totalRequests = 0;
        float totalSatisfaction = 0;
        
        for (DailyStats stat : stats) {
            totalVoice += stat.getVoiceRequests() != null ? stat.getVoiceRequests() : 0;
            totalText += stat.getTextRequests() != null ? stat.getTextRequests() : 0;
            totalRequests += stat.getTotalRequests() != null ? stat.getTotalRequests() : 0;
            if (stat.getSatisfactionScore() != null) {
                totalSatisfaction += stat.getSatisfactionScore();
            }
        }
        
        Map<String, Object> result = new HashMap<>();
        result.put("voiceRequests", totalVoice);
        result.put("textRequests", totalText);
        result.put("totalRequests", totalRequests);
        result.put("avgSatisfaction", stats.size() > 0 ? totalSatisfaction / stats.size() : 0);
        
        return result;
    }

    public Map<String, Object> getStatsByDate(LocalDate date) {
        LambdaQueryWrapper<DailyStats> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(DailyStats::getStatDate, date);
        DailyStats stat = this.getOne(wrapper);
        
        Map<String, Object> result = new HashMap<>();
        
        if (stat != null) {
            result.put("voiceRequests", stat.getVoiceRequests());
            result.put("textRequests", stat.getTextRequests());
            result.put("totalRequests", stat.getTotalRequests());
            result.put("avgResponseTime", stat.getAvgResponseTime());
            result.put("satisfactionScore", stat.getSatisfactionScore());
        } else {
            // 如果没有统计数据，从chat_logs计算
            LocalDateTime startOfDay = date.atStartOfDay();
            LocalDateTime endOfDay = date.plusDays(1).atStartOfDay();
            
            LambdaQueryWrapper<ChatLog> logWrapper = new LambdaQueryWrapper<>();
            logWrapper.between(ChatLog::getCreatedAt, startOfDay, endOfDay);
            List<ChatLog> logs = chatLogMapper.selectList(logWrapper);
            
            int voiceCount = 0, textCount = 0;
            float totalDuration = 0;
            float totalRating = 0;
            int ratingCount = 0;
            
            for (ChatLog log : logs) {
                // 简单判断：包含音频的为语音请求
                if (log.getQuery() != null && log.getQuery().length() > 100) {
                    voiceCount++;
                } else {
                    textCount++;
                }
                
                if (log.getDuration() != null) {
                    totalDuration += log.getDuration();
                }
                if (log.getRating() != null) {
                    totalRating += log.getRating();
                    ratingCount++;
                }
            }
            
            result.put("voiceRequests", voiceCount);
            result.put("textRequests", textCount);
            result.put("totalRequests", logs.size());
            result.put("avgResponseTime", logs.size() > 0 ? totalDuration / logs.size() : 0);
            result.put("satisfactionScore", ratingCount > 0 ? totalRating / ratingCount : 0);
        }
        
        return result;
    }

    public List<Map<String, Object>> getTrendData(int days) {
        List<Map<String, Object>> result = new ArrayList<>();
        LocalDate today = LocalDate.now();
        
        for (int i = days - 1; i >= 0; i--) {
            LocalDate date = today.minusDays(i);
            Map<String, Object> dayStats = getStatsByDate(date);
            dayStats.put("date", date.toString());
            result.add(dayStats);
        }
        
        return result;
    }

    public Long getTotalRequests() {
        List<DailyStats> stats = this.list();
        
        long total = 0;
        for (DailyStats stat : stats) {
            if (stat.getTotalRequests() != null) {
                total += stat.getTotalRequests();
            }
        }
        
        return total;
    }
}