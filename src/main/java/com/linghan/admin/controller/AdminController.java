package com.linghan.admin.controller;

import com.linghan.admin.config.JwtUtil;
import com.linghan.admin.model.AdminUser;
import com.linghan.admin.service.AdminUserService;
import javax.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

@Controller
@RequiredArgsConstructor
public class AdminController {

    private final AuthenticationManager authenticationManager;
    private final JwtUtil jwtUtil;
    private final AdminUserService adminUserService;

    @GetMapping("/")
    public String index() {
        return "redirect:/admin/login";
    }

    @GetMapping("/admin/login")
    public String loginPage(HttpServletRequest request) {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth != null && auth.isAuthenticated() && !"anonymousUser".equals(auth.getPrincipal())) {
            return "redirect:/admin/dashboard";
        }
        return "login";
    }

    @PostMapping("/admin/login")
    public String login(@RequestParam String username, 
                        @RequestParam String password,
                        HttpServletRequest request) {
        try {
            Authentication authentication = authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(username, password)
            );
            
            SecurityContextHolder.getContext().setAuthentication(authentication);
            
            AdminUser user = adminUserService.findByUsername(username);
            if (user != null) {
                adminUserService.updateLastLogin(user.getId());
            }
            
            return "redirect:/admin/dashboard";
        } catch (Exception e) {
            return "redirect:/admin/login?error";
        }
    }

    @GetMapping("/admin/logout")
    public String logout(HttpServletRequest request) {
        SecurityContextHolder.clearContext();
        request.getSession().invalidate();
        return "redirect:/admin/login?logout";
    }

    @GetMapping("/admin/profile")
    @ResponseBody
    public Map<String, Object> getProfile() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        String username = auth.getName();
        
        AdminUser user = adminUserService.findByUsername(username);
        
        Map<String, Object> result = new HashMap<>();
        result.put("username", user.getUsername());
        result.put("nickname", user.getNickname());
        result.put("role", user.getRole());
        
        return result;
    }
}