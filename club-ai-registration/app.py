import gradio as gr
import db
import service

db.init_db()


def on_register(name: str, text: str):
    msg = service.register_activity(name, text)
    return msg, service.get_quota_rows()


def on_refresh():
    return service.get_quota_rows()


def on_cancel(reg_id: str):
    msg = service.cancel_registration(reg_id)
    return msg, service.get_quota_rows()


with gr.Blocks(title="AI 社團活動報名系統") as demo:
    gr.Markdown("# AI 社團活動報名系統")
    gr.Markdown("使用說明：輸入姓名與一句話報名內容送出；可至「各社團名額」查看剩餘名額，或用報名編號取消報名。")

    with gr.Tab("報名"):
        name_in = gr.Textbox(label="姓名", placeholder="例如：王小明")
        text_in = gr.Textbox(label="報名內容", placeholder="例如：我想報名吉他社，我們 2 個人")
        reg_btn = gr.Button("送出報名")
        reg_out = gr.Textbox(label="報名結果", interactive=False)

    with gr.Tab("各社團名額"):
        refresh_btn = gr.Button("重新整理名額")
        quota_table = gr.Dataframe(
            headers=["社團", "已報名人數", "剩餘名額"],
            value=service.get_quota_rows(),
            interactive=False,
        )

    with gr.Tab("取消報名"):
        cancel_id_in = gr.Textbox(label="報名編號", placeholder="例如：1")
        cancel_btn = gr.Button("取消報名")
        cancel_out = gr.Textbox(label="取消結果", interactive=False)

    reg_btn.click(on_register, inputs=[name_in, text_in], outputs=[reg_out, quota_table])
    refresh_btn.click(on_refresh, outputs=[quota_table])
    cancel_btn.click(on_cancel, inputs=[cancel_id_in], outputs=[cancel_out, quota_table])

if __name__ == "__main__":
    demo.launch()