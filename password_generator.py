# -*- coding: utf-8 -*-
"""
密码生成器
现代化密码生成和管理工具
"""

import customtkinter as ctk
from tkinter import messagebox
import string
import random
import json
import os
import sys
import base64
import hashlib
from datetime import datetime

# 设置主题
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def get_key():
    """生成加密密钥"""
    unique_id = f"{os.getlogin()}@PasswordGenerator"
    return hashlib.sha256(unique_id.encode()).digest()

def encrypt_data(data: str) -> str:
    """加密数据"""
    key = get_key()
    data_bytes = data.encode('utf-8')
    # XOR 加密
    encrypted = bytes([data_bytes[i] ^ key[i % len(key)] for i in range(len(data_bytes))])
    return base64.b64encode(encrypted).decode('utf-8')


def decrypt_data(encrypted_str: str) -> str:
    """解密数据"""
    key = get_key()
    encrypted = base64.b64decode(encrypted_str.encode('utf-8'))
    # XOR 解密
    decrypted = bytes([encrypted[i] ^ key[i % len(key)] for i in range(len(encrypted))])
    return decrypted.decode('utf-8')


class ModernPasswordGenerator(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 窗口配置
        self.title("密码生成器")
        self.geometry("520x720")
        self.resizable(False, False)

        # 设置窗口背景色
        self.configure(fg_color="#0f0f1a")

        # 数据文件 - 使用 exe 所在目录
        if getattr(sys, 'frozen', False):
            # 打包后的 exe
            app_dir = os.path.dirname(sys.executable)
        else:
            # 开发环境
            app_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_file = os.path.join(app_dir, "passwords.json")
        self.saved_passwords = self.load_passwords()

        # 当前视图
        self.current_view = "generate"

        # 创建界面
        self.create_ui()

    def create_ui(self):
        # 顶部导航
        self.create_navbar()

        # 主内容区
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # 默认显示生成页面
        self.show_generate_view()

    def create_navbar(self):
        nav = ctk.CTkFrame(self, fg_color="#1a1a2e", height=60, corner_radius=0)
        nav.pack(fill="x", pady=(0, 20))
        nav.pack_propagate(False)

        # 标题
        ctk.CTkLabel(
            nav, text="密码生成器",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#ffffff"
        ).pack(side="left", padx=20)

        # 导航按钮容器
        btn_frame = ctk.CTkFrame(nav, fg_color="transparent")
        btn_frame.pack(side="right", padx=20)

        self.nav_generate_btn = ctk.CTkButton(
            btn_frame, text="生成密码", width=90, height=35,
            font=ctk.CTkFont(size=13),
            fg_color="#6c5ce7", hover_color="#5b4cdb",
            corner_radius=8,
            command=self.show_generate_view
        )
        self.nav_generate_btn.pack(side="left", padx=5)

        self.nav_saved_btn = ctk.CTkButton(
            btn_frame, text="已保存", width=90, height=35,
            font=ctk.CTkFont(size=13),
            fg_color="transparent", hover_color="#2d2d44",
            border_width=1, border_color="#3d3d5c",
            corner_radius=8,
            command=self.show_saved_view
        )
        self.nav_saved_btn.pack(side="left", padx=5)

    def update_nav_style(self, active):
        if active == "generate":
            self.nav_generate_btn.configure(fg_color="#6c5ce7", border_width=0)
            self.nav_saved_btn.configure(fg_color="transparent", border_width=1)
        else:
            self.nav_generate_btn.configure(fg_color="transparent", border_width=1, border_color="#3d3d5c")
            self.nav_saved_btn.configure(fg_color="#6c5ce7", border_width=0)

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_generate_view(self):
        self.current_view = "generate"
        self.update_nav_style("generate")
        self.clear_content()

        # 主卡片
        card = ctk.CTkFrame(self.content_frame, fg_color="#1a1a2e", corner_radius=16)
        card.pack(fill="both", expand=True)

        # 账号输入
        account_label_frame = ctk.CTkFrame(card, fg_color="transparent")
        account_label_frame.pack(fill="x", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            account_label_frame, text="账号名称",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#a0a0b0"
        ).pack(side="left")

        ctk.CTkButton(
            account_label_frame, text="随机",
            width=50, height=24,
            font=ctk.CTkFont(size=11),
            fg_color="#00b894", hover_color="#00a885",
            corner_radius=5,
            command=self.generate_random_account
        ).pack(side="right")

        self.account_entry = ctk.CTkEntry(
            card, height=45,
            placeholder_text="请输入账号名称...",
            font=ctk.CTkFont(size=14),
            fg_color="#252540", border_width=0,
            corner_radius=10
        )
        self.account_entry.pack(fill="x", padx=25)

        # 备注输入
        ctk.CTkLabel(
            card, text="备注（可选）",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#a0a0b0"
        ).pack(anchor="w", padx=25, pady=(15, 5))

        self.remark_entry = ctk.CTkEntry(
            card, height=45,
            placeholder_text="添加备注信息...",
            font=ctk.CTkFont(size=14),
            fg_color="#252540", border_width=0,
            corner_radius=10
        )
        self.remark_entry.pack(fill="x", padx=25)

        # 密码长度
        length_frame = ctk.CTkFrame(card, fg_color="transparent")
        length_frame.pack(fill="x", padx=25, pady=(20, 0))

        ctk.CTkLabel(
            length_frame, text="密码长度",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#a0a0b0"
        ).pack(side="left")

        self.length_value = ctk.CTkLabel(
            length_frame, text="16",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#6c5ce7"
        )
        self.length_value.pack(side="right")

        self.length_var = ctk.IntVar(value=16)
        self.length_slider = ctk.CTkSlider(
            card, from_=6, to=32,
            number_of_steps=26,
            variable=self.length_var,
            progress_color="#6c5ce7",
            button_color="#6c5ce7",
            button_hover_color="#5b4cdb",
            fg_color="#252540",
            command=self.on_length_change
        )
        self.length_slider.pack(fill="x", padx=25, pady=(8, 0))

        # 字符选项
        ctk.CTkLabel(
            card, text="字符类型",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#a0a0b0"
        ).pack(anchor="w", padx=25, pady=(20, 10))

        options_frame = ctk.CTkFrame(card, fg_color="transparent")
        options_frame.pack(fill="x", padx=25)

        self.lowercase_var = ctk.BooleanVar(value=True)
        self.uppercase_var = ctk.BooleanVar(value=True)
        self.digits_var = ctk.BooleanVar(value=True)
        self.special_var = ctk.BooleanVar(value=True)

        options = [
            ("小写", self.lowercase_var),
            ("大写", self.uppercase_var),
            ("数字", self.digits_var),
            ("符号", self.special_var)
        ]

        for text, var in options:
            cb = ctk.CTkCheckBox(
                options_frame, text=text, variable=var,
                font=ctk.CTkFont(size=13),
                fg_color="#6c5ce7", hover_color="#5b4cdb",
                border_color="#3d3d5c",
                corner_radius=5, border_width=2
            )
            cb.pack(side="left", expand=True)

        # 生成按钮
        self.generate_btn = ctk.CTkButton(
            card, text="生成密码",
            height=50,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#6c5ce7", hover_color="#5b4cdb",
            corner_radius=12,
            command=self.generate_password
        )
        self.generate_btn.pack(fill="x", padx=25, pady=(25, 0))

        # 密码显示区域
        result_frame = ctk.CTkFrame(card, fg_color="#252540", corner_radius=12)
        result_frame.pack(fill="x", padx=25, pady=(20, 0))

        self.password_display = ctk.CTkEntry(
            result_frame, height=50,
            font=ctk.CTkFont(size=16, family="Consolas"),
            fg_color="transparent", border_width=0,
            justify="center",
            placeholder_text="点击生成或手动输入密码..."
        )
        self.password_display.pack(side="left", fill="x", expand=True, padx=(15, 0))

        copy_btn = ctk.CTkButton(
            result_frame, text="复制", width=70, height=36,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#00b894", hover_color="#00a885",
            corner_radius=8,
            command=self.copy_password
        )
        copy_btn.pack(side="right", padx=10, pady=7)

        # 密码强度
        strength_frame = ctk.CTkFrame(card, fg_color="transparent")
        strength_frame.pack(fill="x", padx=25, pady=(15, 0))

        ctk.CTkLabel(
            strength_frame, text="密码强度",
            font=ctk.CTkFont(size=12),
            text_color="#a0a0b0"
        ).pack(side="left")

        self.strength_label = ctk.CTkLabel(
            strength_frame, text="",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.strength_label.pack(side="right")

        self.strength_bar = ctk.CTkProgressBar(
            card, height=6,
            fg_color="#252540",
            progress_color="#6c5ce7",
            corner_radius=3
        )
        self.strength_bar.pack(fill="x", padx=25, pady=(5, 0))
        self.strength_bar.set(0)

        # 保存按钮
        save_btn = ctk.CTkButton(
            card, text="保存密码",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="transparent",
            border_width=2, border_color="#6c5ce7",
            hover_color="#252540",
            corner_radius=10,
            command=self.save_password
        )
        save_btn.pack(fill="x", padx=25, pady=(20, 25))

    def show_saved_view(self):
        self.current_view = "saved"
        self.update_nav_style("saved")
        self.clear_content()

        # 搜索框
        search_frame = ctk.CTkFrame(self.content_frame, fg_color="#1a1a2e", corner_radius=12, height=50)
        search_frame.pack(fill="x", pady=(0, 15))
        search_frame.pack_propagate(False)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="搜索账号...",
            font=ctk.CTkFont(size=14),
            fg_color="transparent", border_width=0,
            height=50
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=15)
        self.search_entry.bind("<KeyRelease>", self.search_passwords)

        # 密码列表
        self.list_frame = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color="transparent",
            corner_radius=0
        )
        self.list_frame.pack(fill="both", expand=True)

        self.refresh_password_list()

    def refresh_password_list(self, filter_text=""):
        # 清空列表
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        self.saved_passwords = self.load_passwords()

        if not self.saved_passwords:
            ctk.CTkLabel(
                self.list_frame,
                text="暂无保存的密码",
                font=ctk.CTkFont(size=14),
                text_color="#666680"
            ).pack(pady=50)
            return

        for entry in self.saved_passwords:
            account = entry.get("account", "")
            remark = entry.get("remark", "")

            if filter_text:
                if filter_text.lower() not in account.lower() and filter_text.lower() not in remark.lower():
                    continue

            self.create_password_card(entry)

    def create_password_card(self, entry):
        card = ctk.CTkFrame(self.list_frame, fg_color="#1a1a2e", corner_radius=12, height=80)
        card.pack(fill="x", pady=5)
        card.pack_propagate(False)

        # 左侧信息
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=15, pady=12)

        ctk.CTkLabel(
            info_frame,
            text=entry.get("account", "未知"),
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ffffff",
            anchor="w"
        ).pack(anchor="w")

        sub_text = entry.get("remark", "") or entry.get("date", "")[:10]
        ctk.CTkLabel(
            info_frame,
            text=sub_text,
            font=ctk.CTkFont(size=11),
            text_color="#666680",
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

        # 右侧按钮
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(side="right", padx=10)

        ctk.CTkButton(
            btn_frame, text="复制", width=60, height=32,
            font=ctk.CTkFont(size=12),
            fg_color="#6c5ce7", hover_color="#5b4cdb",
            corner_radius=6,
            command=lambda p=entry.get("password", ""): self.copy_to_clipboard(p)
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            btn_frame, text="删除", width=50, height=32,
            font=ctk.CTkFont(size=12),
            fg_color="#e74c3c", hover_color="#c0392b",
            corner_radius=6,
            command=lambda e=entry: self.delete_password(e)
        ).pack(side="left", padx=3)

    def on_length_change(self, value):
        self.length_value.configure(text=str(int(value)))

    def generate_random_account(self):
        """生成随机账号"""
        prefix = random.choice(['user', 'account', 'test', 'admin', 'guest'])
        suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        account = f"{prefix}_{suffix}"
        self.account_entry.delete(0, "end")
        self.account_entry.insert(0, account)

    def generate_password(self):
        length = self.length_var.get()

        chars = ""
        if self.lowercase_var.get():
            chars += string.ascii_lowercase
        if self.uppercase_var.get():
            chars += string.ascii_uppercase
        if self.digits_var.get():
            chars += string.digits
        if self.special_var.get():
            chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"

        if not chars:
            messagebox.showwarning("警告", "请至少选择一种字符类型！")
            return

        password = ''.join(random.choice(chars) for _ in range(length))

        self.password_display.configure(state="normal")
        self.password_display.delete(0, "end")
        self.password_display.insert(0, password)

        self.update_strength(password)

    def update_strength(self, password):
        score = 0
        if len(password) >= 8: score += 0.2
        if len(password) >= 12: score += 0.1
        if len(password) >= 16: score += 0.1
        if any(c.islower() for c in password): score += 0.15
        if any(c.isupper() for c in password): score += 0.15
        if any(c.isdigit() for c in password): score += 0.15
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password): score += 0.15

        self.strength_bar.set(score)

        if score < 0.4:
            self.strength_label.configure(text="弱", text_color="#e74c3c")
            self.strength_bar.configure(progress_color="#e74c3c")
        elif score < 0.7:
            self.strength_label.configure(text="中等", text_color="#f39c12")
            self.strength_bar.configure(progress_color="#f39c12")
        else:
            self.strength_label.configure(text="强", text_color="#00b894")
            self.strength_bar.configure(progress_color="#00b894")

    def copy_password(self):
        password = self.password_display.get()
        if password:
            self.copy_to_clipboard(password)
        else:
            messagebox.showwarning("警告", "请先生成密码！")

    def copy_to_clipboard(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("成功", "已复制到剪贴板！")

    def save_password(self):
        account = self.account_entry.get().strip()
        password = self.password_display.get().strip()
        remark = self.remark_entry.get().strip()

        if not account:
            messagebox.showwarning("警告", "请输入账号名称！")
            return
        if not password:
            messagebox.showwarning("警告", "请输入或生成密码！")
            return

        entry = {
            "account": account,
            "password": password,
            "remark": remark,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.saved_passwords.append(entry)
        self.save_to_file()

        messagebox.showinfo("成功", f"账号 '{account}' 的密码已保存！")

        self.account_entry.delete(0, "end")
        self.remark_entry.delete(0, "end")

    def delete_password(self, entry):
        if messagebox.askyesno("确认", f"确定要删除账号 '{entry.get('account')}' 的密码吗？"):
            self.saved_passwords = [
                p for p in self.saved_passwords
                if not (p["account"] == entry["account"] and p.get("date") == entry.get("date"))
            ]
            self.save_to_file()
            self.refresh_password_list()

    def search_passwords(self, event=None):
        query = self.search_entry.get()
        self.refresh_password_list(query)

    def load_passwords(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    encrypted_str = f.read()
                if encrypted_str:
                    decrypted = decrypt_data(encrypted_str)
                    return json.loads(decrypted)
            except:
                return []
        return []

    def save_to_file(self):
        data = json.dumps(self.saved_passwords, ensure_ascii=False)
        encrypted_str = encrypt_data(data)
        with open(self.data_file, 'w', encoding='utf-8') as f:
            f.write(encrypted_str)


if __name__ == "__main__":
    app = ModernPasswordGenerator()
    app.mainloop()
