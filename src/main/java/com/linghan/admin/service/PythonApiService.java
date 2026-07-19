package com.linghan.admin.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.*;

@Slf4j
@Service
@RequiredArgsConstructor
public class PythonApiService {

    @Value("${python.api.base-url:http://localhost:8000}")
    private String pythonBaseUrl;

    private final RestTemplate restTemplate;
    private final ObjectMapper objectMapper;

    /**
     * 重建知识库向量索引
     */
    public Map<String, Object> rebuildKnowledgeBase(List<Map<String, Object>> items) {
        String url = pythonBaseUrl + "/api/v1/knowledge/rebuild";

        Map<String, Object> requestBody = new HashMap<>();
        requestBody.put("items", items);

        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<Map<String, Object>> entity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(
                    url,
                    HttpMethod.POST,
                    entity,
                    Map.class
            );

            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                return response.getBody();
            }
        } catch (Exception e) {
            log.error("重建知识库失败: {}", e.getMessage());
            Map<String, Object> error = new HashMap<>();
            error.put("success", false);
            error.put("message", "调用Python服务失败: " + e.getMessage());
            return error;
        }

        Map<String, Object> result = new HashMap<>();
        result.put("success", false);
        result.put("message", "未知错误");
        return result;
    }

    /**
     * 获取知识库状态
     */
    public Map<String, Object> getKnowledgeStatus() {
        String url = pythonBaseUrl + "/api/v1/knowledge/status";

        try {
            ResponseEntity<Map> response = restTemplate.getForEntity(url, Map.class);
            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                return response.getBody();
            }
        } catch (Exception e) {
            log.error("获取知识库状态失败: {}", e.getMessage());
            Map<String, Object> error = new HashMap<>();
            error.put("status", "error");
            error.put("error", e.getMessage());
            return error;
        }

        Map<String, Object> result = new HashMap<>();
        result.put("status", "error");
        result.put("error", "未知错误");
        return result;
    }

    /**
     * 测试知识库检索
     */
    public List<Map<String, Object>> searchKnowledge(String query, int topK) {
        String url = pythonBaseUrl + "/api/v1/knowledge/search?query=" + query + "&top_k=" + topK;

        try {
            ResponseEntity<Map> response = restTemplate.getForEntity(url, Map.class);
            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Object results = response.getBody().get("results");
                if (results instanceof List) {
                    return (List<Map<String, Object>>) results;
                }
            }
        } catch (Exception e) {
            log.error("知识库检索失败: {}", e.getMessage());
        }

        return Collections.emptyList();
    }

    /**
     * 健康检查
     */
    public boolean healthCheck() {
        String url = pythonBaseUrl + "/health";
        try {
            ResponseEntity<Map> response = restTemplate.getForEntity(url, Map.class);
            return response.getStatusCode() == HttpStatus.OK;
        } catch (Exception e) {
            return false;
        }
    }
}