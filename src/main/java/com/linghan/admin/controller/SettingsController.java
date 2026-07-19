package com.linghan.admin.controller;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

@Controller
public class SettingsController {

    @GetMapping("/admin/settings")
    public String settings(Model model) {
        return "settings";
    }
}