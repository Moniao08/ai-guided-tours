import 'package:flutter/foundation.dart';

class AppConfig {
  /// 获取后端基础 URL
  /// 开发环境: 使用本地或模拟器地址
  /// 生产环境: 使用部署后的公网地址
  static String get backendUrl {
    if (kDebugMode) {
      // 开发环境配置
      return _developmentUrl;
    } else {
      // 生产环境配置
      return _productionUrl;
    }
  }

  /// 开发环境 URL
  /// Android 模拟器: http://10.0.2.2:8000
  /// iOS 模拟器: http://localhost:8000
  /// 真机测试: 使用电脑的局域网 IP，如 http://192.168.1.100:8000
  static const String _developmentUrl = "http://39.106.74.141:8000";

  /// 生产环境 URL
  /// 部署后的公网地址，例如:
  /// - http://your-domain.com:8000
  /// - https://api.your-domain.com
  /// - http://your-server-ip:8000
  static const String _productionUrl = "http://39.106.74.141:8000";

  /// 获取 Live2D 模型页面 URL
  static String get live2dPlayerUrl => "$backendUrl/static/live2d/player.html";

  /// 获取聊天 API 端点
  static String get chatTextEndpoint => "$backendUrl/api/v1/chat/text";
  static String get chatVoiceEndpoint => "$backendUrl/api/v1/chat/voice";
  static String get digitalHumanEndpoint => "$backendUrl/api/v1/digital-human/voice-interaction";
  static String get feedbackEndpoint => "$backendUrl/api/v1/chat/feedback";

  /// 获取音频文件 URL（相对路径转绝对）
  static String getAudioUrl(String relativePath) {
    if (relativePath.startsWith('http')) {
      return relativePath;
    }
    return "$backendUrl$relativePath";
  }

  /// 检查当前是否为开发环境
  static bool get isDevelopment => kDebugMode;

  /// 检查当前是否为生产环境
  static bool get isProduction => kReleaseMode;

  /// 打印当前配置信息（仅开发环境）
  static void printConfig() {
    if (kDebugMode) {
      print('📱 App Configuration:');
      print('  Environment: ${isDevelopment ? 'Development' : 'Production'}');
      print('  Backend URL: $backendUrl');
      print('  Live2D URL: $live2dPlayerUrl');
    }
  }
}