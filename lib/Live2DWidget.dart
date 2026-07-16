import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:audioplayers/audioplayers.dart';

class Live2DWidget extends StatefulWidget {
  final String backendUrl;

  const Live2DWidget({Key? key, required this.backendUrl}) : super(key: key);

  @override
  State<Live2DWidget> createState() => Live2DWidgetState();
}

class Live2DWidgetState extends State<Live2DWidget> {
  WebViewController? _controller;
  bool _isLoaded = false;
  String _errorMessage = '';
  bool _isSpeaking = false;
  double _mouthOpenValue = 0.0;
  final AudioPlayer _audioPlayer = AudioPlayer();

  @override
  void initState() {
    super.initState();
    debugPrint('🔧 Live2DWidget 开始初始化...');
    _setupWebView();
  }

  Future<void> _setupWebView() async {
    final controller = WebViewController();

    // 【关键】设置调试日志
    controller.setJavaScriptMode(JavaScriptMode.unrestricted);
    
    // 启用调试和DOM存储
    controller.enableZoom(false);
    controller.setBackgroundColor(Colors.transparent);

    // 添加 JS 通信通道，用于接收 HTML 里的 console.log
    controller.addJavaScriptChannel(
      'DebugChannel',
      onMessageReceived: (JavaScriptMessage message) {
        debugPrint('📢 [JS] ${message.message}');
      },
    );

    // 添加嘴型同步通信通道
    controller.addJavaScriptChannel(
      'MouthSyncChannel',
      onMessageReceived: (JavaScriptMessage message) {
        debugPrint('👄 [Mouth Sync] ${message.message}');
        final data = jsonDecode(message.message);
        if (data['type'] == 'mouthUpdate') {
          if (mounted) {
            setState(() {
              _mouthOpenValue = data['value']?.toDouble() ?? 0.0;
            });
          }
        }
      },
    );

    controller.setNavigationDelegate(
      NavigationDelegate(
        onPageStarted: (String url) {
          debugPrint('🔄 页面开始加载: $url');
        },
        onPageFinished: (String url) async {
          debugPrint('✅ 页面加载完成: $url');
          if (mounted) {
            setState(() {
              _isLoaded = true;
            });
          }
        },
        onWebResourceError: (WebResourceError error) {
          debugPrint('❌ 资源错误: ${error.description}');
          if (mounted) {
            setState(() {
              _errorMessage = '加载失败: ${error.description}';
            });
          }
        },
      ),
    );

    // 注入一段 JS，把 console.log 转发给 Flutter 的 DebugChannel
    await controller.runJavaScript('''
      window.console.log = function(msg) {
        DebugChannel.postMessage('LOG: ' + msg);
      };
      window.console.error = function(msg) {
        DebugChannel.postMessage('ERROR: ' + msg);
      };
    ''');

    final url = '${widget.backendUrl}/static/live2d/player.html';
    debugPrint('🌐 正在请求: $url');
    await controller.loadRequest(Uri.parse(url));

    if (mounted) {
      setState(() {
        _controller = controller;
      });
    }
  }

  /// 公开方法：播放音频并启动嘴型同步（供外部调用）
  Future<void> playAudioWithMouthSync(
      String audioUrl, {
        double? duration,
        List<Map<String, dynamic>>? mouthSyncData,
      }) async {
    if (_controller == null) {
      debugPrint('❌ WebView controller is null');
      return;
    }

    debugPrint('🎵 Playing audio with mouth sync: $audioUrl');
    debugPrint('📊 Duration: $duration, Mouth sync frames: ${mouthSyncData?.length ?? 0}');

    setState(() {
      _isSpeaking = true;
    });

    // 播放音频（使用 Flutter 的 audioplayers）
    await _playAudio(audioUrl);

    // 启动嘴型同步动画（使用真实数据或模拟）
    if (mouthSyncData != null && mouthSyncData.isNotEmpty) {
      await _startMouthSyncAnimationWithData(mouthSyncData, duration ?? 3.0);
    } else {
      await _startMouthSyncAnimation(duration ?? 3.0);
    }
  }

  /// 发送语音文本到后端并获取音频
  Future<void> sendVoiceInteraction(String text) async {
    if (_controller == null) return;

    debugPrint('🎤 Sending voice interaction: $text');

    try {
      setState(() {
        _isSpeaking = true;
      });

      // 调用后端语音接口 - 注意路径是 /api/v1/digital-human/voice-interaction
      final response = await http.post(
        Uri.parse('${widget.backendUrl}/api/v1/digital-human/voice-interaction'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'text': text,
          'enableMouthSync': true,
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);

        // 如果后端返回音频URL，播放音频
        if (data['audioUrl'] != null) {
          final mouthSyncData = data['mouthSyncData'] as List?;
          final duration = data['duration'] as double?;

          List<Map<String, dynamic>>? mouthSyncList;
          if (mouthSyncData != null) {
            mouthSyncList = mouthSyncData.map((item) {
              return Map<String, dynamic>.from(item);
            }).toList();
          }

          await playAudioWithMouthSync(
            data['audioUrl'],
            duration: duration,
            mouthSyncData: mouthSyncList,
          );
        }
      } else {
        debugPrint('❌ Voice interaction failed: ${response.statusCode}');
      }
    } catch (e) {
      debugPrint('❌ Error in voice interaction: $e');
    }
  }

  /// 播放音频（使用 Flutter 的 audioplayers）
  Future<void> _playAudio(String audioUrl) async {
    try {
      // 如果是相对路径，补全为完整URL
      final fullUrl = audioUrl.startsWith('http')
          ? audioUrl
          : '${widget.backendUrl}$audioUrl';

      debugPrint('🔊 开始播放音频: $fullUrl');

      await _audioPlayer.stop();
      await _audioPlayer.play(UrlSource(fullUrl));

      debugPrint('✅ 音频播放已开始');
    } catch (e) {
      debugPrint('❌ 音频播放失败: $e');
    }
  }

  /// 使用真实数据启动嘴型同步动画
  Future<void> _startMouthSyncAnimationWithData(
      List<Map<String, dynamic>> mouthSyncData,
      double duration,
      ) async {
    if (_controller == null) return;

    final mouthSyncJson = jsonEncode(mouthSyncData);

    await _controller!.runJavaScript('''
      (function() {
        const mouthSyncData = $mouthSyncJson;
        const duration = $duration;
        if (window.startMouthSyncWithData) {
          window.startMouthSyncWithData(mouthSyncData, duration);
        }
      })();
    ''');

    // 在动画结束后停止 _isSpeaking 状态
    Future.delayed(Duration(milliseconds: (duration * 1000).toInt()), () {
      if (mounted) {
        setState(() {
          _isSpeaking = false;
        });
      }
    });
  }

  /// 模拟嘴型同步动画（备用方案）
  Future<void> _startMouthSyncAnimation([double duration = 3.0]) async {
    if (_controller == null) return;

    // 模拟嘴型动画 - 在实际应用中，这应该根据音频的振幅来调整
    await _controller!.runJavaScript('''
      (function() {
        let mouthFrame = 0;
        const totalFrames = ${(duration * 20).toInt()}; // 每秒20帧
        const animationDuration = ${(duration * 1000).toInt()};
        
        const animate = () => {
          mouthFrame++;
          
          // 模拟嘴型开合（正弦波）
          const mouthOpen = Math.sin(mouthFrame / totalFrames * Math.PI * 6) * 0.5 + 0.5;
          
          // 通过 MouthSyncChannel 发送嘴型数据到 Flutter
          MouthSyncChannel.postMessage(JSON.stringify({
            type: 'mouthUpdate',
            value: mouthOpen
          }));
          
          // 在 Live2D 中应用嘴型
          if (window.live2dModel && window.live2dModel.coreModel) {
            const index = window.live2dModel.coreModel.getParameterIndexById("ParamMouthOpenY");
            if (index !== -1) {
              window.live2dModel.coreModel.setParameterValueByIndex(index, mouthOpen);
            }
          }
          
          if (mouthFrame < totalFrames) {
            setTimeout(animate, animationDuration / totalFrames);
          } else {
            // 重置嘴型
            if (window.live2dModel && window.live2dModel.coreModel) {
              const index = window.live2dModel.coreModel.getParameterIndexById("ParamMouthOpenY");
              if (index !== -1) {
                window.live2dModel.coreModel.setParameterValueByIndex(index, 0);
              }
            }
            MouthSyncChannel.postMessage(JSON.stringify({
              type: 'mouthUpdate',
              value: 0
            }));
          }
        };
        
        animate();
      })();
    ''');

    // 在动画结束后停止 _isSpeaking 状态
    Future.delayed(Duration(milliseconds: (duration * 1000).toInt()), () {
      if (mounted) {
        setState(() {
          _isSpeaking = false;
        });
      }
    });
  }

  /// 停止嘴型同步
  Future<void> stopMouthSync() async {
    if (_controller == null) return;

    await _audioPlayer.stop();

    await _controller!.runJavaScript('''
      if (window.live2dModel && window.live2dModel.coreModel) {
        const index = window.live2dModel.coreModel.getParameterIndexById("ParamMouthOpenY");
        if (index !== -1) {
          window.live2dModel.coreModel.setParameterValueByIndex(index, 0);
        }
      }
    ''');

    setState(() {
      _mouthOpenValue = 0.0;
      _isSpeaking = false;
    });
  }

  @override
  void dispose() {
    _audioPlayer.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_controller == null) {
      return const Scaffold(
        backgroundColor: Colors.black,
        body: Center(child: CircularProgressIndicator(color: Colors.white)),
      );
    }

    return Stack(
      children: [
        WebViewWidget(controller: _controller!),

        // 如果还没加载完，显示遮罩
        if (!_isLoaded && _errorMessage.isEmpty)
          Container(
            color: Colors.black.withValues(alpha: 0.5),
            child: const Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  CircularProgressIndicator(color: Colors.white),
                  SizedBox(height: 10),
                  Text("正在唤醒数字人...", style: TextStyle(color: Colors.white)),
                ],
              ),
            ),
          ),

        // 如果有错误，显示错误信息
        if (_errorMessage.isNotEmpty)
          Container(
            color: Colors.black87,
            child: Center(
              child: Padding(
                padding: const EdgeInsets.all(20.0),
                child: Text(_errorMessage, style: const TextStyle(color: Colors.red)),
              ),
            ),
          ),

        // 显示嘴型同步状态指示器（可选）
        if (_isSpeaking)
          Positioned(
            top: 20,
            right: 20,
            child: Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: Colors.green.withOpacity(0.8),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.volume_up, size: 16, color: Colors.white),
                  SizedBox(width: 4),
                  Text(
                    '说话中',
                    style: TextStyle(color: Colors.white, fontSize: 12),
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }
}
