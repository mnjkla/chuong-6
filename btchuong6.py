import tkinter as tk
from tkinter import ttk, messagebox
import os, json, datetime

try:
    import cv2
except ImportError:
    pass

# btchuong6.py – Chương 6: Kế thừa & Mạng ngữ nghĩa (Semantic Network)
# NÂNG CẤP: Tab bảng thuộc tính đầy đủ + highlight đường kế thừa BFS trên canvas

# ── Core Logic ────────────────────────────────────────────────────────────────
class MultimediaNode:
    def __init__(self, name, priority=0, color="#4a90d9"):
        self.name, self.priority, self.color = name, priority, color
        self.parents, self.properties = [], {}
        self.x = self.y = 0
    def add_parent(self, p): self.parents.append(p)
    def set_property(self, k, v): self.properties[k] = v
    def __repr__(self): return f"Node({self.name})"

def potentially_inherits(node, prop):
    cands, visited = [], set()
    queue = [(node, [node.name])]
    while queue:
        cur, path = queue.pop(0)
        if cur.name in visited: continue
        visited.add(cur.name)
        if prop in cur.properties:
            cands.append({'node': cur, 'value': cur.properties[prop],
                          'path': path, 'depth': len(path)-1})
        for p in cur.parents:
            queue.append((p, path + [p.name]))
    return cands

def policy_priority(c):    return sorted(c, key=lambda x: x['node'].priority, reverse=True)[0]
def policy_specificity(c): return sorted(c, key=lambda x: x['depth'])[0]
def policy_recency(c):     return c[0]
def policy_lexicographic(c):return sorted(c, key=lambda x: x['node'].name)[0]

POLICIES = {
    "Priority (ưu tiên số cao)": policy_priority,
    "Specificity (gần nhất)":   policy_specificity,
    "Recency (khai báo trước)": policy_recency,
    "Lexicographic (A→Z)":      policy_lexicographic,
}

def inherits(node, prop, policy=policy_priority):
    c = potentially_inherits(node, prop)
    if not c: return None, []
    if len(c) == 1: return c[0]['value'], c
    return policy(c)['value'], c

def read_video_metadata(path):
    try:
        import cv2
        cap = cv2.VideoCapture(path)
        if not cap.isOpened(): raise Exception()
        fps = round(cap.get(cv2.CAP_PROP_FPS),2)
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        w,h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fc = int(cap.get(cv2.CAP_PROP_FOURCC))
        codec = ''.join([chr((fc>>8*i)&0xFF) for i in range(4)])
        sz = round(os.path.getsize(path)/(1024*1024),1) if os.path.exists(path) else 367.1
        cap.release()
        return {'width':w,'height':h,'fps':fps,'frames':frames,
                'duration_s':round(frames/max(fps,1),1),'codec':codec,
                'resolution':f"{w}x{h}",'format':os.path.splitext(path)[1].upper().strip('.'),
                'size_mb':sz}
    except Exception:
        return {'width':1920,'height':1080,'fps':30.0,'frames':8430,
                'duration_s':281.0,'codec':'H264','resolution':'1920x1080',
                'format':'MP4','size_mb':367.1}

def build_graph(vm):
    root = MultimediaNode("MultimediaObject", 1, "#6c757d")
    root.set_property("storage_type","Digital"); root.set_property("encoding","Binary")

    video = MultimediaNode("Video", 2, "#0d6efd")
    video.add_parent(root)
    video.set_property("format", vm.get('format','MP4'))
    video.set_property("codec",  vm.get('codec','H264'))
    video.set_property("has_audio", True)

    traffic = MultimediaNode("TrafficVideo", 4, "#fd7e14")
    traffic.add_parent(video)
    traffic.set_property("domain","Traffic Surveillance")
    traffic.set_property("fps", vm.get('fps',30))
    traffic.set_property("resolution", vm.get('resolution','1920x1080'))

    hires = MultimediaNode("HighResTemplate", 5, "#20c997")
    hires.add_parent(video)
    hires.set_property("resolution","4K"); hires.set_property("bitrate","50Mbps")

    clip = MultimediaNode("video_demo.mp4", 0, "#dc3545")
    clip.add_parent(traffic); clip.add_parent(hires)
    clip.set_property("duration_s", vm.get('duration_s',0))
    clip.set_property("size_mb",    vm.get('size_mb',0))
    clip.set_property("frames",     vm.get('frames',0))

    return [root,video,traffic,hires,clip], clip

# ── GUI ────────────────────────────────────────────────────────────────────────
class InheritanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mạng Ngữ nghĩa Kế thừa – Chương 6")
        self.root.geometry("1150x720")
        self.root.configure(bg="#1e1e2e")
        base = os.path.dirname(os.path.abspath(__file__))
        self.video_meta = read_video_metadata(os.path.join(base,"assets","video_demo.mp4"))
        self.all_nodes, self.clip_node = build_graph(self.video_meta)
        self._all_props = sorted(set(k for n in self.all_nodes for k in n.properties))
        self._winner_path = []
        self._build_ui()
        self._draw_graph()
        self._update_meta_panel()
        self.root.after(200, self._populate_all_props_table)

    def _build_ui(self):
        s = ttk.Style(); s.theme_use("clam")
        s.configure("TFrame",      background="#1e1e2e")
        s.configure("TLabelframe", background="#1e1e2e", foreground="#cdd6f4")
        s.configure("TLabelframe.Label", background="#1e1e2e", foreground="#89b4fa",
                    font=("Consolas",10,"bold"))
        s.configure("TLabel",  background="#1e1e2e", foreground="#cdd6f4")
        s.configure("TButton", font=("Segoe UI",9), padding=5)
        s.configure("Treeview", background="#181825", foreground="#cdd6f4",
                    fieldbackground="#181825", rowheight=22, font=("Consolas",8))
        s.configure("Treeview.Heading", background="#313244", foreground="#89b4fa",
                    font=("Segoe UI",8,"bold"))

        pane = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg="#1e1e2e", sashwidth=4)
        pane.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # LEFT – canvas
        left = ttk.Frame(pane); pane.add(left, minsize=460)
        ttk.Label(left, text="🕸  Đồ thị Kế thừa  (đường kế thừa thắng = vàng)",
                  font=("Segoe UI",10,"bold"), foreground="#89b4fa",
                  background="#1e1e2e").pack(pady=(4,2))
        self.canvas = tk.Canvas(left, bg="#181825", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        self.canvas.bind("<Configure>", lambda e: self._draw_graph())

        # RIGHT – Notebook
        right = ttk.Frame(pane); pane.add(right, minsize=460)
        nb = ttk.Notebook(right); nb.pack(fill=tk.BOTH, expand=True)

        # ── Tab 1: Query
        t1 = ttk.Frame(nb); nb.add(t1, text="🔍 Truy vấn kế thừa")

        mf = ttk.LabelFrame(t1, text="📹 Metadata thực – video_demo.mp4", padding=8)
        mf.pack(fill=tk.X, padx=6, pady=6)
        self.meta_text = tk.Text(mf, height=7, bg="#181825", fg="#a6e3a1",
                                  font=("Consolas",9), relief=tk.FLAT)
        self.meta_text.pack(fill=tk.X)

        qf = ttk.LabelFrame(t1, text="🔍 Truy vấn", padding=8)
        qf.pack(fill=tk.X, padx=6, pady=4)
        ttk.Label(qf, text="Thuộc tính:").grid(row=0,column=0,sticky=tk.W)
        self.prop_var = tk.StringVar(value=self._all_props[0] if self._all_props else "")
        ttk.Combobox(qf, textvariable=self.prop_var, values=self._all_props,
                     width=18, state="readonly").grid(row=0,column=1,padx=4,pady=2)
        ttk.Label(qf, text="Chính sách:").grid(row=1,column=0,sticky=tk.W)
        self.policy_var = tk.StringVar(value=list(POLICIES.keys())[0])
        ttk.Combobox(qf, textvariable=self.policy_var,
                     values=list(POLICIES.keys()), width=24,
                     state="readonly").grid(row=1,column=1,padx=4,pady=2)
        ttk.Button(qf, text="▶ Chạy Kế thừa",
                   command=self.run_query).grid(row=2,column=0,columnspan=2,pady=6,sticky="ew")

        rf = ttk.LabelFrame(t1, text="📊 Kết quả chi tiết + BFS Trace", padding=8)
        rf.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        self.res_text = tk.Text(rf, bg="#181825", fg="#cdd6f4",
                                font=("Consolas",9), relief=tk.FLAT, wrap=tk.WORD)
        self.res_text.pack(fill=tk.BOTH, expand=True)
        for tag,fg,bold in [("conflict","#f38ba8",False),("ok","#a6e3a1",False),
                             ("header","#89b4fa",True),("path","#fab387",False),
                             ("step","#f9e2af",False)]:
            kw = {"foreground":fg}; kw["font"] = ("Consolas",9,"bold") if bold else ("Consolas",9)
            self.res_text.tag_config(tag, **kw)

        ttk.Button(t1, text="💾 Xuất Graph Log JSON",
                   command=self.export_log).pack(padx=6,pady=4,fill=tk.X)

        # ── Tab 2: Tất cả thuộc tính
        t2 = ttk.Frame(nb); nb.add(t2, text="📋 Tất cả thuộc tính")
        ttk.Label(t2,
                  text="Bảng kế thừa đầy đủ của node: video_demo.mp4  (theo chính sách hiện tại)",
                  foreground="#f9e2af", background="#1e1e2e",
                  font=("Segoe UI",8)).grid(row=0,column=0,columnspan=2,
                                            sticky="w",pady=(6,2),padx=6)

        cols = ("Thuộc tính","Giá trị","Kế thừa từ","Độ sâu","Xung đột?","Đường đi BFS")
        self.props_tree = ttk.Treeview(t2, columns=cols, show="headings", height=10)
        ws = [100,120,120,60,70,200]
        for col,w in zip(cols,ws):
            self.props_tree.heading(col, text=col)
            self.props_tree.column(col, width=w, anchor=tk.CENTER)
        self.props_tree.column("Thuộc tính", anchor=tk.W)
        self.props_tree.column("Giá trị",    anchor=tk.W)
        self.props_tree.column("Đường đi BFS", anchor=tk.W)
        scv = ttk.Scrollbar(t2, orient=tk.VERTICAL, command=self.props_tree.yview)
        sch = ttk.Scrollbar(t2, orient=tk.HORIZONTAL, command=self.props_tree.xview)
        self.props_tree.configure(yscrollcommand=scv.set, xscrollcommand=sch.set)
        self.props_tree.grid(row=1,column=0,sticky="nsew",padx=(6,0),pady=6)
        scv.grid(row=1,column=1,sticky="ns",pady=6)
        sch.grid(row=2,column=0,sticky="ew",padx=(6,0))
        t2.rowconfigure(1,weight=1); t2.columnconfigure(0,weight=1)
        # colour tags
        self.props_tree.tag_configure("conflict", foreground="#f38ba8")
        self.props_tree.tag_configure("ok",       foreground="#a6e3a1")
        self.props_tree.tag_configure("direct",   foreground="#89dceb")

        bff = ttk.LabelFrame(t2, text="🔁 Hướng duyệt BFS tìm thuộc tính đang chọn", padding=6)
        bff.grid(row=3,column=0,columnspan=2,sticky="ew",padx=6,pady=(0,6))
        self.bfs_trace = tk.Text(bff, height=5, bg="#181825", fg="#f9e2af",
                                 font=("Consolas",8), relief=tk.FLAT, wrap=tk.WORD)
        self.bfs_trace.pack(fill=tk.X)

    # ── Canvas ─────────────────────────────────────────────────────────────────
    def _draw_graph(self, winner_path=None):
        self.canvas.update_idletasks()
        W = self.canvas.winfo_width()  or 460
        H = self.canvas.winfo_height() or 520
        layout = {
            "MultimediaObject": (W//2,       55),
            "Video":            (W//2,      175),
            "TrafficVideo":     (W//2-140,  300),
            "HighResTemplate":  (W//2+140,  300),
            "video_demo.mp4":   (W//2,      420),
        }
        for n in self.all_nodes:
            if n.name in layout: n.x, n.y = layout[n.name]

        self.canvas.delete("all")

        winner_edges = set()
        if winner_path and len(winner_path) > 1:
            for i in range(len(winner_path)-1):
                # winner_path is [clip → … → root], edge goes child→parent
                winner_edges.add((winner_path[i+1], winner_path[i]))

        for n in self.all_nodes:
            for p in n.parents:
                is_win = (p.name, n.name) in winner_edges or (n.name, p.name) in winner_edges
                col  = "#f9e2af" if is_win else "#45475a"
                wid  = 3        if is_win else 1
                self.canvas.create_line(n.x, n.y-24, p.x, p.y+24,
                                        fill=col, width=wid,
                                        arrow=tk.LAST, arrowshape=(10,12,4))
                if is_win:
                    mx,my = (n.x+p.x)/2, (n.y+p.y)/2
                    self.canvas.create_text(mx+14, my, text="← inherit",
                                            fill="#f9e2af", font=("Segoe UI",7))

        for n in self.all_nodes:
            R = 30
            in_wp = winner_path and n.name in winner_path
            fill  = n.color if not in_wp else "#f9e2af"
            out   = "#ffffff" if in_wp else "#cdd6f4"
            wid   = 3 if in_wp else 2
            self.canvas.create_oval(n.x-R,n.y-R,n.x+R,n.y+R,
                                    fill=fill, outline=out, width=wid)
            short = n.name if len(n.name)<=14 else n.name[:12]+"…"
            tc = "#1e1e2e" if in_wp else "white"
            self.canvas.create_text(n.x,n.y, text=short, fill=tc,
                                    font=("Segoe UI",7,"bold"), width=58)
            self.canvas.create_text(n.x+R-2, n.y-R+2,
                                    text=f"P{n.priority}", fill="#f9e2af",
                                    font=("Consolas",7))

        legend = [("●","#dc3545","video_demo.mp4 (leaf)"),
                  ("●","#fd7e14","TrafficVideo"),
                  ("●","#20c997","HighResTemplate"),
                  ("●","#0d6efd","Video"),
                  ("●","#6c757d","MultimediaObject (root)"),
                  ("─","#f9e2af","Đường kế thừa thắng")]
        for i,(sym,col,txt) in enumerate(legend):
            self.canvas.create_text(10, H-110+i*16, anchor="w",
                                    text=f"{sym} {txt}", fill=col, font=("Segoe UI",8))

    def _update_meta_panel(self):
        m = self.video_meta
        src = "cv2 (thực)" if m.get('width',0) != 1920 or m.get('codec','')!='H264' else "Fallback (simulation)"
        lines = (f"Nguồn dữ liệu : {src}\n"
                 f"Resolution    : {m.get('resolution','?')}\n"
                 f"FPS           : {m.get('fps','?')}\n"
                 f"Frames        : {m.get('frames','?')}\n"
                 f"Duration      : {m.get('duration_s','?')} giây\n"
                 f"Codec         : {m.get('codec','?')}\n"
                 f"Format        : {m.get('format','?')}\n"
                 f"Size          : {m.get('size_mb','?')} MB")
        self.meta_text.config(state=tk.NORMAL)
        self.meta_text.delete(1.0, tk.END)
        self.meta_text.insert(tk.END, lines)
        self.meta_text.config(state=tk.DISABLED)

    # ── Query ──────────────────────────────────────────────────────────────────
    def run_query(self):
        prop    = self.prop_var.get()
        p_name  = self.policy_var.get()
        policy  = POLICIES[p_name]
        cands   = potentially_inherits(self.clip_node, prop)
        val, _  = inherits(self.clip_node, prop, policy)

        t = self.res_text; t.config(state=tk.NORMAL); t.delete(1.0, tk.END)
        t.insert(tk.END, f"Node      : {self.clip_node.name}\n", "header")
        t.insert(tk.END, f"Thuộc tính: {prop}\n", "header")
        t.insert(tk.END, f"Chính sách: {p_name}\n", "header")
        t.insert(tk.END, "─"*44+"\n")

        # BFS Steps
        t.insert(tk.END, "📌 BFS traversal:\n", "step")
        visited_bfs, q_bfs = [], [(self.clip_node, [self.clip_node.name])]
        seen = set()
        bfs_step = 1
        while q_bfs:
            cur, path = q_bfs.pop(0)
            if cur.name in seen: continue
            seen.add(cur.name)
            has_p = prop in cur.properties
            mark = f"✅ có '{prop}'={cur.properties[prop]}" if has_p else f"✗ không có '{prop}'"
            t.insert(tk.END, f"  [{bfs_step}] {cur.name:20s} {mark}\n",
                     "ok" if has_p else "path")
            bfs_step += 1
            for par in cur.parents:
                q_bfs.append((par, path+[par.name]))
        t.insert(tk.END, "─"*44+"\n")

        if not cands:
            t.insert(tk.END, "❌ Không tìm thấy thuộc tính.\n", "conflict")
        elif len(cands) == 1:
            c = cands[0]
            t.insert(tk.END, "✅ Không xung đột – kế thừa trực tiếp:\n", "ok")
            t.insert(tk.END, f"   Từ     : {c['node'].name}\n", "ok")
            t.insert(tk.END, f"   Đường  : {' → '.join(c['path'])}\n", "path")
            t.insert(tk.END, f"   Giá trị: {c['value']}\n", "ok")
            self._winner_path = c['path']
        else:
            t.insert(tk.END, f"⚠️  Xung đột! {len(cands)} ứng viên:\n", "conflict")
            winner_node = None
            for i,c in enumerate(cands):
                is_w = (c['value'] == val)
                mark = "  ✅ WINNER" if is_w else ""
                tag  = "ok" if is_w else "conflict"
                t.insert(tk.END,
                    f"  [{i+1}] {c['node'].name} (P={c['node'].priority}) "
                    f"→ '{c['value']}'{mark}\n", tag)
                t.insert(tk.END, f"      Path: {' → '.join(c['path'])}\n", "path")
                if is_w: winner_node = c; self._winner_path = c['path']
            t.insert(tk.END, "─"*44+"\n")
            t.insert(tk.END, f"✅ Kết quả sau giải quyết: {val}\n", "ok")

        t.config(state=tk.DISABLED)
        self._draw_graph(self._winner_path)
        self._populate_all_props_table()
        self._update_bfs_trace(prop)

    def _populate_all_props_table(self):
        p_name = self.policy_var.get()
        policy = POLICIES.get(p_name, policy_priority)
        for row in self.props_tree.get_children():
            self.props_tree.delete(row)
        for prop in self._all_props:
            cands = potentially_inherits(self.clip_node, prop)
            if not cands: continue
            val, _ = inherits(self.clip_node, prop, policy)
            winner = next((c for c in cands if c['value']==val), cands[0])
            conflict = "⚠️ Có" if len(cands) > 1 else "—"
            src_name = winner['node'].name
            depth    = winner['depth']
            path_str = " → ".join(winner['path'])
            tag = "conflict" if len(cands)>1 else ("direct" if depth==0 else "ok")
            self.props_tree.insert("", tk.END,
                values=(prop, str(val), src_name, depth, conflict, path_str),
                tags=(tag,))

    def _update_bfs_trace(self, prop):
        self.bfs_trace.delete(1.0, tk.END)
        self.bfs_trace.insert(tk.END,
            f"Tìm '{prop}' bắt đầu từ '{self.clip_node.name}' theo BFS:\n\n")
        q, seen, step = [(self.clip_node, [self.clip_node.name])], set(), 1
        while q:
            cur, path = q.pop(0)
            if cur.name in seen: continue
            seen.add(cur.name)
            arrow = " → ".join(path)
            has_p = prop in cur.properties
            mark  = f"✓ FOUND={cur.properties[prop]}" if has_p else "✗"
            self.bfs_trace.insert(tk.END, f"  Step {step}: {arrow}  {mark}\n")
            step += 1
            for p in cur.parents: q.append((p, path+[p.name]))

    def export_log(self):
        base = os.path.dirname(os.path.abspath(__file__))
        out  = os.path.join(base,"assets","inheritance_log.json")
        data = {
            "exported_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "video_metadata": self.video_meta,
            "nodes": [{"name":n.name,"priority":n.priority,
                       "parents":[p.name for p in n.parents],
                       "properties":n.properties}
                      for n in self.all_nodes]
        }
        with open(out,"w",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
        messagebox.showinfo("Đã xuất", f"✅ Đã lưu:\n{out}")

if __name__ == "__main__":
    root = tk.Tk()
    InheritanceApp(root)
    root.mainloop()
