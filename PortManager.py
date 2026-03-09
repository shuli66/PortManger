import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import subprocess
import threading
import sys
import os

class PortManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("端口进程管理器 v1.0")
        self.root.geometry("1000x650")
        
        # 设置图标（如果有的话）
        try:
            if getattr(sys, 'frozen', False):
                application_path = sys._MEIPASS
            else:
                application_path = os.path.dirname(os.path.abspath(__file__))
        except:
            pass
        
        # 设置主题样式
        style = ttk.Style()
        style.theme_use('clam')
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 标题
        title_label = ttk.Label(main_frame, text="端口进程管理器", font=("微软雅黑", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # 搜索框
        search_frame = ttk.LabelFrame(main_frame, text="查询", padding="10")
        search_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(search_frame, text="端口号:", font=("微软雅黑", 10)).pack(side=tk.LEFT, padx=5)
        self.port_entry = ttk.Entry(search_frame, width=15, font=("微软雅黑", 10))
        self.port_entry.pack(side=tk.LEFT, padx=5)
        self.port_entry.bind('<Return>', lambda e: self.search_port())
        
        ttk.Button(search_frame, text="🔍 查询", command=self.search_port).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="🔄 刷新全部", command=self.refresh_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="📊 常用端口", command=self.show_common_ports).pack(side=tk.LEFT, padx=5)
        
        # 创建表格框架
        table_frame = ttk.Frame(main_frame)
        table_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # 创建表格
        columns = ("PID", "进程名", "端口", "协议", "状态", "本地地址", "远程地址", "CPU%", "内存(MB)")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=22)
        
        # 设置列标题
        self.tree.heading("PID", text="PID")
        self.tree.heading("进程名", text="进程名")
        self.tree.heading("端口", text="端口")
        self.tree.heading("协议", text="协议")
        self.tree.heading("状态", text="状态")
        self.tree.heading("本地地址", text="本地地址")
        self.tree.heading("远程地址", text="远程地址")
        self.tree.heading("CPU%", text="CPU%")
        self.tree.heading("内存(MB)", text="内存(MB)")
        
        # 设置列宽
        self.tree.column("PID", width=70)
        self.tree.column("进程名", width=140)
        self.tree.column("端口", width=70)
        self.tree.column("协议", width=60)
        self.tree.column("状态", width=100)
        self.tree.column("本地地址", width=140)
        self.tree.column("远程地址", width=140)
        self.tree.column("CPU%", width=70)
        self.tree.column("内存(MB)", width=90)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscroll=scrollbar_y.set, xscroll=scrollbar_x.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="❌ 结束进程", command=self.kill_selected, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="ℹ️ 进程详情", command=self.show_details, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📂 打开位置", command=self.open_location, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💪 强制结束", command=self.force_kill, width=15).pack(side=tk.LEFT, padx=5)
        
        # 状态栏
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        self.status_label = ttk.Label(status_frame, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.count_label = ttk.Label(status_frame, text="连接数: 0", relief=tk.SUNKEN)
        self.count_label.pack(side=tk.RIGHT, padx=(5, 0))
        
        # 配置网格权重
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 右键菜单
        self.context_menu = tk.Menu(self.tree, tearoff=0)
        self.context_menu.add_command(label="结束进程", command=self.kill_selected)
        self.context_menu.add_command(label="强制结束", command=self.force_kill)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="查看详情", command=self.show_details)
        self.context_menu.add_command(label="打开文件位置", command=self.open_location)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="刷新", command=self.refresh_all)
        
        self.tree.bind("<Button-3>", self.show_context_menu)
        
        # 初始加载
        self.refresh_all()
    
    def show_context_menu(self, event):
        """显示右键菜单"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def get_connections(self):
        """获取所有网络连接"""
        connections = []
        try:
            for conn in psutil.net_connections(kind='inet'):
                try:
                    if conn.pid:
                        process = psutil.Process(conn.pid)
                        try:
                            cpu_percent = process.cpu_percent(interval=0)
                        except:
                            cpu_percent = 0.0
                        
                        try:
                            mem_mb = process.memory_info().rss / 1024 / 1024
                        except:
                            mem_mb = 0.0
                        
                        connections.append({
                            'pid': conn.pid,
                            'name': process.name(),
                            'laddr': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "",
                            'raddr': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "",
                            'status': conn.status,
                            'type': 'TCP' if conn.type == 1 else 'UDP',
                            'port': conn.laddr.port if conn.laddr else 0,
                            'cpu': f"{cpu_percent:.1f}",
                            'mem': f"{mem_mb:.1f}"
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
        except PermissionError:
            self.root.after(0, lambda: messagebox.showwarning("权限不足", "部分连接信息需要管理员权限才能查看\n\n请右键选择'以管理员身份运行'"))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("错误", f"获取连接信息失败: {str(e)}\n\n建议以管理员身份运行"))
        return connections
    
    def refresh_all(self):
        """刷新所有连接"""
        self.status_label.config(text="正在加载...")
        self.tree.delete(*self.tree.get_children())
        
        def load():
            connections = self.get_connections()
            self.root.after(0, lambda: self.display_connections(connections))
        
        threading.Thread(target=load, daemon=True).start()
    
    def search_port(self):
        """搜索指定端口"""
        port_str = self.port_entry.get().strip()
        if not port_str:
            messagebox.showwarning("警告", "请输入端口号")
            return
        
        try:
            port = int(port_str)
        except ValueError:
            messagebox.showerror("错误", "端口号必须是数字")
            return
        
        self.status_label.config(text=f"正在搜索端口 {port}...")
        self.tree.delete(*self.tree.get_children())
        
        def search():
            connections = self.get_connections()
            filtered = [c for c in connections if c['port'] == port]
            self.root.after(0, lambda: self.display_connections(filtered, port))
        
        threading.Thread(target=search, daemon=True).start()
    
    def show_common_ports(self):
        """显示常用端口快捷选择"""
        common_ports = {
            "HTTP": 80,
            "HTTPS": 443,
            "MySQL": 3306,
            "PostgreSQL": 5432,
            "Redis": 6379,
            "MongoDB": 27017,
            "SSH": 22,
            "FTP": 21,
            "SMTP": 25,
            "DNS": 53,
            "New API": 3000,
            "React Dev": 3000,
            "Vue Dev": 8080,
            "Node.js": 3000
        }
        
        popup = tk.Toplevel(self.root)
        popup.title("常用端口")
        popup.geometry("300x400")
        popup.transient(self.root)
        
        ttk.Label(popup, text="选择常用端口", font=("微软雅黑", 12, "bold")).pack(pady=10)
        
        frame = ttk.Frame(popup)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for name, port in common_ports.items():
            btn = ttk.Button(frame, text=f"{name} ({port})", 
                           command=lambda p=port: self.quick_search(p, popup))
            btn.pack(fill=tk.X, pady=2)
    
    def quick_search(self, port, popup):
        """快速搜索端口"""
        popup.destroy()
        self.port_entry.delete(0, tk.END)
        self.port_entry.insert(0, str(port))
        self.search_port()
    
    def display_connections(self, connections, search_port=None):
        """显示连接信息"""
        for conn in connections:
            self.tree.insert("", tk.END, values=(
                conn['pid'],
                conn['name'],
                conn['port'],
                conn['type'],
                conn['status'],
                conn['laddr'],
                conn['raddr'],
                conn['cpu'],
                conn['mem']
            ))
        
        self.count_label.config(text=f"连接数: {len(connections)}")
        
        if search_port:
            self.status_label.config(text=f"找到 {len(connections)} 个使用端口 {search_port} 的进程")
        else:
            self.status_label.config(text=f"共 {len(connections)} 个网络连接")
    
    def kill_selected(self):
        """结束选中的进程"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要结束的进程")
            return
        
        item = self.tree.item(selected[0])
        pid = int(item['values'][0])
        name = item['values'][1]
        
        if messagebox.askyesno("确认", f"确定要结束进程 {name} (PID: {pid}) 吗？"):
            try:
                process = psutil.Process(pid)
                process.terminate()
                messagebox.showinfo("成功", f"进程 {name} (PID: {pid}) 已结束")
                self.refresh_all()
            except psutil.NoSuchProcess:
                messagebox.showerror("错误", "进程不存在")
            except psutil.AccessDenied:
                messagebox.showerror("错误", "权限不足，请以管理员身份运行")
            except Exception as e:
                messagebox.showerror("错误", f"结束进程失败: {str(e)}")
    
    def force_kill(self):
        """强制结束进程"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要结束的进程")
            return
        
        item = self.tree.item(selected[0])
        pid = int(item['values'][0])
        name = item['values'][1]
        
        if messagebox.askyesno("确认", f"确定要强制结束进程 {name} (PID: {pid}) 吗？\n\n警告：强制结束可能导致数据丢失！"):
            try:
                process = psutil.Process(pid)
                process.kill()
                messagebox.showinfo("成功", f"进程 {name} (PID: {pid}) 已强制结束")
                self.refresh_all()
            except psutil.NoSuchProcess:
                messagebox.showerror("错误", "进程不存在")
            except psutil.AccessDenied:
                messagebox.showerror("错误", "权限不足，请以管理员身份运行")
            except Exception as e:
                messagebox.showerror("错误", f"强制结束进程失败: {str(e)}")
    
    def open_location(self):
        """打开进程文件位置"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择一个进程")
            return
        
        item = self.tree.item(selected[0])
        pid = int(item['values'][0])
        
        try:
            process = psutil.Process(pid)
            exe_path = process.exe()
            folder = os.path.dirname(exe_path)
            os.startfile(folder)
        except psutil.NoSuchProcess:
            messagebox.showerror("错误", "进程不存在")
        except psutil.AccessDenied:
            messagebox.showerror("错误", "权限不足，无法访问进程路径")
        except Exception as e:
            messagebox.showerror("错误", f"打开文件位置失败: {str(e)}")
    
    def show_details(self):
        """显示进程详情"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择一个进程")
            return
        
        item = self.tree.item(selected[0])
        pid = int(item['values'][0])
        
        try:
            process = psutil.Process(pid)
            
            # 创建详情窗口
            detail_window = tk.Toplevel(self.root)
            detail_window.title(f"进程详情 - {process.name()}")
            detail_window.geometry("500x400")
            detail_window.transient(self.root)
            
            text = tk.Text(detail_window, wrap=tk.WORD, font=("Consolas", 10))
            text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            info = f"进程名称: {process.name()}\n"
            info += f"进程ID (PID): {pid}\n"
            info += f"状态: {process.status()}\n"
            info += f"CPU使用率: {process.cpu_percent()}%\n"
            info += f"内存使用: {process.memory_info().rss / 1024 / 1024:.2f} MB\n"
            info += f"线程数: {process.num_threads()}\n"
            
            try:
                info += f"可执行文件: {process.exe()}\n"
            except:
                info += f"可执行文件: 无法访问\n"
            
            try:
                info += f"工作目录: {process.cwd()}\n"
            except:
                info += f"工作目录: 无法访问\n"
            
            try:
                info += f"命令行: {' '.join(process.cmdline())}\n"
            except:
                info += f"命令行: 无法访问\n"
            
            try:
                connections = process.connections()
                info += f"\n网络连接数: {len(connections)}\n"
                info += "\n网络连接详情:\n"
                for conn in connections[:10]:  # 只显示前10个
                    laddr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A"
                    raddr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
                    info += f"  {conn.type.name} {laddr} -> {raddr} [{conn.status}]\n"
            except:
                pass
            
            text.insert(1.0, info)
            text.config(state=tk.DISABLED)
            
        except psutil.NoSuchProcess:
            messagebox.showerror("错误", "进程不存在")
        except Exception as e:
            messagebox.showerror("错误", f"获取进程信息失败: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PortManagerApp(root)
    root.mainloop()
