import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';
import 'dart:math';
import 'package:record/record.dart';
import 'package:path_provider/path_provider.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'Live2DWidget.dart';
import 'ChatPage.dart';
import 'AboutPage.dart';
import 'QuickQuestions.dart';
import 'config.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'AI景区数字导览员',
      theme: ThemeData(
        primarySwatch: Colors.teal,
        scaffoldBackgroundColor: Colors.white,
      ),
      home: const MainScaffold(),
      debugShowCheckedModeBanner: false,
    );
  }
}

// ==============================================================================
// 顶部标题栏（与对话页 AppBar 风格一致）
// ==============================================================================
class _HomeTopBar extends StatelessWidget {
  const _HomeTopBar();

  @override
  Widget build(BuildContext context) {
    return Positioned(
      top: 0,
      left: 0,
      right: 0,
      child: SafeArea(
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
          decoration: const BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [Color(0xDD00897B), Color(0x77008080), Colors.transparent],
            ),
          ),
          child: Row(
            children: [
              // 左侧：景区名称
              const Row(
                children: [
                  Icon(Icons.temple_buddhist, size: 20, color: Colors.white),
                  SizedBox(width: 8),
                  Text(
                    'AI景区导览',
                    style: TextStyle(
                      fontSize: 17,
                      fontWeight: FontWeight.bold,
                      color: Colors.white,
                      letterSpacing: 0.5,
                    ),
                  ),
                ],
              ),

              const Spacer(),

              // 右侧：功能快捷入口
              _buildHeaderBtn(icon: Icons.map_outlined, label: '路线'),
              const SizedBox(width: 6),
              _buildHeaderBtn(icon: Icons.local_fire_department_outlined, label: '热门'),
              const SizedBox(width: 6),
              _buildHeaderBtn(icon: Icons.confirmation_number_outlined, label: '门票'),
            ],
          ),
        ),
      ),
    );
  }

  static Widget _buildHeaderBtn({required IconData icon, required String label}) {
    return GestureDetector(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        decoration: BoxDecoration(
          color: Colors.white.withOpacity(0.2),
          borderRadius: BorderRadius.circular(16),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, size: 15, color: Colors.white),
            const SizedBox(width: 3),
            Text(label, style: const TextStyle(fontSize: 11, color: Colors.white, fontWeight: FontWeight.w500)),
          ],
        ),
      ),
    );
  }
}

// 旧版 _TopBarIconBtn 已删除，不再需要

// ==============================================================================
// 波浪装饰绘制器（模拟移动的波浪）
// ==============================================================================
class _WavePainter extends CustomPainter {
  final double progress;

  _WavePainter({required this.progress});

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..style = PaintingStyle.fill;

    // 上层波浪 — 青色
    final path1 = Path();
    path1.moveTo(0, size.height * 0.6);
    for (double x = 0; x <= size.width; x += 2) {
      final dx = x / size.width;
      final y = size.height * 0.4 +
          sin((dx * 2 * 3.14159 * 2) + progress * 2 * 3.14159) * 8 +
          sin((dx * 2 * 3.14159 * 3) + progress * 3.14159) * 4;
      path1.lineTo(x, y);
    }
    path1.lineTo(size.width, size.height);
    path1.lineTo(0, size.height);
    path1.close();
    paint.color = Colors.teal.withOpacity(0.12);
    canvas.drawPath(path1, paint);

    // 下层波浪 — 更淡的青色
    final path2 = Path();
    path2.moveTo(0, size.height * 0.5);
    for (double x = 0; x <= size.width; x += 2) {
      final dx = x / size.width;
      final y = size.height * 0.3 +
          cos((dx * 2 * 3.14159 * 2.5) + progress * 2 * 3.14159 + 2) * 6 +
          cos((dx * 2 * 3.14159 * 1.5) + progress * 3.14159 + 1) * 3;
      path2.lineTo(x, y);
    }
    path2.lineTo(size.width, size.height);
    path2.lineTo(0, size.height);
    path2.close();
    paint.color = Colors.teal.withOpacity(0.06);
    canvas.drawPath(path2, paint);

    // 细线装饰
    final linePaint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.0
      ..color = Colors.teal.withOpacity(0.25);
    final linePath = Path();
    for (double x = 0; x <= size.width; x += 2) {
      final dx = x / size.width;
      final y = size.height * 0.35 +
          sin((dx * 2 * 3.14159 * 2) + progress * 2 * 3.14159) * 8;
      if (x == 0) {
        linePath.moveTo(x, y);
      } else {
        linePath.lineTo(x, y);
      }
    }
    canvas.drawPath(linePath, linePaint);
  }

  @override
  bool shouldRepaint(covariant _WavePainter oldDelegate) =>
      oldDelegate.progress != progress;
}

/// 底部导航栏主框架
class MainScaffold extends StatefulWidget {
  const MainScaffold({super.key});

  @override
  State<MainScaffold> createState() => _MainScaffoldState();
}

class _MainScaffoldState extends State<MainScaffold> with TickerProviderStateMixin {
  int _currentIndex = 0;
  String get backendUrl => AppConfig.backendUrl;

  // ==================== 首页相关状态 ====================
  final GlobalKey<Live2DWidgetState> _live2DKey = GlobalKey<Live2DWidgetState>();
  final AudioRecorder _recorder = AudioRecorder();
  bool _isRecording = false;
  bool _isProcessing = false;
  bool _showWelcome = true;         // 首次打开显示欢迎引导
  String? _subtitleText;            // 数字人说话时的字幕
  String? _currentAnswerText;       // 当前回答文本（字幕用）
  int _homeRefreshKey = 0;          // 用于刷新首页

  // 动画控制器
  late final AnimationController _pulseController;
  late final AnimationController _waveController;
  late final Animation<double> _pulseAnim;
  late final Animation<double> _waveAnim;

  @override
  void initState() {
    super.initState();

    // 脉冲环动画（2秒一圈，无限循环）
    _pulseController = AnimationController(vsync: this, duration: const Duration(seconds: 2))
      ..repeat();
    _pulseAnim = Tween<double>(begin: 0.8, end: 1.4).animate(
      CurvedAnimation(parent: _pulseController, curve: Curves.easeOutSine),
    );

    // 波浪流动动画（3秒一周期）
    _waveController = AnimationController(vsync: this, duration: const Duration(seconds: 3))
      ..repeat();
    _waveAnim = Tween<double>(begin: 0.0, end: 1.0).animate(_waveController);

    _checkPermissions();
    _loadWelcomeFlag();
  }

  @override
  void dispose() {
    _pulseController.dispose();
    _waveController.dispose();
    _recorder.dispose();
    super.dispose();
  }

  Future<void> _checkPermissions() async {
    var status = await Permission.microphone.status;
    if (!status.isGranted) {
      await Permission.microphone.request();
    }
  }

  Future<void> _loadWelcomeFlag() async {
    final prefs = await SharedPreferences.getInstance();
    final dismissed = prefs.getBool('welcome_dismissed') ?? false;
    if (mounted) setState(() => _showWelcome = !dismissed);
  }

  void _dismissWelcome() async {
    setState(() => _showWelcome = false);
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('welcome_dismissed', true);
  }

  // ==================== 录音逻辑 ====================
  Future<void> _toggleRecording() async {
    if (_isRecording) {
      await _stopAndSendRecording();
    } else {
      await _startRecording();
    }
  }

  Future<void> _startRecording() async {
    try {
      final dir = await getTemporaryDirectory();
      final filePath = '${dir.path}/voice_${DateTime.now().millisecondsSinceEpoch}.m4a';
      await _recorder.start(
        const RecordConfig(encoder: AudioEncoder.aacLc, bitRate: 128000, sampleRate: 44100),
        path: filePath,
      );
      setState(() => _isRecording = true);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text("正在录音...松开发送"), duration: Duration(seconds: 1)),
        );
      }
    } catch (e) {
      debugPrint('Start recording error: $e');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text("录音启动失败，请检查权限")),
        );
      }
    }
  }

  Future<void> _stopAndSendRecording() async {
    try {
      final path = await _recorder.stop();
      if (path != null) {
        setState(() {
          _isRecording = false;
          _isProcessing = true;
        });
        await _sendVoiceToBackend(path);
      }
    } catch (e) {
      debugPrint('Stop recording error: $e');
      setState(() {
        _isRecording = false;
        _isProcessing = false;
      });
    }
  }

  Future<void> _sendVoiceToBackend(String filePath) async {
    try {
      var request = http.MultipartRequest('POST', Uri.parse('$backendUrl/api/v1/chat/voice'));
      request.fields['user_id'] = 'user_001';
      request.fields['session_id'] = 'session_${DateTime.now().millisecondsSinceEpoch}';
      request.files.add(await http.MultipartFile.fromPath('file', filePath));

      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        debugPrint('Backend response: $data');

        setState(() {
          _currentAnswerText = data['answer'] as String?;
          _subtitleText = data['answer'] as String?;
        });

        if (data['audio_url'] != null) {
          final audioUrl = data['audio_url'].startsWith('http')
              ? data['audio_url']
              : '$backendUrl${data['audio_url']}';

          final duration = data['duration'] as double?;
          final mouthSyncDataRaw = data['mouth_sync_data'] as List?;
          List<Map<String, dynamic>>? mouthSyncData;
          if (mouthSyncDataRaw != null) {
            mouthSyncData = mouthSyncDataRaw.map((item) => Map<String, dynamic>.from(item)).toList();
          }

          if (_live2DKey.currentState != null) {
            await _live2DKey.currentState!.playAudioWithMouthSync(
              audioUrl,
              duration: duration,
              mouthSyncData: mouthSyncData,
            );
          }
        }

        // 语音播完后隐藏字幕
        final dur = (data['duration'] as num?)?.toDouble() ?? 3.0;
        Future.delayed(Duration(milliseconds: (dur * 1000).toInt() + 500), () {
          if (mounted) setState(() => _subtitleText = null);
        });

        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text("数字人正在为您讲解..."), duration: Duration(seconds: 2)),
          );
        }
      } else {
        debugPrint('Voice interaction failed: ${response.statusCode}');
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text("语音处理失败")),
          );
        }
      }
    } catch (e) {
      debugPrint('Error sending voice: $e');
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text("网络错误")),
        );
      }
    } finally {
      setState(() {
        _isProcessing = false;
      });
      try {
        await File(filePath).delete();
      } catch (_) {}
    }
  }

  /// 处理快捷提问（走文字接口）
  Future<void> _handleQuickQuestion(String question) async {
    setState(() => _isProcessing = true);
    try {
      final response = await http.post(
        Uri.parse('$backendUrl/api/v1/chat/text'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          "user_id": "user_001",
          "session_id": "session_${DateTime.now().millisecondsSinceEpoch}",
          "message": question,
          "user_interests": [],
        }),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final answer = data['answer'] as String? ?? '';
        setState(() {
          _currentAnswerText = answer;
          _subtitleText = answer;
        });

        // 同时获取 TTS 语音
        _speakAnswer(answer);
      } else {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text("请求失败: ${response.statusCode}")),
          );
        }
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text("网络错误，请检查服务器连接")),
        );
      }
    } finally {
      setState(() => _isProcessing = false);
    }
  }

  /// 让数字人朗读回答文本
  Future<void> _speakAnswer(String text) async {
    try {
      final response = await http.post(
        Uri.parse('$backendUrl/api/v1/digital-human/voice-interaction'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'text': text, 'enableMouthSync': true}),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data['audioUrl'] != null) {
          final mouthSyncDataRaw = data['mouthSyncData'] as List?;
          List<Map<String, dynamic>>? mouthSyncData;
          if (mouthSyncDataRaw != null) {
            mouthSyncData = mouthSyncDataRaw.map((item) => Map<String, dynamic>.from(item)).toList();
          }

          if (_live2DKey.currentState != null) {
            await _live2DKey.currentState!.playAudioWithMouthSync(
              data['audioUrl'],
              duration: (data['duration'] as num?)?.toDouble(),
              mouthSyncData: mouthSyncData,
            );
          }
        }

        final dur = (data['duration'] as num?)?.toDouble() ?? 3.0;
        Future.delayed(Duration(milliseconds: (dur * 1000).toInt() + 500), () {
          if (mounted) setState(() => _subtitleText = null);
        });
      }
    } catch (e) {
      debugPrint('TTS error: $e');
    }
  }

  // ==================== 页面构建 ====================
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      extendBodyBehindAppBar: true,
      resizeToAvoidBottomInset: false,  // 防止键盘弹起时首页Live2D变形
      body: IndexedStack(
        index: _currentIndex,
        children: [
          _buildHomeTab(),
          ChatPage(backendUrl: backendUrl),
          const AboutPage(),
        ],
      ),
      bottomNavigationBar: Container(
        decoration: BoxDecoration(
          boxShadow: [
            BoxShadow(color: Colors.black.withOpacity(0.08), blurRadius: 10),
          ],
        ),
        child: BottomNavigationBar(
          currentIndex: _currentIndex,
          onTap: (index) => setState(() => _currentIndex = index),
          backgroundColor: Colors.white,
          selectedItemColor: Colors.teal,
          unselectedItemColor: Colors.grey,
          type: BottomNavigationBarType.fixed,
          selectedFontSize: 12,
          unselectedFontSize: 11,
          items: const [
            BottomNavigationBarItem(icon: Icon(Icons.home_outlined), activeIcon: Icon(Icons.home), label: '首页'),
            BottomNavigationBarItem(icon: Icon(Icons.chat_bubble_outline), activeIcon: Icon(Icons.chat_bubble), label: '对话'),
            BottomNavigationBarItem(icon: Icon(Icons.info_outline), activeIcon: Icon(Icons.info), label: '关于'),
          ],
        ),
      ),
    );
  }

  Widget _buildHomeTab() {
    return Stack(
      children: [
        // 底层：全屏 Live2D
        Positioned.fill(
          child: Live2DWidget(key: _live2DKey, backendUrl: backendUrl),
        ),

        // === 顶部标题栏 ===
        const _HomeTopBar(),

        // === 波浪装饰（Live2D和按钮区之间） ===
        Positioned(
          bottom: 155,
          left: 0,
          right: 0,
          child: AnimatedBuilder(
            animation: _waveAnim,
            builder: (context, child) => CustomPaint(
              painter: _WavePainter(progress: _waveAnim.value),
              size: const Size(double.infinity, 40),
            ),
          ),
        ),

        // 数字人字幕（说话时显示）
        if (_subtitleText != null && _subtitleText!.isNotEmpty)
          Positioned(
            bottom: 210,
            left: 20,
            right: 20,
            child: Center(
              child: Container(
                constraints: const BoxConstraints(maxWidth: 500),
                padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 12),
                decoration: BoxDecoration(
                  color: Colors.black.withOpacity(0.65),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Text(
                  _subtitleText!,
                  style: const TextStyle(color: Colors.white, fontSize: 16, height: 1.4),
                  textAlign: TextAlign.center,
                ),
              ),
            ),
          ),

        // 欢迎引导
        if (_showWelcome && !_isRecording && !_isProcessing)
          Positioned(
            top: 60,
            left: 10,
            right: 10,
            child: WelcomeGuide(onDismiss: _dismissWelcome),
          ),

        // 快捷提问区
        Positioned(
          bottom: 130,
          left: 0,
          right: 0,
          child: QuickQuestionsBar(onQuestionTap: _handleQuickQuestion),
        ),

        // 录音状态提示
        if (_isRecording || _isProcessing)
          Positioned(
            top: 50,
            left: 0,
            right: 0,
            child: Center(
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
                decoration: BoxDecoration(
                  color: _isRecording ? Colors.red : Colors.grey,
                  borderRadius: BorderRadius.circular(25),
                  boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.2), blurRadius: 10)],
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(_isRecording ? Icons.mic : Icons.hourglass_empty, color: Colors.white, size: 20),
                    const SizedBox(width: 8),
                    Text(
                      _isRecording ? '长按录音中...' : '处理中...',
                      style: const TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.bold),
                    ),
                  ],
                ),
              ),
            ),
          ),

        // 底部按钮区（麦克风 + 脉冲环）
        Align(
          alignment: Alignment.bottomCenter,
          child: Padding(
            padding: const EdgeInsets.only(bottom: 50),
            child: _buildMicButton(),
          ),
        ),
      ],
    );
  }

  Widget _buildMicButton() {
    return AnimatedBuilder(
      animation: _pulseAnim,
      builder: (context, child) {
        final pulseSize = 70 * _pulseAnim.value;
        final pulseOpacity = (1.4 - _pulseAnim.value).clamp(0.0, 0.35);
        return Stack(
          alignment: Alignment.center,
          children: [
            // 脉冲扩散环
            if (!_isRecording && !_isProcessing)
              Container(
                width: pulseSize,
                height: pulseSize,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: Colors.teal.withOpacity(pulseOpacity),
                    width: 1.5,
                  ),
                ),
              ),

            // 麦克风按钮
            GestureDetector(
              onLongPressStart: (_) { if (!_isProcessing) _toggleRecording(); },
              onLongPressEnd: (_) { if (_isRecording) _toggleRecording(); },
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
                      color: _isRecording ? Colors.red.withOpacity(0.4) : Colors.teal.withOpacity(0.15),
                      blurRadius: _isRecording ? 20 : 12,
                      spreadRadius: _isRecording ? 5 : 2,
                    ),
                  ],
                ),
                child: Center(
                  child: _isProcessing
                      ? const SizedBox(width: 24, height: 24, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                      : Icon(
                          _isRecording ? Icons.mic : Icons.mic_none,
                          size: _isRecording ? 32 : 28,
                          color: _isRecording ? Colors.white : Colors.teal,
                        ),
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}
