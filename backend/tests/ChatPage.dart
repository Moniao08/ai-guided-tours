import 'package:flutter/material.dart';
// 导入你的聊天输入组件、消息列表组件等
// import 'components/chat_input.dart';
// import 'components/message_list.dart';

class ChatPage extends StatelessWidget {
  final String backendUrl;

  const ChatPage({Key? key, required this.backendUrl}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("智能导览助手"),
        backgroundColor: Colors.teal,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: Column(
        children: [
          // 1. 消息列表区域 (占满剩余空间)
          Expanded(
            child: Container(
              color: Colors.grey[100],
              child: const Center(
                child: Text("聊天记录将显示在这里\n(需集成消息列表组件)"),
              ),
            ),
          ),
          
          // 2. 底部输入框区域
          Container(
            padding: const EdgeInsets.all(8.0),
            color: Colors.white,
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    decoration: InputDecoration(
                      hintText: "输入文字或点击麦克风...",
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(20),
                      ),
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                IconButton(
                  icon: const Icon(Icons.send, color: Colors.teal),
                  onPressed: () {
                    // 发送消息逻辑
                  },
                ),
              ],
            ),
          )
        ],
      ),
    );
  }
}