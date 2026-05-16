import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';

class Live2DWidget extends StatefulWidget {
  final String backendUrl;

  const Live2DWidget({Key? key, required this.backendUrl}) : super(key: key);

  @override
  State<Live2DWidget> createState() => _Live2DWidgetState();
}

class _Live2DWidgetState extends State<Live2DWidget> {
  WebViewController? _controller;  // 【修复】改为可空类型
  bool _isLoaded = false;
  String _errorMessage = '';

  @override
  void initState() {
    super.initState();
    debugPrint('🔧 Live2DWidget initState called');
    debugPrint('🔧 Backend URL: ${widget.backendUrl}');
    _initWebView();
  }

  void _initWebView() {
    final url = '${widget.backendUrl}/static/live2d/player.html';
    debugPrint('🌐 Loading URL: $url');
    
    // 【修复】先创建控制器，再配置
    final controller = WebViewController();
    
    controller
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..addJavaScriptChannel(
        'DebugChannel',
        onMessageReceived: (JavaScriptMessage message) {
          debugPrint('📢 JS Debug: ${message.message}');
        },
      )
      ..setNavigationDelegate(
        NavigationDelegate(
          onPageStarted: (String url) {
            debugPrint('🔄 Page loading: $url');
            if (mounted) {
              setState(() {
                _isLoaded = false;
                _errorMessage = '';
              });
            }
          },
          onPageFinished: (String url) async {
            debugPrint('✅ Page Loaded: $url');

            // 【修复】等待一小段时间确保所有资源加载完成
            await Future.delayed(const Duration(milliseconds: 500));

            if (mounted) {
              setState(() {
                _isLoaded = true;
              });
            }

            debugPrint('✅ Waiting for Live2D initialization...');
            
            // 【新增】检查是否有错误
            try {
              final result = await controller.runJavaScriptReturningResult(
                'typeof live2dModel !== "undefined" && live2dModel !== null ? "loaded" : "not_loaded"',
              );
              debugPrint('🔍 Live2D Model Status: $result');
            } catch (e) {
              debugPrint('❌ Check model status failed: $e');
            }
          },
          onWebResourceError: (WebResourceError error) {
            debugPrint('❌ Resource Error: ${error.description}');
            debugPrint('   Error Code: ${error.errorCode}');
            debugPrint('   Error Type: ${error.errorType}');
            debugPrint('   Is For Main Frame: ${error.isForMainFrame}');
            
            String errorDetails = '资源加载失败: ${error.description}';
            
            if (mounted) {
              setState(() {
                _errorMessage = errorDetails;
              });
            }
          },
        ),
      )
      ..loadRequest(Uri.parse(url));
    
    // 【修复】最后赋值给 _controller
    if (mounted) {
      setState(() {
        _controller = controller;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    // 【修复】如果控制器还没初始化，显示加载状态
    if (_controller == null) {
      return Container(
        color: Colors.black,
        child: const Center(
          child: CircularProgressIndicator(color: Colors.white),
        ),
      );
    }

    return Stack(
      children: [
        // 1. WebView 主体
        WebViewWidget(controller: _controller!),

        // 2. 加载指示器
        if (!_isLoaded && _errorMessage.isEmpty)
          Container(
            color: Colors.black.withValues(alpha: 0.5),
            child: const Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  CircularProgressIndicator(color: Colors.white),
                  SizedBox(height: 16),
                  Text(
                    '正在加载 Live2D...',
                    style: TextStyle(color: Colors.white, fontSize: 14),
                  ),
                ],
              ),
            ),
          ),

        // 3. 错误提示
        if (_errorMessage.isNotEmpty)
          Container(
            color: Colors.black.withValues(alpha: 0.7),
            child: Center(
              child: Padding(
                padding: const EdgeInsets.all(20.0),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.error_outline, color: Colors.red, size: 48),
                    const SizedBox(height: 16),
                    Text(
                      _errorMessage,
                      style: const TextStyle(color: Colors.white, fontSize: 14),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 16),
                    ElevatedButton(
                      onPressed: () {
                        setState(() {
                          _errorMessage = '';
                          _isLoaded = false;
                        });
                        _initWebView();
                      },
                      child: const Text('重试'),
                    ),
                  ],
                ),
              ),
            ),
          ),
      ],
    );
  }
}
