import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import numpy as np
import cv2
import os
root = tk.Tk()
root.title("XỬ LÝ ẢNH - HOÀN CHỈNH 100% (BÀI 1 + 2 + 3)")
root.geometry("1400x800")
root.configure(bg="#f4f4f4")
orig_pil = None     
gray_np = None       
proc_pil = None     
tk_img = None
canvas = tk.Canvas(root, bg="#333333", highlightthickness=0)
canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=15, pady=15)
left = tk.Frame(root, width=400, bg="#f4f4f4")
left.pack(side=tk.LEFT, fill=tk.Y, padx=15, pady=15)
left.pack_propagate(False)
tk.Label(left, text="XỬ LÝ ẢNH CƠ BẢN", font=("Arial", 16, "bold"), bg="#f4f4f4").pack(pady=10)
lbl_file = tk.Label(left, text="Chưa chọn ảnh", fg="blue", bg="#f4f4f4", font=("Arial", 10))
lbl_file.pack(pady=5)
tk.Button(left, text="TẢI ẢNH LÊN", bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
          command=lambda: load_image()).pack(fill=tk.X, pady=6)
tk.Button(left, text="LƯU ẢNH KẾT QUẢ", bg="#2196F3", fg="white", font=("Arial", 10, "bold"),
          command=lambda: save_image()).pack(fill=tk.X, pady=6)
tk.Label(left, text="CHỨC NĂNG", font=("Arial", 12, "bold"), bg="#f4f4f4").pack(anchor="w", pady=(20,5))
funcs = [
    "1. Ảnh gốc",
    "2. Ảnh xám",
    "3. Ảnh nhị phân (có slider)",
    "4. Chỉ kênh Red",
    "5. Kênh Alpha",
    "6. Ảnh âm bản",
    "7. Biến đổi Logarit",
    "8. Logarit ngược",
    "9. Biến đổi Gamma",
    "10. Tính 4 chỉ số ảnh"
]
listbox = tk.Listbox(left, height=18, font=("Arial", 10), selectbackground="#0078d7")
for f in funcs:
    listbox.insert(tk.END, f)
listbox.pack(fill=tk.X, pady=5)
tk.Label(left, text="Ngưỡng nhị phân:", bg="#f4f4f4").pack(anchor="w")
thresh = tk.IntVar(value=127)
tk.Scale(left, from_=0, to=255, orient=tk.HORIZONTAL, variable=thresh,
         command=lambda x: apply(2)).pack(fill=tk.X, pady=2)
tk.Label(left, text="Gamma (0.1-5.0):", bg="#f4f4f4").pack(anchor="w")
gamma = tk.DoubleVar(value=1.0)
tk.Scale(left, from_=0.1, to=5.0, resolution=0.1, orient=tk.HORIZONTAL, variable=gamma,
         command=lambda x: apply(8)).pack(fill=tk.X, pady=2)
tk.Label(left, text="Hằng số c (Logarit):", bg="#f4f4f4").pack(anchor="w")
c_log = tk.DoubleVar(value=30.0)
tk.Scale(left, from_=1, to=100, orient=tk.HORIZONTAL, variable=c_log,
         command=lambda x: apply(6)).pack(fill=tk.X, pady=2)
def show(pil_img):
    global tk_img
    canvas.delete("all")
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 10: 
        canvas.after(100, lambda: show(pil_img))
        return
    img = pil_img.copy()
    img.thumbnail((w-30, h-30), Image.Resampling.LANCZOS)
    tk_img = ImageTk.PhotoImage(img)
    canvas.create_image(w//2, h//2, image=tk_img, anchor="center")
def show_text(text):
    canvas.delete("all")
    canvas.create_text(20, 20, text=text, anchor="nw", fill="white", font=("Consolas", 11))
def load_image():
    global orig_pil, gray_np, proc_pil
    path = filedialog.askopenfilename(filetypes=[("Hình ảnh","*.jpg *.jpeg *.png *.bmp")])
    if not path: return
    try:
        orig_pil = Image.open(path).convert("RGBA")
        gray = orig_pil.convert("L")
        gray_np = np.array(gray)
        lbl_file.config(text=os.path.basename(path))
        listbox.selection_clear(0, tk.END)
        listbox.selection_set(0)
        apply(0)
    except Exception as e:
        messagebox.showerror("Lỗi", str(e))
def save_image():
    global proc_pil
    if proc_pil is None:
        messagebox.showwarning("Lỗi","Chưa có ảnh để lưu!")
        return
    path = filedialog.asksaveasfilename(defaultextension=".png",
                filetypes=[("PNG","*.png"),("JPG","*.jpg"),("BMP","*.bmp")])
    if path:
        img = proc_pil.convert("RGB") if path.lower().endswith(('.jpg','.jpeg')) else proc_pil
        img.save(path)
        messagebox.showinfo("Thành công", "Đã lưu xong!")
def calc_metrics(mat):
    mean = np.mean(mat)
    contrast = np.std(mat)
    hist = cv2.calcHist([mat.astype(np.uint8)],[0],None,[256],[0,256])
    hist /= hist.sum()
    hist = hist[hist>0]
    entropy = -np.sum(hist * np.log2(hist))
    sharp = cv2.Laplacian(mat.astype(np.uint8), cv2.CV_64F).var()
    return mean, contrast, entropy, sharp
def apply(idx=None):
    global proc_pil
    if orig_pil is None and idx != 9: return
    if idx is None:
        sel = listbox.curselection()
        if not sel: return
        idx = sel[0]
    if idx == 0:   # Ảnh gốc
        proc_pil = orig_pil.copy()
    elif idx == 1: # Ảnh xám
        proc_pil = Image.fromarray(gray_np).convert("RGB")
    elif idx == 2: # Nhị phân
        _, bw = cv2.threshold(gray_np, thresh.get(), 255, cv2.THRESH_BINARY)
        proc_pil = Image.fromarray(bw).convert("RGB")
    elif idx == 3: # Chỉ Red
        r,_,_,a = orig_pil.split()
        proc_pil = Image.merge("RGBA", (r, Image.new("L",r.size,0), Image.new("L",r.size,0), a))
    elif idx == 4: # Alpha
        if orig_pil.mode == "RGBA":
            a = orig_pil.split()[-1]
            proc_pil = Image.merge("RGB", (a,a,a))
        else:
            messagebox.showinfo("Info","Ảnh không có kênh Alpha")
            proc_pil = orig_pil.copy()
    elif idx == 5: # Âm bản
        neg = 255 - gray_np
        proc_pil = Image.fromarray(neg).convert("RGB")
    elif idx == 6: # Logarit
        c = c_log.get()
        log = c * np.log1p(gray_np.astype(float))
        log = np.clip(log,0,255).astype(np.uint8)
        proc_pil = Image.fromarray(log).convert("RGB")
    elif idx == 7: # Logarit ngược
        c = c_log.get()
        inv = np.exp(gray_np.astype(float)/c) - 1
        inv = np.clip(inv,0,255).astype(np.uint8)
        proc_pil = Image.fromarray(inv).convert("RGB")
    elif idx == 8: # Gamma
        g = gamma.get()
        norm = gray_np.astype(float)/255
        corr = np.power(norm, g)*255
        corr = np.clip(corr,0,255).astype(np.uint8)
        proc_pil = Image.fromarray(corr).convert("RGB")
    elif idx == 9: # 4 chỉ số
        m,c,e,s = calc_metrics(gray_np)
        txt = f"4 CHỈ SỐ ẢNH\n\nĐộ sáng TB: {m:.2f}\nĐộ tương phản: {c:.2f}\nEntropy: {e:.4f}\nĐộ sắc nét: {s:.2f}"
        show_text(txt)
        return
    show(proc_pil)
listbox.bind("<<ListboxSelect>>", lambda e: apply())
root.mainloop()