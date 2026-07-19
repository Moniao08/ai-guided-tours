package com.linghan.admin.model;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("knowledge_base")
public class Knowledge {
    
    @TableId(type = IdType.AUTO)
    private Long id;
    
    private String category;
    
    private String question;
    
    private String questionVariants;
    
    private String answer;
    
    private String keywords;
    
    private String interestTags;
    
    private Float confidence;
    
    private String difficulty;
    
    private Integer status;
    
    private LocalDateTime createdAt;
    
    private LocalDateTime updatedAt;
}