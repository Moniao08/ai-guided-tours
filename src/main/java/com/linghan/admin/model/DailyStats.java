package com.linghan.admin.model;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Data
@TableName("daily_stats")
public class DailyStats {
    
    @TableId(type = IdType.AUTO)
    private Long id;
    
    private LocalDate statDate;
    
    private Integer voiceRequests;
    
    private Integer textRequests;
    
    private Integer totalRequests;
    
    private Float avgResponseTime;
    
    private Float satisfactionScore;
    
    private LocalDateTime createdAt;
}