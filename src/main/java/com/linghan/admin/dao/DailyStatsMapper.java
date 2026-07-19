package com.linghan.admin.dao;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.linghan.admin.model.DailyStats;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface DailyStatsMapper extends BaseMapper<DailyStats> {
}