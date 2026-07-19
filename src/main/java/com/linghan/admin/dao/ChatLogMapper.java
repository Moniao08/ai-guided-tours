package com.linghan.admin.dao;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.linghan.admin.model.ChatLog;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface ChatLogMapper extends BaseMapper<ChatLog> {
}