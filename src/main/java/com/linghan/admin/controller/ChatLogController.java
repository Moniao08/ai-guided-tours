package com.linghan.admin.controller;

import com.baomidou.mybatisplus.core.metadata.IPage;
import com.linghan.admin.model.ChatLog;
import com.linghan.admin.service.ChatLogService;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.time.LocalDateTime;

@Controller
@RequiredArgsConstructor
public class ChatLogController {

    private final ChatLogService chatLogService;

    @GetMapping("/admin/chat-logs")
    public String list(@RequestParam(defaultValue = "1") int page,
                       @RequestParam(defaultValue = "20") int size,
                       @RequestParam(required = false) String userId,
                       @RequestParam(required = false) 
                       @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime startDate,
                       @RequestParam(required = false) 
                       @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime endDate,
                       Model model) {
        
        IPage<ChatLog> pageResult = chatLogService.getPage(page, size, userId, startDate, endDate);
        
        model.addAttribute("page", pageResult);
        model.addAttribute("userId", userId);
        model.addAttribute("startDate", startDate != null ? startDate.toString() : "");
        model.addAttribute("endDate", endDate != null ? endDate.toString() : "");
        
        return "chat-logs";
    }
}