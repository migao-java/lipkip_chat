import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
import json
import time

# --- Configuration ---
SERVER_PORT = 9999
BUFFER_SIZE = 1024
ENCODING = 'utf-8'

# --- Client Code ---
class ChatClient:
    def __init__(self, server_ip, username):
        self.server_ip = server_ip
        self.username = username
        self.client_socket = None
        self.running = False

    def connect(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.server_ip, SERVER_PORT))
            self.running = True
            
            # Send username
            auth_msg = json.dumps({'type': 'connect', 'username': self.username})
            self.client_socket.sendall(auth_msg.encode(ENCODING))
            return True
        except Exception as e:
            print(f"[!] 连接失败: {e}")
            return False

    def send_message(self, content):
        if not self.running:
            return
        try:
            msg = json.dumps({'type': 'message', 'content': content})
            self.client_socket.sendall(msg.encode(ENCODING))
        except Exception as e:
            print(f"[!] 发送失败: {e}")

    def disconnect(self):
        if self.running:
            try:
                msg = json.dumps({'type': 'disconnect'})
                self.client_socket.sendall(msg.encode(ENCODING))
            except:
                pass
            self.running = False
            if self.client_socket:
                self.client_socket.close()

    def receive_messages(self, callback):
        """Runs in a thread to receive messages and calls callback with data"""
        while self.running:
            try:
                data = self.client_socket.recv(BUFFER_SIZE)
                if not data:
                    break
                message = json.loads(data.decode(ENCODING))
                callback(message)
            except (ConnectionResetError, json.JSONDecodeError):
                break
            except OSError:
                break
        self.running = False

# --- GUI (Client Interface) ---
class ClientGUI:
    def __init__(self, root, client):
        self.root = root
        self.client = client
        self.root.title(f"Lipkip Chat - {client.username}")
        self.root.geometry("600x500")
        
        # Chat Display Area
        self.chat_area = scrolledtext.ScrolledText(root, state='disabled', wrap=tk.WORD)
        self.chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Input Area Frame
        input_frame = tk.Frame(root)
        input_frame.pack(padx=10, pady=5, fill=tk.X)
        
        self.msg_entry = tk.Entry(input_frame)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.msg_entry.bind("<Return>", self.send_message)
        
        send_btn = tk.Button(input_frame, text="发送", command=self.send_message)
        send_btn.pack(side=tk.RIGHT, padx=5)
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def append_message(self, msg):
        self.chat_area.config(state='normal')
        timestamp = time.strftime("%H:%M:%S")
        
        if msg['type'] == 'system':
            self.chat_area.insert(tk.END, f"[SYSTEM {timestamp}] {msg['content']}\n", "system")
            self.chat_area.tag_config("system", foreground="gray")
        elif msg['type'] == 'message':
            self.chat_area.insert(tk.END, f"[{msg['username']} {timestamp}] {msg['content']}\n", "user")
            self.chat_area.tag_config("user", foreground="blue")
            
        self.chat_area.see(tk.END)
        self.chat_area.config(state='disabled')

    def send_message(self, event=None):
        content = self.msg_entry.get().strip()
        if content:
            self.client.send_message(content)
            self.msg_entry.delete(0, tk.END)

    def on_closing(self):
        if messagebox.askokcancel("退出", "您想断开连接吗？"):
            self.client.disconnect()
            self.root.destroy()

def main():
    """客户端主程序"""
    print("=" * 50)
    print("=== Lipkip Chat 客户端 ===")
    print("=" * 50)
    print()
    print("使用说明：")
    print("1. 如果服务器在同一台电脑，输入: 127.0.0.1")
    print("2. 如果服务器在其他电脑，输入该电脑的IP地址")
    print("3. 输入您想显示的用户名")
    print()
    
    # 获取服务器IP和用户名
    print("请输入服务器IP地址：")
    server_ip = input("服务器IP (例如, 127.0.0.1): ").strip()
    
    # 如果用户直接按回车，使用默认值
    if not server_ip:
        print("→ 使用默认值: 127.0.0.1")
        server_ip = "127.0.0.1"
    
    print(f"\n您输入的服务器IP: {server_ip}")
    print()
    
    print("请输入您的用户名：")
    username = input("用户名: ").strip()
    if not username:
        print("→ 使用默认值: 用户")
        username = "用户"
    
    print(f"\n您的用户名: {username}")
    print()
    print(f"正在连接到服务器 {server_ip}...")
    
    # 连接服务器
    client = ChatClient(server_ip, username)
    if client.connect():
        print(f"✓ 成功连接到服务器 {server_ip}")
        print("正在启动聊天界面...")
        
        # 创建GUI
        root = tk.Tk()
        app = ClientGUI(root, client)
        
        # 启动接收线程
        receive_thread = threading.Thread(target=client.receive_messages, args=(app.append_message,))
        receive_thread.daemon = True
        receive_thread.start()
        
        # 运行GUI
        root.mainloop()
        
        # GUI关闭后，确保断开连接
        client.disconnect()
        print("已断开连接")
    else:
        print("✗ 无法连接到服务器")
        print()
        print("可能的原因：")
        print("1. 服务器IP地址错误")
        print("2. 服务器程序未启动")
        print("3. 网络连接有问题")
        print("4. 防火墙阻止了连接")
        print()
        print("请检查服务器状态后重试！")

if __name__ == "__main__":
    main()