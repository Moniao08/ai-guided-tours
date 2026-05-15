import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;

class Live2DWidget extends StatefulWidget {
  final String backendUrl;

  const Live2DWidget({Key? key, required this.backendUrl}) : super(key: key);

  @override
  State<Live2DWidget> createState() => _Live2DWidgetState();
}

class _Live2DWidgetState extends State<Live2DWidget> {
  late WebViewController _controller;
  bool _isLoaded = false;

  @override
  void initState() {
    super.initState();
    _initWebView();
  }

  void _initWebView() {
    // 【关键修复】必须在 Controller 初始化时设置 NavigationDelegate
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setNavigationDelegate(
        NavigationDelegate(
          // 1. 页面加载完成后触发
          onPageFinished: (String url) async {
            debugPrint('✅ Page Loaded: $url');

            // 更新状态，隐藏转圈
            if (mounted) {
              setState(() {
                _isLoaded = true;
              });
            }

            // 2. 【核心】主动调用 HTML 中的 initLive2D
            try {
              await _controller.runJavaScript('initLive2D({});');
              debugPrint('✅ Called initLive2D');
            } catch (e) {
              debugPrint('❌ JS Error: $e');
            }
          },
          // 3. 错误监听
          onWebResourceError: (WebResourceError error) {
            debugPrint('❌ Resource Error: ${error.description}');
          },
        ),
      )
      ..loadRequest(Uri.parse('${widget.backendUrl}/static/live2d/player.html'));
  }

  Future<void> updateLipSync(String audioUrl) async {
    if (!_isLoaded) return;
    try {
      final response = await http.post(
        Uri.parse('${widget.backendUrl}/api/v1/digital-human/lip-sync'),
        headers: {"Content-Type": "application/json"},
        body: jsonEncode({'audio_url': audioUrl}),
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final visemes = data['visemes'];
        await _controller.runJavaScript(
            'if (typeof setLipSyncData === "function") { setLipSyncData(${jsonEncode(visemes)}); }'
        );
      }
    } catch (e) {
      debugPrint("Lip Sync Error: $e");
    }
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        // WebView 主体
        WebViewWidget(controller: _controller),

        // 转圈动画：只有当 _isLoaded 为 false 时才显示
        if (!_isLoaded)
          Container(
            color: Colors.black,
            child: const Center(
              child: CircularProgressIndicator(color: Colors.white),
            ),
          ),
      ],
    );
  }
}