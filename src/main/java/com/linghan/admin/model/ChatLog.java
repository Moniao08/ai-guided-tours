package com.linghan.admin.model;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("chat_logs")
public class ChatLog {
    
    @TableId(type = IdType.AUTO)
    private Long id;
    
    private String sessionId;
    
    private String userId;
    
    private String query;
    
    private String answer;
    
    private String sentiment;
    
    private Integer rating;
    
    private Float duration;
    
    private LocalDateTime createdAt;
}