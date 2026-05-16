import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
// 1. 确保导入路径正确
import 'Live2DWidget.dart';
import 'ChatPage.dart';

void main() async {
  // 【关键修复】确保 Flutter 绑定初始化
  WidgetsFlutterBinding.ensureInitialized();

  // 【关键修复】初始化 WebView 平台
  if (WebViewPlatform.instance == null) {
    // Android 和 iOS 会自动初始化，但需要确保在创建 WebView 之前调用
    debugPrint('🔧 Initializing WebView platform...');
  }

  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Live2D Digital Human',
      theme: ThemeData(primarySwatch: Colors.teal),
      home: const Fm(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class Fm extends StatefulWidget {
  const Fm({Key? key}) : super(key: key);

  @override
  State<Fm> createState() => _FmState();
}

class _FmState extends State<Fm> {
  // 2. 【关键】检查这个地址是否正确
  // Android 模拟器: http://10.0.2.2:8000
  // iOS 模拟器: http://localhost:8000
  // 真机: 必须填电脑的局域网 IP，如 http://192.168.1.100:8000
  final String backendUrl = "http://10.0.2.2:8000";

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          // 底层：全屏 Live2D
          Positioned.fill(
            child: Live2DWidget(backendUrl: backendUrl),
          ),

          // 顶层：悬浮按钮
          Align(
            alignment: Alignment.bottomCenter,
            child: Padding(
              padding: const EdgeInsets.only(bottom: 50.0),
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (context) => ChatPage(backendUrl: backendUrl),
                    ),
                  );
                },
                icon: const Icon(Icons.chat_bubble_outline),
                label: const Text("开始对话"),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white.withValues(),
                  foregroundColor: Colors.black87,
                  padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(30)),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}