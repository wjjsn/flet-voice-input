import asyncio

import flet as ft


async def main(page: ft.Page):
    page.title = "Flet text example"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    async def on_submit(e):
        text_display.value = f"已接收提交: {text_input.value}"
        await text_input.focus()

    text_input = ft.TextField(
        label="输入文本", width=300, autofocus=True, on_submit=on_submit
    )
    text_display = ft.Text("", size=20)
    first_text_input = ft.TextField(label="IP address", width=200)
    second_text_input = ft.TextField(label="Port", width=70)
    scroll_container = ft.Container(
        content=ft.Column([], scroll=ft.ScrollMode.AUTO),
        width=400,
        height=200,
        border=ft.Border.all(1),
    )

    def add_display_content(content):
        new_text = ft.Text(content)
        scroll_container.content.controls.insert(0, new_text)

    async def btn_click(e):
        text_input.value = ""
        text_display.value = "按钮被点击了"
        add_display_content("按钮被点击了")

    async def on_change(e):
        add_display_content(text_input.value)

    async def update_display(e):
        add_display_content(second_text_input.value)

    text_input.on_change = on_change
    second_text_input.on_change = update_display

    custom_button = ft.Button("+", on_click=btn_click,width=50)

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


ft.run(main)
