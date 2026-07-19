package com.linghan.admin.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.linghan.admin.model.ChatLog;
import com.linghan.admin.dao.ChatLogMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.*;

@Service
@RequiredArgsConstructor
public class ChatLogService extends ServiceImpl<ChatLogMapper, ChatLog> {

    public IPage<ChatLog> getPage(int pageNum, int pageSize, String userId, 
                                   LocalDateTime startDate, LocalDateTime endDate) {
        Page<ChatLog> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
        
        if (StringUtils.hasText(userId)) {
            wrapper.eq(ChatLog::getUserId, userId);
        }
        if (startDate != null) {
            wrapper.ge(ChatLog::getCreatedAt, startDate);
        }
        if (endDate != null) {
            wrapper.le(ChatLog::getCreatedAt, endDate);
        }
        
        wrapper.orderByDesc(ChatLog::getCreatedAt);
        return this.page(page, wrapper);
    }

    public Map<String, Object> getSentimentStats(LocalDateTime startDate, LocalDateTime endDate) {
        LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
        if (startDate != null) {
            wrapper.ge(ChatLog::getCreatedAt, startDate);
        }
        if (endDate != null) {
            wrapper.le(ChatLog::getCreatedAt, endDate);
        }
        
        List<ChatLog> logs = this.list(wrapper);
        
        // 统计情感分布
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
        
        Map<String, Object> result = new HashMap<>();
        result.put("total", logs.size());
        result.put("positive", positive);
        result.put("neutral", neutral);
        result.put("negative", negative);
        result.put("avgRating", ratingCount > 0 ? totalRating / ratingCount : 0);
        
        return result;
    }

    public List<Map<String, Object>> getHotQuestions(int limit) {
        // 先获取最近的记录
        LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
        wrapper.select(ChatLog::getQuery, ChatLog::getId);
        wrapper.orderByDesc(ChatLog::getId);
        wrapper.last("LIMIT 100");
        
        List<ChatLog> logs = this.list(wrapper);
        
        // 按query分组统计
        Map<String, Integer> countMap = new LinkedHashMap<>();
        for (ChatLog log : logs) {
            String query = log.getQuery();
            if (query != null && !query.isEmpty()) {
                countMap.put(query, countMap.getOrDefault(query, 0) + 1);
            }
        }
        
        List<Map<String, Object>> result = new ArrayList<>();
        countMap.entrySet().stream()
                .sorted((e1, e2) -> e2.getValue().compareTo(e1.getValue()))
                .limit(limit)
                .forEach(entry -> {
                    Map<String, Object> item = new HashMap<>();
                    item.put("question", entry.getKey());
                    item.put("count", entry.getValue());
                    result.add(item);
                });
        
        return result;
    }

    public List<String> getWordCloudData() {
        LambdaQueryWrapper<ChatLog> wrapper = new LambdaQueryWrapper<>();
        wrapper.select(ChatLog::getQuery);
        List<ChatLog> logs = this.list(wrapper);
        
        List<String> words = new ArrayList<>();
        for (ChatLog log : logs) {
            if (log.getQuery() != null) {
                words.add(log.getQuery());
            }
        }
        
        return words;
    }
}