import asyncio

import flet as ft
import socket
import time, re
import asyncio
import json
import difflib

count = 0


async def main(page: ft.Page):
    page.title = "vioce input"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    def add_display_content(content):
        new_text = ft.Text(content)
        scroll_container.content.controls.insert(0, new_text)

    async def trig_dump_send():
        lasttime_content = ""
        tail_space_count = 0
        while True:
            current_content = text_input.value

            if current_content != lasttime_content:
                # 计算阈值：基于旧内容长度
                # 例如：旧内容长度140，threshold=125，表示只关心位置125之后的差异
                # 位置125之前的内容用新内容覆盖
                threshold = len(lasttime_content) - 15

                print(
                    f"当前长度: {len(current_content)}, 旧内容长度: {len(lasttime_content)}, "
                    f"阈值(显示位置>{threshold}的差异): {threshold}"
                )

                # 使用SequenceMatcher比较旧内容和新内容的差异
                matcher = difflib.SequenceMatcher(
                    None, lasttime_content, current_content
                )

                diff_need_handle = []
                diff_need_skip = []
                for diff_index, (tag, i1, i2, j1, j2) in enumerate(
                    matcher.get_opcodes()
                ):
                    if tag == "equal":
                        continue
                    elif tag in ("replace", "delete", "insert"):
                        if i1 >= threshold:
                            diff_need_handle.append((diff_index, tag, i1, i2, j1, j2))
                        else:
                            diff_need_skip.append((diff_index, tag, i1, i2, j1, j2))

                diff_length = len(diff_need_handle) + len(diff_need_skip)
                print(
                    f"总差异数: {diff_length}, 需要处理的差异数: {len(diff_need_handle)}, 跳过的差异数: {len(diff_need_skip)}"
                )
                if diff_need_handle:
                    start_pos = min(i1 for _, _, i1, _, _, _ in diff_need_handle)
                    # 删除从 start_pos 到旧内容结尾的所有字符
                    back_spaces = len(lasttime_content) - start_pos
                    # 从 start_pos 开始插入新的后缀内容
                    insert_text = current_content[start_pos:]
                    print(
                        f"摘要: 从位置 {start_pos} 删除到尾部 ({back_spaces} 个字符), 插入: '{insert_text}'"
                    )

                    # 发送给服务器
                    if back_spaces > 0 or insert_text:
                        space_count = (
                            len(insert_text)
                            - len(insert_text.lstrip(" "))
                            + tail_space_count
                        )
                        tail_space_count = 0

                        payload = {"bs": back_spaces, "id": insert_text.lstrip(' '), "space_count": space_count}
                        await send_payload(payload)

                        tail_space_count += len(insert_text) - len(
                            insert_text.rstrip(" ")
                        )

                    print("    需要处理的差异:")
                    for diff_index, tag, i1, i2, j1, j2 in diff_need_handle:
                        old_content = lasttime_content[i1:i2] if i1 < i2 else ""
                        new_content = current_content[j1:j2] if j1 < j2 else ""
                        print(
                            f"       差异 {diff_index}: {tag}, 旧内容[{i1}:{i2}]: '{old_content}', 新内容[{j1}:{j2}]: '{new_content}'"
                        )
                if diff_need_skip:
                    print("    跳过的差异:")
                    for diff_index, tag, i1, i2, j1, j2 in diff_need_skip:
                        old_content = lasttime_content[i1:i2] if i1 < i2 else ""
                        new_content = current_content[j1:j2] if j1 < j2 else ""
                        print(
                            f"       差异 {diff_index}: {tag}, 旧内容[{i1}:{i2}]: '{old_content}', 新内容[{j1}:{j2}]: '{new_content}'"
                        )

                lasttime_content = current_content

                print("-" * 30)

            await asyncio.sleep(1)

    async def on_submit(e):
        text_display.value = f"已接收提交: {text_input.value}"
        add_display_content(text_input.value)
        text_input.value = ""
        await text_input.focus()

    def add_time_count():
        global count
        count = 1

    text_input = ft.TextField(
        label="输入文本",
        width=300,
        autofocus=True,
        on_submit=on_submit,
        on_change=add_time_count,
    )
    text_display = ft.Text("", size=20)
    first_text_input = ft.TextField(label="IP address", width=200)
    second_text_input = ft.TextField(label="Port", width=70)
    scroll_container = ft.Container(
        content=ft.Column([], scroll=ft.ScrollMode.AUTO),
        width=350,
        height=200,
        border=ft.Border.all(1),
    )

    async def btn_click(e):
        text_input.value = ""
        text_display.value = "按钮被点击了"
        add_display_content("按钮被点击了")

    custom_button = ft.Button(
        content=ft.Container(content=ft.Text("+", size=20, weight="bold")),
        on_click=btn_click,
        width=50,
        height=50,  # 建议宽高一致，做成正方形按钮
        style=ft.ButtonStyle(padding=0),  # 移除默认内边距
    )

    asyncio.create_task(trig_dump_send())

    page.add(
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                first_text_input,
                second_text_input,
                custom_button,
            ],
        ),
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        text_input,
                        text_display,
                    ],
                )
            ],
        ),
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                scroll_container,
            ],
        ),
    )


SERVER_ADDR = ('192.168.1.123', 5239)
client_socket = None


def connect_server():
    global client_socket
    try:
        if client_socket is not None:
            client_socket.close()
    except Exception:
        pass
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.settimeout(5)
    client_socket.connect(SERVER_ADDR)
    client_socket.settimeout(None)
    print(f"已连接服务器 {SERVER_ADDR}")


def ensure_connection():
    global client_socket
    if client_socket is None:
        connect_server()
        return
    try:
        client_socket.send(b"")
    except (BrokenPipeError, ConnectionResetError, OSError):
        print("连接不可用，正在重连...")
        connect_server()


async def send_payload(payload):
    global client_socket
    for attempt in range(2):
        try:
            ensure_connection()
            client_socket.sendall(json.dumps(payload).encode("utf-8"))
            return
        except (BrokenPipeError, ConnectionResetError, OSError) as e:
            print(f"发送失败({e})，重试中...")
            try:
                if client_socket is not None:
                    client_socket.close()
            except Exception:
                pass
            client_socket = None
            await asyncio.sleep(0.5)
    print(f"最终发送失败: {payload}")


connect_server()

ft.run(main)
