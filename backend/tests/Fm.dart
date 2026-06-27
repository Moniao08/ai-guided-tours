import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';
import 'package:record/record.dart';
import 'package:path_provider/path_provider.dart';
import 'package:permission_handler/permission_handler.dart';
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

  // GlobalKey 用于访问 Live2DWidget 的状态
  final GlobalKey<Live2DWidgetState> _live2DKey = GlobalKey<Live2DWidgetState>();

  // 录音相关
  final AudioRecorder _recorder = AudioRecorder();
  bool _isRecording = false;
  String? _recordedFilePath;
  bool _isProcessing = false;

  @override
  void initState() {
    super.initState();
    _checkPermissions();
  }

  @override
  void dispose() {
    _recorder.dispose();
    super.dispose();
  }

  // 检查麦克风权限
  Future<void> _checkPermissions() async {
    var status = await Permission.microphone.status;
    if (!status.isGranted) {
      await Permission.microphone.request();
    }
  }

  // 开始/停止录音
  Future<void> _toggleRecording() async {
    if (_isRecording) {
      // 停止录音并发送
      await _stopAndSendRecording();
    } else {
      // 开始录音
      await _startRecording();
    }
  }

  // 开始录音
  Future<void> _startRecording() async {
    try {
      final dir = await getTemporaryDirectory();
      final filePath = '${dir.path}/voice_${DateTime.now().millisecondsSinceEpoch}.m4a';

      await _recorder.start(
        const RecordConfig(
          encoder: AudioEncoder.aacLc,
          bitRate: 128000,
          sampleRate: 44100,
        ),
        path: filePath,
      );

      setState(() {
        _isRecording = true;
        _recordedFilePath = filePath;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text("正在录音..."),
          duration: Duration(seconds: 1),
        ),
      );
    } catch (e) {
      debugPrint('❌ Start recording error: $e');
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("录音启动失败，请检查权限")),
      );
    }
  }

  // 停止录音并发送
  Future<void> _stopAndSendRecording() async {
    try {
      final path = await _recorder.stop();
      if (path != null) {
        setState(() {
          _isRecording = false;
          _isProcessing = true;
        });

        // 发送语音到后端
        await _sendVoiceToBackend(path);
      }
    } catch (e) {
      debugPrint('❌ Stop recording error: $e');
      setState(() {
        _isRecording = false;
        _isProcessing = false;
      });
    }
  }

  // 发送语音到后端
  Future<void> _sendVoiceToBackend(String filePath) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$backendUrl/api/v1/chat/voice'),
      );

      request.fields['user_id'] = 'user_001';
      request.fields['session_id'] = 'session_${DateTime.now().millisecondsSinceEpoch}';
      request.files.add(await http.MultipartFile.fromPath('file', filePath));

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        
        debugPrint('✅ 收到后端响应: $data');
        
        // 如果后端返回音频URL和文本，通知 Live2DWidget 播放并启动嘴型同步
        if (data['audio_url'] != null) {
          final audioUrl = data['audio_url'].startsWith('http') 
              ? data['audio_url'] 
              : '$backendUrl${data['audio_url']}';
          
          debugPrint('🎵 音频URL: $audioUrl');
          
          // 获取嘴型同步数据和时长
          final duration = data['duration'] as double?;
          final mouthSyncDataRaw = data['mouth_sync_data'] as List?;
          
          List<Map<String, dynamic>>? mouthSyncData;
          if (mouthSyncDataRaw != null) {
            mouthSyncData = mouthSyncDataRaw.map((item) {
              return Map<String, dynamic>.from(item);
            }).toList();
          }
          
          debugPrint('⏱️ 时长: $duration, 嘴型数据帧数: ${mouthSyncData?.length ?? 0}');
          
          // 调用 Live2DWidget 播放音频并同步嘴型
          if (_live2DKey.currentState != null) {
            await _live2DKey.currentState!.playAudioWithMouthSync(
              audioUrl,
              duration: duration,
              mouthSyncData: mouthSyncData,
            );
          }
        }
        
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text("发送成功！数字人正在说话..."),
            duration: Duration(seconds: 2),
          ),
        );
      } else {
        debugPrint('❌ Voice interaction failed: ${response.statusCode}');
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text("语音处理失败")),
        );
      }
    } catch (e) {
      debugPrint('❌ Error sending voice: $e');
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("网络错误")),
      );
    } finally {
      setState(() {
        _isProcessing = false;
      });

      // 清理临时文件
      try {
        await File(filePath).delete();
      } catch (_) {}
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          // 底层：全屏 Live2D（带 GlobalKey）
          Positioned.fill(
            child: Live2DWidget(key: _live2DKey, backendUrl: backendUrl),
          ),

          // 顶层：悬浮按钮区域
          Align(
            alignment: Alignment.bottomCenter,
            child: Padding(
              padding: const EdgeInsets.only(bottom: 50.0),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  // 语音对话按钮（圆形）
                  GestureDetector(
                    onLongPressStart: (_) {
                      if (!_isProcessing) {
                        _toggleRecording();
                      }
                    },
                    onLongPressEnd: (_) {
                      if (_isRecording) {
                        _toggleRecording();
                      }
                    },
                    child: AnimatedContainer(
                      duration: const Duration(milliseconds: 200),
                      width: _isRecording ? 80 : 70,
                      height: _isRecording ? 80 : 70,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: _isRecording 
                            ? Colors.red.withOpacity(0.9)
                            : _isProcessing
                                ? Colors.grey.withOpacity(0.7)
                                : Colors.white.withOpacity(0.9),
                        boxShadow: [
                          BoxShadow(
                            color: _isRecording 
                                ? Colors.red.withOpacity(0.4)
                                : Colors.black.withOpacity(0.2),
                            blurRadius: _isRecording ? 20 : 10,
                            spreadRadius: _isRecording ? 5 : 2,
                          ),
                        ],
                      ),
                      child: Center(
                        child: _isProcessing
                            ? const SizedBox(
                                width: 24,
                                height: 24,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                  color: Colors.white,
                                ),
                              )
                            : Icon(
                                _isRecording ? Icons.mic : Icons.mic_none,
                                size: _isRecording ? 32 : 28,
                                color: _isRecording 
                                    ? Colors.white
                                    : Colors.teal,
                              ),
                      ),
                    ),
                  ),

                  const SizedBox(width: 20),

                  // 聊天页面入口按钮
                  ElevatedButton.icon(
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
                      backgroundColor: Colors.white.withOpacity(0.9),
                      foregroundColor: Colors.black87,
                      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(30)),
                    ),
                  ),
                ],
              ),
            ),
          ),

          // 录音状态提示
          if (_isRecording || _isProcessing)
            Positioned(
              top: 40,
              left: 0,
              right: 0,
              child: Center(
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
                  decoration: BoxDecoration(
                    color: _isRecording ? Colors.red : Colors.grey,
                    borderRadius: BorderRadius.circular(25),
                    boxShadow: [
                      BoxShadow(
                        color: Colors.black.withOpacity(0.2),
                        blurRadius: 10,
                      ),
                    ],
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Icon(
                        _isRecording ? Icons.mic : Icons.hourglass_empty,
                        color: Colors.white,
                        size: 20,
                      ),
                      const SizedBox(width: 8),
                      Text(
                        _isRecording ? '长按录音中...' : '处理中...',
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}
