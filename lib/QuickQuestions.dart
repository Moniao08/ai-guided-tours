import 'package:flutter/material.dart';

/// 快捷提问组件 —— 横向滚动的预设问题气泡
class QuickQuestionsBar extends StatelessWidget {
  final void Function(String question) onQuestionTap;
  final List<String> questions;

  const QuickQuestionsBar({
    super.key,
    required this.onQuestionTap,
    this.questions = const [
      '九龙灌浴几点开门？',
      '门票多少钱？',
      '灵山梵宫是做什么的？',
      '灵山大佛怎么去？',
      '推荐游览路线',
      '灵山胜景的历史',
    ],
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: Row(
          children: questions.map((q) {
            return Padding(
              padding: const EdgeInsets.symmetric(horizontal: 5),
              child: ActionChip(
                avatar: const Icon(Icons.help_outline, size: 16, color: Colors.teal),
                label: Text(
                  q,
                  style: const TextStyle(fontSize: 13, color: Colors.teal),
                ),
                backgroundColor: Colors.white.withOpacity(0.85),
                side: const BorderSide(color: Color(0x33008080)),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(20),
                ),
                onPressed: () => onQuestionTap(q),
              ),
            );
          }).toList(),
        ),
      ),
    );
  }
}

/// 欢迎引导弹窗 —— 首次打开时显示
class WelcomeGuide extends StatelessWidget {
  final VoidCallback onDismiss;

  const WelcomeGuide({super.key, required this.onDismiss});

  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.symmetric(horizontal: 20),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.92),
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.15),
            blurRadius: 12,
            spreadRadius: 2,
          ),
        ],
      ),
      child: Stack(
        children: [
          Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  const Icon(Icons.waving_hand, color: Colors.orange, size: 22),
                  const SizedBox(width: 8),
                  const Text(
                    '您好，我是您的 AI 导览员',
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF333333),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),
              const Text(
                '您可以点击下方快捷问题，或长按麦克风按钮用语音向我提问。\n\n我可以回答：景区开放时间、门票价格、景点历史、交通指南、推荐路线等问题。',
                style: TextStyle(fontSize: 13, color: Color(0xFF666666), height: 1.5),
              ),
              const SizedBox(height: 12),
              Align(
                alignment: Alignment.centerRight,
                child: TextButton(
                  onPressed: onDismiss,
                  child: const Text('知道了', style: TextStyle(fontSize: 14)),
                ),
              ),
            ],
          ),
          Positioned(
            top: 0,
            right: 0,
            child: GestureDetector(
              onTap: onDismiss,
              child: const Icon(Icons.close, size: 18, color: Colors.grey),
            ),
          ),
        ],
      ),
    );
  }
}
