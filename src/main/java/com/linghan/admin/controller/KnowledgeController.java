package com.linghan.admin.controller;

import com.baomidou.mybatisplus.core.metadata.IPage;
import com.linghan.admin.model.Knowledge;
import com.linghan.admin.service.KnowledgeService;
import com.linghan.admin.service.PythonApiService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.*;

@Controller
@RequiredArgsConstructor
public class KnowledgeController {

    private final KnowledgeService knowledgeService;
    private final PythonApiService pythonApiService;

    @GetMapping("/admin/knowledge")
    public String list(@RequestParam(defaultValue = "1") int page,
                       @RequestParam(defaultValue = "10") int size,
                       @RequestParam(required = false) String category,
                       @RequestParam(required = false) String keyword,
                       Model model) {
        IPage<Knowledge> pageResult = knowledgeService.getPage(page, size, category, keyword);
        
        model.addAttribute("page", pageResult);
        model.addAttribute("category", category);
        model.addAttribute("keyword", keyword);
        
        return "knowledge/list";
    }

    @GetMapping("/admin/knowledge/edit")
    public String editForm(@RequestParam(required = false) Long id, Model model) {
        if (id != null) {
            Knowledge knowledge = knowledgeService.getById(id);
            model.addAttribute("knowledge", knowledge);
        }
        return "knowledge/form";
    }

    @PostMapping("/admin/knowledge/save")
    public String save(Knowledge knowledge) {
        knowledgeService.saveKnowledge(knowledge);
        return "redirect:/admin/knowledge";
    }

    @PostMapping("/admin/knowledge/delete/{id}")
    @ResponseBody
    public Map<String, Object> delete(@PathVariable Long id) {
        Map<String, Object> result = new HashMap<>();
        boolean success = knowledgeService.removeById(id);
        result.put("success", success);
        return result;
    }

    @PostMapping("/admin/knowledge/import")
    public String importJson(@RequestParam("file") MultipartFile file) {
        try {
            String content = new String(file.getBytes(), "UTF-8");
            com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
            List<Knowledge> list = mapper.readValue(content, 
                    mapper.getTypeFactory().constructCollectionType(List.class, Knowledge.class));
            
            knowledgeService.importBatch(list);
        } catch (Exception e) {
            e.printStackTrace();
        }
        
        return "redirect:/admin/knowledge";
    }

    @GetMapping("/admin/knowledge/export")
    public ResponseEntity<byte[]> exportJson() {
        String json = knowledgeService.exportJson();
        
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        headers.setContentDispositionFormData("attachment", "knowledge.json");
        
        return ResponseEntity.ok()
                .headers(headers)
                .body(json.getBytes());
    }

    @PostMapping("/admin/knowledge/rebuild")
    @ResponseBody
    public Map<String, Object> rebuild() {
        Map<String, Object> result = new HashMap<>();

        try {
            // 1. 从数据库获取所有知识库条目
            List<Knowledge> allKnowledge = knowledgeService.list();

            if (allKnowledge.isEmpty()) {
                result.put("success", false);
                result.put("message", "知识库为空，无需重建");
                return result;
            }

            // 2. 转换为 Python API 需要的格式
            List<Map<String, Object>> items = new ArrayList<>();
            for (Knowledge k : allKnowledge) {
                Map<String, Object> item = new HashMap<>();
                item.put("id", String.valueOf(k.getId()));
                item.put("category", k.getCategory() != null ? k.getCategory() : "");

                // 判断是 QA 还是知识条目
                if (k.getQuestion() != null && !k.getQuestion().isEmpty()) {
                    item.put("type", "qa");
                    item.put("question", k.getQuestion());
                    item.put("question_variants", parseVariants(k.getQuestionVariants()));
                    item.put("answer", k.getAnswer() != null ? k.getAnswer() : "");
                } else {
                    item.put("type", "knowledge");
                    item.put("title", k.getCategory() != null ? k.getCategory() : "未分类");
                    item.put("content", k.getAnswer() != null ? k.getAnswer() : "");
                }

                items.add(item);
            }

            // 3. 调用 Python 服务重建向量索引
            result = pythonApiService.rebuildKnowledgeBase(items);

        } catch (Exception e) {
            result.put("success", false);
            result.put("message", "重建失败: " + e.getMessage());
        }

        return result;
    }

    /**
     * 解析问题变体（逗号分隔的字符串）
     */
    private List<String> parseVariants(String variants) {
        if (variants == null || variants.isEmpty()) {
            return Collections.emptyList();
        }
        return Arrays.asList(variants.split(","));
    }

    /**
     * 获取 Python 服务状态
     */
    @GetMapping("/admin/knowledge/python-status")
    @ResponseBody
    public Map<String, Object> getPythonStatus() {
        return pythonApiService.getKnowledgeStatus();
    }
}