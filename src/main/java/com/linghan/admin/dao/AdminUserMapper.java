package com.linghan.admin.dao;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.linghan.admin.model.AdminUser;
import org.apache.ibatis.annotations.Mapper;

@Mapper
public interface AdminUserMapper extends BaseMapper<AdminUser> {
}