"""双相机共同视场仿真。运行此文件，拖动滑块观察俯视图。"""
import math
import tkinter as tk

HALF_FOV = 39.5  # 单台相机的水平视场为 79 度


def coverage(position, yaw, distance):
    """计算相机在指定前方距离处能拍到的横向区间，单位为米。"""
    left = position + distance * math.tan(math.radians(yaw - HALF_FOV))
    right = position + distance * math.tan(math.radians(yaw + HALF_FOV))
    return left, right


def main():
    window = tk.Tk()
    window.title("双相机共同视场实验")
    window.configure(padx=14, pady=10)
    tk.Label(window, text="两台相机能同时拍到中间的柱子吗？",
             font=("", 16, "bold")).pack()
    tk.Label(window, text="俯视图  ·  蓝色为左机，橙色为右机，红点为柱子中心").pack()
    canvas = tk.Canvas(window, width=680, height=305, bg="#f7fafb",
                       highlightthickness=0)
    canvas.pack()
    result = tk.StringVar()
    tk.Label(window, textvariable=result, font=("", 13, "bold")).pack(pady=5)

    def slider(label, low, high, step, initial):
        control = tk.Scale(window, label=label, from_=low, to=high,
                           resolution=step, orient="horizontal", length=550)
        control.set(initial)
        control.pack()
        return control

    angle = slider("每台相机向外转的角度（度）", 0, 45, 1, 9)
    spacing = slider("两台相机之间的距离（米）", 0.2, 2, 0.01, 0.62)
    depth = slider("柱子到相机基线的前方距离（米）", 0.5, 12, 0.1, 3)

    def draw(*_):
        distance = depth.get()
        half_base = spacing.get() / 2
        left = coverage(-half_base, -angle.get(), distance)
        right = coverage(half_base, angle.get(), distance)
        # 两区间交集：起点取较大者，终点取较小者。
        start = max(left[0], right[0])
        end = min(left[1], right[1])
        width = max(0, end - start)
        visible = start <= 0 <= end

        # 横纵方向采用同一比例，保证画出的张角正确。
        scale = min(247 / distance, 315 / max(abs(left[0]), abs(right[1])))
        def x(meters):
            return 340 + meters * scale

        canvas.delete("all")
        bottom = 270
        top = bottom - distance * scale
        for origin, interval, color, fill in [
            (-half_base, left, "#087895", "#d6eef4"),
            (half_base, right, "#ac6315", "#f8e3bf"),
        ]:
            canvas.create_polygon(x(origin), bottom, x(interval[0]), top,
                                  x(interval[1]), top, fill=fill, outline=color)
        if width > 0:
            # 两条内侧视场边界首次相交的深度。
            cross_depth = half_base / math.tan(math.radians(HALF_FOV - angle.get()))
            canvas.create_polygon(340, bottom - cross_depth * scale, x(start), top,
                                  x(end), top, fill="#85cba4", outline="#35734c")
        canvas.create_line(12, top, 668, top, dash=(3, 4), fill="#526270")
        canvas.create_oval(335, top-5, 345, top+5, fill="#c13538", outline="")
        for pos, name, anchor, color in [(-half_base, "左机", "ne", "#087895"),
                                         (half_base, "右机", "nw", "#ac6315")]:
            canvas.create_oval(x(pos)-3, bottom-3, x(pos)+3, bottom+3, fill=color)
            canvas.create_text(x(pos), bottom+8, text=name, anchor=anchor, fill=color)
        status = "两台都能拍到" if visible else "柱心在共同视场外"
        result.set(f"柱子所在距离处，共同宽度 {width:.2f} 米　｜　{status}")

    for control in (angle, spacing, depth):
        control.configure(command=draw)
    draw()
    window.mainloop()


if __name__ == "__main__":
    main()
