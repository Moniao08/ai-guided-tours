"""
测试基于文本字符匹配的嘴型同步功能
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_simple_lip_sync():
    """测试简单嘴型同步方案"""

    print("=" * 60)
    print("测试：基于文本字符匹配的嘴型同步方案")
    print("=" * 60)
    print()

    # 测试1：中文文本
    print("📝 测试1：中文文本 - '你好世界'")
    print("-" * 60)
    response = requests.post(
        f"{BASE_URL}/api/v1/digital-human/voice-interaction",
        headers={"Content-Type": "application/json"},
        json={
            "text": "你好世界",
            "enableMouthSync": True
        }
    )

    if response.status_code == 200:
        data = response.json()
        print(f"✅ 成功")
        print(f"   音频URL: {data['audioUrl']}")
        print(f"   时长: {data['duration']}秒")
        print(f"   嘴型帧数: {len(data['mouthSyncData'])}")

        # 显示前5帧
        print(f"   前5帧数据:")
        for frame in data['mouthSyncData'][:5]:
            print(f"     时间: {frame['timestamp']}s, 开口度: {frame['mouthOpen']}")
    else:
        print(f"❌ 失败: {response.text}")

    print()

    # 测试2：包含元音的文本
    print("📝 测试2：包含元音 - '啊哦呃咦呜'")
    print("-" * 60)
    response = requests.post(
        f"{BASE_URL}/api/v1/digital-human/voice-interaction",
        headers={"Content-Type": "application/json"},
        json={
            "text": "啊哦呃咦呜",
            "enableMouthSync": True
        }
    )

    if response.status_code == 200:
        data = response.json()
        print(f"✅ 成功")
        print(f"   嘴型帧数: {len(data['mouthSyncData'])}")

        # 统计不同开口度的帧数
        open_count = sum(1 for f in data['mouthSyncData'] if f['mouthOpen'] >= 0.7)
        medium_count = sum(1 for f in data['mouthSyncData'] if 0.3 <= f['mouthOpen'] < 0.7)
        close_count = sum(1 for f in data['mouthSyncData'] if f['mouthOpen'] < 0.3)

        print(f"   大开口(≥0.7): {open_count}帧")
        print(f"   中开口(0.3-0.7): {medium_count}帧")
        print(f"   小开口(<0.3): {close_count}帧")
    else:
        print(f"❌ 失败: {response.text}")

    print()

    # 测试3：禁用嘴型同步
    print("📝 测试3：禁用嘴型同步")
    print("-" * 60)
    response = requests.post(
        f"{BASE_URL}/api/v1/digital-human/voice-interaction",
        headers={"Content-Type": "application/json"},
        json={
            "text": "测试音频",
            "enableMouthSync": False
        }
    )

    if response.status_code == 200:
        data = response.json()
        print(f"✅ 成功")
        print(f"   嘴型数据: {data['mouthSyncData']}")
    else:
        print(f"❌ 失败: {response.text}")

    print()

    # 测试4：健康检查
    print("📝 测试4：健康检查")
    print("-" * 60)
    response = requests.get(f"{BASE_URL}/api/v1/digital-human/health")

    if response.status_code == 200:
        data = response.json()
        print(f"✅ 服务状态: {data['status']}")
        print(f"   嘴型同步方案: {data['services']['lip_sync']}")
    else:
        print(f"❌ 失败: {response.text}")

    print()
    print("=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    test_simple_lip_sync()