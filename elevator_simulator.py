"""Simple smart elevator simulation with a Tkinter graphical interface."""
import tkinter as tk
from tkinter import messagebox
from collections import deque

MIN_FLOOR = 0
MAX_FLOOR = 4


def next_floor(current_floor, destination):
    """Move exactly one floor toward the selected destination."""
    if destination > current_floor:
        return current_floor + 1
    if destination < current_floor:
        return current_floor - 1
    return current_floor


class ElevatorApp:
    def __init__(self, root):
        self.root = root
        root.title("محاكاة المصعد الذكي")
        root.geometry("760x590")
        root.minsize(650, 520)
        root.configure(bg="#f3f6fb")

        self.current_floor = 0
        self.requests = deque()
        self.destination = None
        self.is_moving = False
        self.door_open = False
        self.timer_id = None

        tk.Label(root, text="محاكاة المصعد الذكي", font=("Arial", 22, "bold"),
                 bg="#f3f6fb", fg="#183153").pack(pady=(18, 4))
        tk.Label(root, text="اختر الطابق لمحاكاة إرسال طلب للمصعد", font=("Arial", 11),
                 bg="#f3f6fb", fg="#53657d").pack(pady=(0, 12))

        body = tk.Frame(root, bg="#f3f6fb")
        body.pack(fill="both", expand=True, padx=22, pady=8)

        # Left side: elevator shaft and floors.
        shaft_frame = tk.Frame(body, bg="white", highlightthickness=1, highlightbackground="#d7dfeb")
        shaft_frame.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(shaft_frame, text="بئر المصعد", font=("Arial", 13, "bold"),
                 bg="white", fg="#183153").pack(pady=10)
        self.shaft = tk.Canvas(shaft_frame, width=300, height=360, bg="#f8fafc", highlightthickness=0)
        self.shaft.pack(padx=15, pady=(0, 12), expand=True)
        self.draw_shaft()

        # Right side: controls and live status.
        controls = tk.Frame(body, bg="white", width=245, highlightthickness=1, highlightbackground="#d7dfeb")
        controls.pack(side="right", fill="y")
        controls.pack_propagate(False)
        tk.Label(controls, text="لوحة الطوابق", font=("Arial", 14, "bold"),
                 bg="white", fg="#183153").pack(pady=(18, 10))
        for floor in range(MAX_FLOOR, MIN_FLOOR - 1, -1):
            tk.Button(controls, text=f"اطلب الطابق {floor}", command=lambda f=floor: self.request_floor(f),
                      font=("Arial", 11), bg="#eaf0f8", fg="#183153", relief="flat",
                      padx=12, pady=6).pack(fill="x", padx=22, pady=4)
        self.floor_label = tk.Label(controls, text="المصعد عند الطابق 0", font=("Arial", 12, "bold"),
                                    bg="white", fg="#2563eb", wraplength=210)
        self.floor_label.pack(pady=(18, 6))
        self.status_label = tk.Label(controls, text="الحالة: متوقف", font=("Arial", 11),
                                     bg="white", fg="#53657d", wraplength=210)
        self.status_label.pack(pady=5)
        self.queue_label = tk.Label(controls, text="الطلبات: لا يوجد", font=("Arial", 10),
                                    bg="white", fg="#53657d", wraplength=210)
        self.queue_label.pack(pady=8)
        tk.Button(controls, text="إلغاء جميع الطلبات", command=self.cancel_requests,
                  font=("Arial", 10), bg="#fee2e2", fg="#b91c1c", relief="flat",
                  padx=10, pady=7).pack(pady=(8, 12))

        tk.Label(root, text="الخوارزمية: معالجة الطلبات حسب ترتيب وصولها، والتحرك طابقاً واحداً في كل خطوة.",
                 font=("Arial", 10), bg="#f3f6fb", fg="#53657d").pack(pady=(3, 15))
        self.refresh_labels()

    def draw_shaft(self):
        self.shaft.delete("all")
        x_left, x_right = 95, 205
        top, bottom = 30, 330
        self.floor_y = {}
        spacing = (bottom - top) / MAX_FLOOR
        for floor in range(MAX_FLOOR + 1):
            y = bottom - floor * spacing
            self.floor_y[floor] = y
            self.shaft.create_line(35, y + 25, 265, y + 25, fill="#cbd5e1", width=2)
            self.shaft.create_text(55, y + 5, text=str(floor), font=("Arial", 12, "bold"), fill="#334155")
        y = self.floor_y[self.current_floor]
        self.shaft.create_rectangle(x_left, y - 13, x_right, y + 20, fill="#2563eb", outline="#1d4ed8", width=2)
        self.shaft.create_text((x_left + x_right) / 2, y + 3, text="مصعد", font=("Arial", 11, "bold"), fill="white")
        if self.door_open:
            self.shaft.create_text(150, 350, text="الباب مفتوح", font=("Arial", 10, "bold"), fill="#15803d")

    def request_floor(self, floor):
        if floor == self.current_floor and not self.is_moving:
            self.status_label.configure(text="الحالة: المصعد موجود في هذا الطابق")
            return
        if floor == self.destination or floor in self.requests:
            self.status_label.configure(text="الحالة: هذا الطلب مسجل مسبقاً")
            return
        self.requests.append(floor)
        self.status_label.configure(text="الحالة: تم تسجيل الطلب")
        if not self.is_moving:
            self.start_next_request()
        self.refresh_labels()

    def start_next_request(self):
        if not self.requests:
            self.destination = None
            self.is_moving = False
            self.door_open = False
            self.status_label.configure(text="الحالة: متوقف")
            self.refresh_labels()
            return
        self.destination = self.requests.popleft()
        if self.destination == self.current_floor:
            self.door_open = True
            self.status_label.configure(text=f"الحالة: الباب مفتوح في الطابق {self.current_floor}")
            self.draw_shaft()
            self.refresh_labels()
            self.timer_id = self.root.after(1200, self.finish_stop)
            return
        self.is_moving = True
        self.door_open = False
        self.status_label.configure(text=f"الحالة: يتحرك نحو الطابق {self.destination}")
        self.refresh_labels()
        self.timer_id = self.root.after(700, self.move_step)

    def move_step(self):
        if self.destination is None:
            return
        self.current_floor = next_floor(self.current_floor, self.destination)
        self.draw_shaft()
        self.refresh_labels()
        if self.current_floor == self.destination:
            self.is_moving = False
            self.door_open = True
            self.status_label.configure(text=f"الحالة: وصل للطابق {self.current_floor} والباب مفتوح")
            self.draw_shaft()
            self.timer_id = self.root.after(1400, self.finish_stop)
        else:
            self.timer_id = self.root.after(700, self.move_step)

    def finish_stop(self):
        self.timer_id = None
        self.door_open = False
        self.destination = None
        self.draw_shaft()
        self.start_next_request()

    def cancel_requests(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.requests.clear()
        self.destination = None
        self.is_moving = False
        self.door_open = False
        self.status_label.configure(text="الحالة: أُلغيت الطلبات")
        self.draw_shaft()
        self.refresh_labels()

    def refresh_labels(self):
        self.floor_label.configure(text=f"المصعد عند الطابق {self.current_floor}")
        queue = list(self.requests)
        queue_text = "، ".join(map(str, queue)) if queue else "لا يوجد"
        if self.destination is not None:
            queue_text = f"{self.destination}" + (f" ← {queue_text}" if queue else "")
        self.queue_label.configure(text=f"الطلبات: {queue_text}")


if __name__ == "__main__":
    app_root = tk.Tk()
    ElevatorApp(app_root)
    app_root.mainloop()
