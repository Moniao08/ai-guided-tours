import 'package:flutter/material.dart';
import 'package:frontend/config.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'dart:io';
import 'package:record/record.dart';
import 'package:path_provider/path_provider.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:audioplayers/audioplayers.dart';
import 'package:flutter_markdown/flutter_markdown.dart';

/// 知识分类定义（与后端 sdb.json 对应）
class KnowledgeCategory {
  final String label;
  final String icon;
  final List<String> questions;

  const KnowledgeCategory(this.label, this.icon, this.questions);
}

const List<KnowledgeCategory> _categories = [
  KnowledgeCategory('景区概览', '🏯', ['故宫的开放时间是几点？', '故宫门票多少钱？', '故宫怎么去最方便？']),
  KnowledgeCategory('景点讲解', '🏛', ['太和殿是做什么的？', '乾清宫有什么历史？', '御花园有什么特色？']),
  KnowledgeCategory('历史文化', '📜', ['故宫是谁下令建造的？', '故宫有多少年历史？', '故宫为什么叫紫禁城？']),
  KnowledgeCategory('常见问题', '💬', ['故宫可以带宠物吗？', '故宫有轮椅通道吗？', '附近有什么好吃的？']),
];

// ==============================================================================
// ChatPage — 对话页面（带 Markdown 渲染 + 知识分类标签 + 反馈按钮）
// ==============================================================================
class ChatPage extends StatefulWidget {
  final String backendUrl;
  const ChatPage({Key? key, required this.backendUrl}) : super(key: key);

  @override
  State<ChatPage> createState() => _ChatPageState();
}

class _ChatPageState extends State<ChatPage> {
  final TextEditingController _textController = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<ChatMessage> _messages = [];
  final AudioRecorder _recorder = AudioRecorder();
  final AudioPlayer _audioPlayer = AudioPlayer();
  bool _isRecording = false;
  bool _isSending = false;

  @override
  void initState() {
    super.initState();
    _checkPermissions();
  }

  @override
  void dispose() {
    _textController.dispose();
    _scrollController.dispose();
    _recorder.dispose();
    _audioPlayer.dispose();
    super.dispose();
  }

  Future<void> _checkPermissions() async {
    var status = await Permission.microphone.status;
    if (!status.isGranted) await Permission.microphone.request();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  // ==================== 发送逻辑 ====================
  String? _currentUserId;
  String? _currentSessionId;

  Future<void> _sendTextMessage(String text) async {
    if (text.trim().isEmpty) return;

    // 生成用户ID和会话ID（如果还没有）
    _currentUserId ??= 'user_${DateTime.now().millisecondsSinceEpoch}';
    _currentSessionId ??= 'session_${DateTime.now().millisecondsSinceEpoch}';

    setState(() {
      _messages.add(ChatMessage(text: text, isUser: true, userId: _currentUserId, sessionId: _currentSessionId));
      _isSending = true;
    });
    _textController.clear();
    _scrollToBottom();

    try {
      final response = await http.post(
        Uri.parse('${widget.backendUrl}/api/v1/chat/text'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          "user_id": _currentUserId,
          "session_id": _currentSessionId,
          "message": text,
          "user_interests": [],
        }),
      );
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _messages.add(ChatMessage(
            text: data['answer'] ?? '',
            isUser: false,
            audioUrl: data['audio_url'],
            userId: _currentUserId,
            sessionId: _currentSessionId,
          ));
        });
      } else {
        _addError("发送失败: ${response.statusCode}");
      }
    } catch (e) {
      _addError("网络错误: $e");
    } finally {
      setState(() => _isSending = false);
      _scrollToBottom();
    }
  }

  /// 处理知识分类标签点击
  void _handleCategoryTap(KnowledgeCategory cat) {
    if (cat.questions.isNotEmpty) {
      _sendTextMessage(cat.questions.first);
    }
  }

  // ==================== 录音逻辑 ====================
  Future<void> _toggleRecording() async {
    if (_isRecording) {
      try {
        final path = await _recorder.stop();
        if (path != null) {
          setState(() => _isRecording = false);
          _sendVoiceMessage(path);
        }
      } catch (e) {
        setState(() => _isRecording = false);
      }
    } else {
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
            const SnackBar(content: Text("正在录音...再次点击发送"), duration: Duration(seconds: 2)),
          );
        }
      } catch (e) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text("录音启动失败，请检查权限")),
          );
        }
      }
    }
  }

  Future<void> _sendVoiceMessage(String filePath) async {
    // 生成用户ID和会话ID（如果还没有）
    _currentUserId ??= 'user_${DateTime.now().millisecondsSinceEpoch}';
    _currentSessionId ??= 'session_${DateTime.now().millisecondsSinceEpoch}';

    setState(() => _isSending = true);
    setState(() {
      _messages.add(ChatMessage(text: "[语音消息]", isUser: true, isVoice: true, userId: _currentUserId, sessionId: _currentSessionId));
    });
    _scrollToBottom();

    try {
      var request = http.MultipartRequest('POST', Uri.parse('${widget.backendUrl}/api/v1/chat/voice'));
      request.fields['user_id'] = _currentUserId!;
      request.fields['session_id'] = _currentSessionId!;
      request.files.add(await http.MultipartFile.fromPath('file', filePath));
      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          _messages.add(ChatMessage(
            text: data['answer'] ?? '',
            isUser: false,
            audioUrl: data['audio_url'],
            userId: _currentUserId,
            sessionId: _currentSessionId,
          ));
        });
      } else {
        _addError("语音处理失败: ${response.statusCode}");
      }
    } catch (e) {
      _addError("语音发送错误: $e");
    } finally {
      setState(() => _isSending = false);
      _scrollToBottom();
      try { await File(filePath).delete(); } catch (_) {}
    }
  }

  // ==================== 音频播放 ====================
  Future<void> _playAudio(String? url) async {
    if (url == null) return;
    final fullUrl = url.startsWith('http') ? url : '${widget.backendUrl}$url';
    try {
      await _audioPlayer.stop();
      await _audioPlayer.play(UrlSource(fullUrl));
    } catch (e) {
      debugPrint('Play audio error: $e');
    }
  }

  void _addError(String error) {
    setState(() {
      _messages.add(ChatMessage(text: error, isUser: false, isError: true));
    });
  }

  /// 反馈按钮点击
  void _toggleFeedback(int msgIndex, bool isPositive) async {
    final msg = _messages[msgIndex];
    final newFeedback = isPositive ? (msg.feedback == 1 ? 0 : 1) : (msg.feedback == -1 ? 0 : -1);

    // 立即更新 UI
    setState(() {
      msg.feedback = newFeedback;
    });

    // 如果有反馈，发送到后端
    if (newFeedback != 0 && msg.userId != null && msg.sessionId != null) {
      try {
        final response = await http.post(
          Uri.parse(AppConfig.feedbackEndpoint),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({
            'user_id': msg.userId,
            'session_id': msg.sessionId,
            'query': msg.text,
            'feedback': newFeedback,
          }),
        );

        if (response.statusCode != 200) {
          print('Feedback API error: ${response.statusCode}');
        }
      } catch (e) {
        print('Feedback error: $e');
      }
    }
  }

  // ==================== UI 构建 ====================
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("智能导览助手"),
        backgroundColor: Colors.teal,
        foregroundColor: Colors.white,
        elevation: 0,
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(46),
          child: _buildCategoryBar(),
        ),
      ),
      body: Column(
        children: [
          // 消息列表
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: const EdgeInsets.all(14),
              itemCount: _messages.length,
              itemBuilder: (context, index) => _buildMessageBubble(_messages[index], index),
            ),
          ),
          // 底部输入区
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 8),
            decoration: BoxDecoration(
              color: Colors.white,
              boxShadow: [BoxShadow(color: Colors.grey.withOpacity(0.2), blurRadius: 5)],
            ),
            child: Row(
              children: [
                IconButton(
                  icon: Icon(
                    _isRecording ? Icons.stop_circle : Icons.mic,
                    color: _isRecording ? Colors.red : Colors.teal,
                    size: 28,
                  ),
                  onPressed: _isSending ? null : _toggleRecording,
                ),
                Expanded(
                  child: TextField(
                    controller: _textController,
                    enabled: !_isSending && !_isRecording,
                    decoration: InputDecoration(
                      hintText: _isRecording ? "正在录音..." : "输入文字...",
                      border: OutlineInputBorder(borderRadius: BorderRadius.circular(20), borderSide: BorderSide.none),
                      filled: true,
                      fillColor: Colors.grey[100],
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                    ),
                    onSubmitted: _sendTextMessage,
                  ),
                ),
                const SizedBox(width: 8),
                IconButton(
                  icon: _isSending
                      ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2))
                      : const Icon(Icons.send, color: Colors.teal),
                  onPressed: _isSending || _isRecording ? null : () => _sendTextMessage(_textController.text),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  /// 知识分类标签栏
  Widget _buildCategoryBar() {
    return Container(
      color: Colors.white,
      padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: Row(
          children: _categories.map((cat) {
            return Padding(
              padding: const EdgeInsets.symmetric(horizontal: 4),
              child: ActionChip(
                avatar: Text(cat.icon, style: const TextStyle(fontSize: 14)),
                label: Text(cat.label, style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w500)),
                backgroundColor: Colors.white,
                side: const BorderSide(color: Color(0x22008080)),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
                onPressed: () => _handleCategoryTap(cat),
              ),
            );
          }).toList(),
        ),
      ),
    );
  }

  /// 消息气泡
  Widget _buildMessageBubble(ChatMessage msg, int index) {
    final isUser = msg.isUser;
    return Align(
      alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.only(bottom: 10),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.8),
        decoration: BoxDecoration(
          color: msg.isError
              ? Colors.red.shade50
              : isUser
                  ? Colors.teal
                  : Colors.white,
          borderRadius: BorderRadius.circular(16),
          boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.05), blurRadius: 4)],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // 消息内容
            if (msg.isVoice)
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.mic, color: isUser ? Colors.white : Colors.teal, size: 16),
                  const SizedBox(width: 4),
                  Text(msg.text, style: TextStyle(color: isUser ? Colors.white : Colors.black87)),
                ],
              )
            else if (isUser)
              Text(msg.text, style: const TextStyle(color: Colors.white, fontSize: 15))
            else
              MarkdownBody(
                data: msg.text,
                selectable: false,
                styleSheet: MarkdownStyleSheet(
                  p: TextStyle(fontSize: 15, color: msg.isError ? Colors.red : Colors.black87, height: 1.5),
                  h1: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  h2: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                  strong: const TextStyle(fontWeight: FontWeight.bold),
                  listBullet: const TextStyle(fontSize: 15),
                ),
              ),

            // 操作区：播放语音 +
            if (!msg.isUser && !msg.isError) ...[
              const SizedBox(height: 8),
              Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // 播放语音
                  if (msg.audioUrl != null)
                    InkWell(
                      onTap: () => _playAudio(msg.audioUrl),
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: Colors.teal.withOpacity(0.1),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: const Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Icon(Icons.volume_up, size: 16, color: Colors.teal),
                            SizedBox(width: 3),
                            Text("播放语音", style: TextStyle(color: Colors.teal, fontSize: 11)),
                          ],
                        ),
                      ),
                    ),
                  const Spacer(),
                  // 反馈按钮
                  GestureDetector(
                    onTap: () => _toggleFeedback(index, true),
                    child: Icon(
                      Icons.thumb_up_alt_outlined,
                      size: 17,
                      color: msg.feedback == 1 ? Colors.teal : Colors.grey,
                    ),
                  ),
                  const SizedBox(width: 12),
                  GestureDetector(
                    onTap: () => _toggleFeedback(index, false),
                    child: Icon(
                      Icons.thumb_down_alt_outlined,
                      size: 17,
                      color: msg.feedback == -1 ? Colors.red.shade400 : Colors.grey,
                    ),
                  ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}

// ==============================================================================
// 数据模型
// ==============================================================================
class ChatMessage {
  final String text;
  final bool isUser;
  final String? audioUrl;
  final bool isError;
  final bool isVoice;
  int feedback; // 0=无, 1=👍, -1=👎
  String? userId;
  String? sessionId;

  ChatMessage({
    required this.text,
    required this.isUser,
    this.audioUrl,
    this.isError = false,
    this.isVoice = false,
    this.feedback = 0,
    this.userId,
    this.sessionId,
  });
}
