import socket
import threading
import json

# --- Configuration ---
SERVER_HOST = '0.0.0.0'  # Listen on all available network interfaces
SERVER_PORT = 9999
BUFFER_SIZE = 1024
ENCODING = 'utf-8'

# --- Server Code ---
class ChatServer:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}  # {client_socket: username}
        self.running = False

    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.running = True
            print(f"[*] 服务器监听中: {self.host}:{self.port}")
            
            # Start accepting connections in a separate thread
            accept_thread = threading.Thread(target=self._accept_connections)
            accept_thread.daemon = True
            accept_thread.start()
            return True
        except Exception as e:
            print(f"[!] 服务器启动失败: {e}")
            return False

    def _accept_connections(self):
        while self.running:
            try:
                client_socket, addr = self.server_socket.accept()
                print(f"[+] 新连接来自 {addr}")
                
                # Handle client authentication
                threading.Thread(target=self._handle_client, args=(client_socket,)).start()
            except OSError:
                break  # Socket closed

    def _handle_client(self, client_socket):
        try:
            # Receive username
            data = client_socket.recv(BUFFER_SIZE).decode(ENCODING)
            if not data:
                client_socket.close()
                return
            
            message = json.loads(data)
            if message['type'] != 'connect':
                client_socket.close()
                return
                
            username = message['username']
            self.clients[client_socket] = username
            self.broadcast_system_message(f"{username} 加入了聊天室。")
            
            # Listen for messages
            while self.running:
                try:
                    data = client_socket.recv(BUFFER_SIZE)
                    if not data:
                        break
                    
                    msg = json.loads(data.decode(ENCODING))
                    if msg['type'] == 'message':
                        self.broadcast_message(username, msg['content'])
                    elif msg['type'] == 'disconnect':
                        break
                except (ConnectionResetError, json.JSONDecodeError):
                    break
        
        except Exception as e:
            print(f"[!] 客户端错误: {e}")
        finally:
            self.remove_client(client_socket)

    def remove_client(self, client_socket):
        if client_socket in self.clients:
            username = self.clients[client_socket]
            del self.clients[client_socket]
            client_socket.close()
            self.broadcast_system_message(f"{username} 离开了聊天室。")
            print(f"[-] 移除了 {username}")

    def broadcast_message(self, username, content):
        msg = json.dumps({'type': 'message', 'username': username, 'content': content})
        self._send_to_all(msg)

    def broadcast_system_message(self, content):
        msg = json.dumps({'type': 'system', 'content': content})
        self._send_to_all(msg)

    def _send_to_all(self, msg_json):
        disconnected = []
        for sock in self.clients:
            try:
                sock.sendall(msg_json.encode(ENCODING))
            except:
                disconnected.append(sock)
        
        for sock in disconnected:
            self.remove_client(sock)

    def stop(self):
        self.running = False
        for sock in list(self.clients.keys()):
            self.remove_client(sock)
        if self.server_socket:
            self.server_socket.close()

def main():
    """启动聊天服务器"""
    print("=== Lipkip Chat 服务器 ===")
    print(f"服务器将监听 {SERVER_HOST}:{SERVER_PORT}")
    
    server = ChatServer(SERVER_HOST, SERVER_PORT)
    if server.start():
        print("服务器启动成功！")
        print("按 Ctrl+C 停止服务器")
        
        # 保持主线程运行
        try:
            while True:
                threading.Event().wait(1)
        except KeyboardInterrupt:
            print("\n正在停止服务器...")
            server.stop()
            print("服务器已停止")
    else:
        print("服务器启动失败")

if __name__ == "__main__":
    main()