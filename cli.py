import socket
import json
import time

def start_client():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('127.0.0.1', 5239))

    # 1. 发送普通字符串
    print("发送普通文本...")
    client_socket.sendall("Hello TCP!".encode('utf-8'))
    time.sleep(1)

    # 2. 发送结构化数据 (JSON 字符串)
    # 虽然是 JSON，但在 TCP 看来依然是二进制字节
    print("发送 JSON 数据...")
    msg = {"type": "command", "content": "shutdown", "value": 10}
    client_socket.sendall(json.dumps(msg).encode('utf-8'))
    time.sleep(1)

    # 3. 演示“粘包”：快速发送多条短消息
    # 接收端可能会一次性收到 "Msg1Msg2Msg3"
    print("演示粘包发送...")
    client_socket.sendall(b"Msg1")
    client_socket.sendall(b"Msg2")
    client_socket.sendall(b"Msg3")

    time.sleep(1)
    client_socket.close()

if __name__ == "__main__":
    start_client()