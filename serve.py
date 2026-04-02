import socket
import subprocess
import json
import queue
import threading


command_queue = queue.Queue()


def process_queue():
    print("[队列线程] 启动")
    while True:
        try:
            # print(f"[队列线程] 等待取命令, 当前队列长度: {command_queue.qsize()}")
            command = command_queue.get(timeout=5)
            print(f"[队列线程] 取出命令: {command}, 剩余: {command_queue.qsize()}")

            if command is None:
                print("[队列线程] 收到结束信号")
                break

            bs_count = command.get("bs", 0)
            insert_text = command.get("id", "")
            space_count= command.get("space_count", 0)

            if bs_count > 0:
                print(f"[队列线程] 执行退格: {bs_count}")
                result = subprocess.run(
                    f"sudo ydotool key Backspace --repeat {bs_count} --delay 50",
                    shell=True,
                    stderr=subprocess.DEVNULL,
                )
                if result.returncode != 0:
                    print("执行 ydotool 失败")
                else:
                    print(f"已退{bs_count}格")

            if space_count>0:
                print(f"[队列线程] 执行空格: {space_count}")
                result = subprocess.run(
                    f"sudo ydotool type \'{' '*space_count}\'",
                    shell=True,
                    stderr=subprocess.DEVNULL,
                )
                if result.returncode != 0:
                    print("执行 ydotool 失败")
                else:
                    print(f"已空{space_count}格")

            if insert_text:
                print(f"[队列线程] 执行粘贴: '{insert_text}'")
                print("[队列线程] 执行 wl-copy --primary")
                result1 = subprocess.run(
                    f"wl-copy {insert_text} --primary", shell=True, timeout=5
                )
                print(f"[队列线程] wl-copy --primary 完成, 返回: {result1.returncode}")
                print("[队列线程] 执行 wl-copy")
                result2 = subprocess.run(
                    f"wl-copy {insert_text}", shell=True, timeout=5
                )
                print(f"[队列线程] wl-copy 完成, 返回: {result2.returncode}")
                print("[队列线程] 执行 ydotool Shift+Insert")
                result = subprocess.run(
                    "sudo ydotool key Shift+Insert",
                    shell=True,
                    stderr=subprocess.DEVNULL,
                    timeout=10,
                )
                print(f"[队列线程] ydotool 完成, 返回: {result.returncode}")
                if result.returncode != 0:
                    print("执行 ydotool 失败")
                else:
                    print(f"已复制粘贴: {insert_text}")

            command_queue.task_done()
            print(f"[队列线程] 命令处理完成, 剩余: {command_queue.qsize()}")
        except queue.Empty:
            # print("[队列线程] 队列为空，等待中...")
            continue
        except subprocess.TimeoutExpired:
            print("[队列线程] 执行命令超时")
            continue
        except Exception as e:
            print(f"[队列线程] 异常: {e}")
            import traceback

            traceback.print_exc()


def start_forever_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # 允许立即重用端口，防止程序重启时报 "Address already in use"
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(("0.0.0.0", 5239))
    server_socket.listen(5)

    print("服务器运行中，按 Ctrl+C 停止...")

    worker_thread = threading.Thread(target=process_queue, daemon=True)
    worker_thread.start()

    try:
        while True:
            # 阻塞等待新连接
            conn, addr = server_socket.accept()
            print(f"\n[新连接] 来自: {addr}")

            try:
                while True:
                    data = conn.recv(4096)
                    if not data:
                        print(f"[断开] 客户端 {addr} 已离开")
                        break
                    try:
                        # 解析指令
                        command = json.loads(data.decode("utf-8"))
                        command_queue.put(command)
                        print(f"[入队] 命令已加入队列: {command}")
                    except Exception as e:
                        print(f"命令{data}\n解析错误: {e}")
            except ConnectionResetError:
                print(f"[异常] 客户端 {addr} 强制断开了连接")
            finally:
                conn.close()  # 释放当前连接，准备接受下一个
    except KeyboardInterrupt:
        print("\n服务器正在关闭...")
    finally:
        server_socket.close()


if __name__ == "__main__":
    start_forever_server()
