package com.linghan.admin.controller;

import com.linghan.admin.model.ChatLog;
import com.linghan.admin.service.ChatLogService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/chat-logs")
@RequiredArgsConstructor
@CrossOrigin(origins = "*")
public class ChatLogApiController {

    private final ChatLogService chatLogService;

    @PostMapping("/save")
    public ResponseEntity<Map<String, Object>> saveChatLog(@RequestBody ChatLog chatLog) {
        try {
            // 设置创建时间
            if (chatLog.getCreatedAt() == null) {
                chatLog.setCreatedAt(java.time.LocalDateTime.now());
            }

            // 保存到数据库
            chatLogService.save(chatLog);

            Map<String, Object> result = new HashMap<>();
            result.put("success", true);
            result.put("message", "聊天记录保存成功");

            return ResponseEntity.ok(result);
        } catch (Exception e) {
            Map<String, Object> result = new HashMap<>();
            result.put("success", false);
            result.put("message", "保存失败: " + e.getMessage());
            return ResponseEntity.status(500).body(result);
        }
    }
}