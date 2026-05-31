from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from app import linked_list_api as api


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Односвязный список — GUI (Python + C++)")
        self.geometry("980x520")
        self.minsize(920, 480)

        self.backend_var = tk.StringVar(value=api.Backend.CPP_DYN.value)
        self.handle = api.create(api.Backend.CPP_DYN)

        self._build_ui()
        self._redraw()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill="both", expand=True)

        left = ttk.Frame(root)
        left.pack(side="left", fill="y")

        right = ttk.Frame(root)
        right.pack(side="right", fill="both", expand=True, padx=(12, 0))

        backend_box = ttk.LabelFrame(left, text="Реализация (backend)", padding=10)
        backend_box.pack(fill="x")

        ttk.Radiobutton(
            backend_box,
            text="Python (чистая реализация)",
            variable=self.backend_var,
            value=api.Backend.PYTHON.value,
            command=self._on_backend_changed,
        ).pack(anchor="w")
        ttk.Radiobutton(
            backend_box,
            text="C++ (dyn: узлы в динамической памяти)",
            variable=self.backend_var,
            value=api.Backend.CPP_DYN.value,
            command=self._on_backend_changed,
        ).pack(anchor="w", pady=(6, 0))
        ttk.Radiobutton(
            backend_box,
            text="C++ (STL: контейнер/адаптер)",
            variable=self.backend_var,
            value=api.Backend.CPP_STL.value,
            command=self._on_backend_changed,
        ).pack(anchor="w", pady=(6, 0))

        ops = ttk.LabelFrame(left, text="Операции", padding=10)
        ops.pack(fill="x", pady=(12, 0))

        self.value_entry = ttk.Entry(ops, width=18)
        self.value_entry.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        ttk.Label(ops, text="Значение").grid(row=0, column=0, sticky="w")

        self.index_entry = ttk.Entry(ops, width=18)
        self.index_entry.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(6, 0))
        ttk.Label(ops, text="Индекс").grid(row=1, column=0, sticky="w", pady=(6, 0))

        ops.columnconfigure(1, weight=1)

        btns = ttk.Frame(ops)
        btns.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        btns.columnconfigure(0, weight=1)
        btns.columnconfigure(1, weight=1)

        ttk.Button(btns, text="Добавить в начало", command=self._push_front).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        ttk.Button(btns, text="Добавить в конец", command=self._push_back).grid(
            row=0, column=1, sticky="ew"
        )
        ttk.Button(btns, text="Удалить первый", command=self._pop_front).grid(
            row=1, column=0, sticky="ew", padx=(0, 6), pady=(6, 0)
        )
        ttk.Button(btns, text="Удалить последний", command=self._pop_back).grid(
            row=1, column=1, sticky="ew", pady=(6, 0)
        )
        ttk.Button(btns, text="Вставить (индекс, значение)", command=self._insert_at).grid(
            row=2, column=0, sticky="ew", padx=(0, 6), pady=(6, 0)
        )
        ttk.Button(btns, text="Удалить по индексу", command=self._remove_at).grid(
            row=2, column=1, sticky="ew", pady=(6, 0)
        )
        ttk.Button(btns, text="Получить по индексу", command=self._get_at).grid(
            row=3, column=0, sticky="ew", padx=(0, 6), pady=(6, 0)
        )
        ttk.Button(btns, text="Найти первое вхождение", command=self._find_first).grid(
            row=3, column=1, sticky="ew", pady=(6, 0)
        )

        ttk.Separator(ops).grid(row=4, column=0, columnspan=2, sticky="ew", pady=10)

        ttk.Button(ops, text="Очистить список", command=self._clear).grid(
            row=5, column=0, columnspan=2, sticky="ew"
        )

        status = ttk.LabelFrame(left, text="Состояние", padding=10)
        status.pack(fill="x", pady=(12, 0))
        self.status_var = tk.StringVar(value="")
        ttk.Label(status, textvariable=self.status_var, justify="left").pack(anchor="w")

        viz = ttk.LabelFrame(right, text="Визуализация", padding=10)
        viz.pack(fill="both", expand=True)

        # Создаём canvas с scrollbar
        canvas_frame = ttk.Frame(viz)
        canvas_frame.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=1, highlightbackground="#ddd")
        scrollbar = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=scrollbar.set)

        scrollbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="top", fill="both", expand=True)

        # Создаём внутренний фрейм для рисования (для определения размера)
        self.canvas_frame = tk.Frame(self.canvas, bg="white")
        self.canvas.create_window((0, 0), window=self.canvas_frame, anchor="nw")
        
        # При изменении размера внутреннего фрейма обновляем скролл-область
        self.canvas_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

    def _on_frame_configure(self, event=None):
        """Обновление области прокрутки при изменении размера содержимого"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Центрирование содержимого по вертикали при изменении размера canvas"""
        # Получаем высоту canvas и внутреннего фрейма
        canvas_height = event.height
        frame_height = self.canvas_frame.winfo_reqheight()
        
        # Вычисляем отступ сверху для центрирования
        if frame_height < canvas_height:
            y_offset = (canvas_height - frame_height) // 2
        else:
            y_offset = 16
        
        # Обновляем позицию внутреннего фрейма
        self.canvas.coords("all", 0, y_offset)
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_backend_changed(self) -> None:
        v = self.backend_var.get()
        backend = api.Backend(v)
        self.handle = api.create(backend)
        label = {
            api.Backend.CPP_DYN: "C++ (dyn)",
            api.Backend.CPP_STL: "C++ (STL)",
            api.Backend.PYTHON: "Python",
        }[backend]
        self._set_status("Выбрана реализация: " + label)
        self._redraw()

    def _parse_int(self, entry: ttk.Entry, name: str) -> int:
        s = entry.get().strip()
        if s == "":
            raise ValueError(f"Поле '{name}' пустое")
        return int(s)

    def _set_status(self, msg: str) -> None:
        items = api.to_list(self.handle)
        # Показываем только размер
        self.status_var.set(f"{msg}\nРазмер: {len(items)}")

    def _safe(self, fn, success_msg: str) -> None:
        try:
            fn()
            self._set_status(success_msg)
            self._redraw()
        except api.ListError as e:
            messagebox.showerror("Ошибка операции", str(e))
        except ValueError as e:
            messagebox.showerror("Некорректный ввод", str(e))
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Неожиданная ошибка", str(e))

    def _push_front(self) -> None:
        def do():
            value = self._parse_int(self.value_entry, "Значение")
            api.push_front(self.handle, value)

        self._safe(do, "Выполнено: добавление в начало")

    def _push_back(self) -> None:
        def do():
            value = self._parse_int(self.value_entry, "Значение")
            api.push_back(self.handle, value)

        self._safe(do, "Выполнено: добавление в конец")

    def _pop_front(self) -> None:
        def do():
            api.pop_front(self.handle)

        self._safe(do, "Выполнено: удаление первого элемента")

    def _pop_back(self) -> None:
        def do():
            api.pop_back(self.handle)

        self._safe(do, "Выполнено: удаление последнего элемента")

    def _insert_at(self) -> None:
        def do():
            idx = self._parse_int(self.index_entry, "Индекс")
            value = self._parse_int(self.value_entry, "Значение")
            api.insert_at(self.handle, idx, value)

        self._safe(do, "Выполнено: вставка по индексу")

    def _remove_at(self) -> None:
        def do():
            idx = self._parse_int(self.index_entry, "Индекс")
            api.remove_at(self.handle, idx)

        self._safe(do, "Выполнено: удаление по индексу")

    def _get_at(self) -> None:
        def do():
            idx = self._parse_int(self.index_entry, "Индекс")
            v = api.get_at(self.handle, idx)
            messagebox.showinfo("Получить по индексу", f"Значение по индексу {idx}: {v}")

        self._safe(do, "Выполнено: получение по индексу")

    def _find_first(self) -> None:
        def do():
            value = self._parse_int(self.value_entry, "Значение")
            idx = api.find_first(self.handle, value)
            if idx is None:
                messagebox.showinfo("Поиск", f"Значение {value} не найдено")
            else:
                messagebox.showinfo("Поиск", f"Первое вхождение {value}: индекс = {idx}")

        self._safe(do, "Выполнено: поиск первого вхождения")

    def _clear(self) -> None:
        def do():
            api.clear(self.handle)

        self._safe(do, "Выполнено: очистка списка")

    def _redraw(self) -> None:
        # Очищаем внутренний фрейм
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        items = api.to_list(self.handle)
        
        if not items:
            # Если список пуст, показываем сообщение
            empty_label = ttk.Label(
                self.canvas_frame, 
                text="Список пуст", 
                font=("Segoe UI", 12, "italic"),
                foreground="#666"
            )
            empty_label.pack(pady=20)
            self._on_frame_configure()
            return

        node_w = 92
        node_h = 60  # Увеличил высоту для полного отображения индекса
        gap = 26
        
        # Создаём контейнер для горизонтального расположения
        container = ttk.Frame(self.canvas_frame)
        container.pack(pady=16, padx=16)
        
        for i, v in enumerate(items):
            # Создаём фрейм для узла
            node_frame = ttk.Frame(container)
            node_frame.pack(side="left")
            
            # Рисуем узел
            node_canvas = tk.Canvas(
                node_frame, 
                width=node_w, 
                height=node_h, 
                bg="white", 
                highlightthickness=0
            )
            node_canvas.pack()
            
            # Прямоугольник узла
            node_canvas.create_rectangle(
                0, 0, node_w, node_h,
                outline="#333",
                width=2,
                fill="#f8fbff",
            )
            
            # Значение узла
            node_canvas.create_text(
                node_w / 2, 
                node_h / 2 - 8, 
                text=str(v), 
                font=("Segoe UI", 14, "bold")
            )
            
            # Индекс узла
            node_canvas.create_text(
                node_w / 2,
                node_h / 2 + 16,
                text=f"индекс {i}",
                font=("Segoe UI", 9),
                fill="#666",
            )
            
            # Стрелка на следующий или NULL
            if i != len(items) - 1:
                arrow_frame = ttk.Frame(container)
                arrow_frame.pack(side="left")
                
                arrow_canvas = tk.Canvas(
                    arrow_frame, 
                    width=gap, 
                    height=node_h, 
                    bg="white", 
                    highlightthickness=0
                )
                arrow_canvas.pack()
                
                arrow_canvas.create_line(
                    0, node_h / 2, 
                    gap, node_h / 2, 
                    width=2, 
                    fill="#333", 
                    arrow="last"
                )
            else:
                null_frame = ttk.Frame(container)
                null_frame.pack(side="left")
                
                null_canvas = tk.Canvas(
                    null_frame, 
                    width=60, 
                    height=node_h, 
                    bg="white", 
                    highlightthickness=0
                )
                null_canvas.pack()
                
                null_canvas.create_text(
                    5, node_h / 2,
                    text="NULL",
                    anchor="w",
                    font=("Consolas", 11, "bold"),
                    fill="#b00020",
                )
        
        self._on_frame_configure()


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()