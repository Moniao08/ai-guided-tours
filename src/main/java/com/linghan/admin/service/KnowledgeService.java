package com.linghan.admin.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.linghan.admin.model.Knowledge;
import com.linghan.admin.dao.KnowledgeMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.List;

@Service
@RequiredArgsConstructor
public class KnowledgeService extends ServiceImpl<KnowledgeMapper, Knowledge> {

    public IPage<Knowledge> getPage(int pageNum, int pageSize, String category, String keyword) {
        Page<Knowledge> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<Knowledge> wrapper = new LambdaQueryWrapper<>();
        
        if (StringUtils.hasText(category)) {
            wrapper.eq(Knowledge::getCategory, category);
        }
        if (StringUtils.hasText(keyword)) {
            wrapper.and(w -> w
                    .like(Knowledge::getQuestion, keyword)
                    .or()
                    .like(Knowledge::getAnswer, keyword));
        }
        
        wrapper.orderByDesc(Knowledge::getUpdatedAt);
        return this.page(page, wrapper);
    }

    public List<Knowledge> getByCategory(String category) {
        LambdaQueryWrapper<Knowledge> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Knowledge::getCategory, category);
        wrapper.eq(Knowledge::getStatus, 1);
        return this.list(wrapper);
    }

    @Transactional
    public boolean saveKnowledge(Knowledge knowledge) {
        if (knowledge.getId() == null) {
            return this.save(knowledge);
        } else {
            return this.updateById(knowledge);
        }
    }

    @Transactional
    public int importBatch(List<Knowledge> list) {
        int count = 0;
        for (Knowledge knowledge : list) {
            knowledge.setStatus(1);
            if (this.save(knowledge)) {
                count++;
            }
        }
        return count;
    }

    public String exportJson() {
        List<Knowledge> list = this.list();
        com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
        try {
            return mapper.writeValueAsString(list);
        } catch (Exception e) {
            return "[]";
        }
    }

    public long countAll() {
        return this.count();
    }
}