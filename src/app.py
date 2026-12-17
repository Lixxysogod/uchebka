"""Графический интерфейс локального менеджера паролей."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import uuid

from password_generator import GenerationOptions, PasswordGenerationError, generate_password
from vault_storage import VaultEntry, VaultError, VaultStorage


PROJECT_ROOT = Path(__file__).resolve().parents[1]
VAULT_PATH = PROJECT_ROOT / "data" / "password_vault.dat"


class PasswordManagerApp(tk.Tk):
    def __init__(self, master_password: str) -> None:
        super().__init__()
        self.title("Менеджер паролей")
        self.geometry("820x650")
        self.minsize(760, 580)
        self.storage = VaultStorage(VAULT_PATH, master_password)
        self.entries: list[VaultEntry] = []
        self.selected_id: str | None = None

        self.title_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Хранилище открыто")
        self._build_ui()
        self._refresh_list()

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill=tk.BOTH, expand=True)
        ttk.Label(root, text="Менеджер паролей", font=("Segoe UI", 20, "bold")).pack(anchor=tk.W)
        ttk.Label(root, text="Локальные записи, генерация и поиск паролей").pack(anchor=tk.W, pady=(2, 14))

        toolbar = ttk.Frame(root)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(toolbar, text="Поиск:").pack(side=tk.LEFT)
        ttk.Entry(toolbar, textvariable=self.search_var, width=35).pack(side=tk.LEFT, padx=8)
        ttk.Button(toolbar, text="Найти", command=self._refresh_list).pack(side=tk.LEFT)
        ttk.Button(toolbar, text="Новая запись", command=self._clear_form).pack(side=tk.RIGHT)

        body = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
        body.pack(fill=tk.BOTH, expand=True)
        left = ttk.LabelFrame(body, text="Записи", padding=8)
        right = ttk.LabelFrame(body, text="Данные записи", padding=12)
        body.add(left, weight=1)
        body.add(right, weight=2)

        self.entry_list = tk.Listbox(left, exportselection=False)
        self.entry_list.pack(fill=tk.BOTH, expand=True)
        self.entry_list.bind("<<ListboxSelect>>", self._select_entry)
        ttk.Button(left, text="Удалить запись", command=self._delete_entry).pack(fill=tk.X, pady=(8, 0))

        right.columnconfigure(1, weight=1)
        ttk.Label(right, text="Название:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(right, textvariable=self.title_var).grid(row=0, column=1, sticky=tk.EW, pady=5)
        ttk.Label(right, text="Логин:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(right, textvariable=self.username_var).grid(row=1, column=1, sticky=tk.EW, pady=5)
        ttk.Label(right, text="Пароль:").grid(row=2, column=0, sticky=tk.W, pady=5)
        password_frame = ttk.Frame(right)
        password_frame.grid(row=2, column=1, sticky=tk.EW, pady=5)
        password_frame.columnconfigure(0, weight=1)
        self.password_entry = ttk.Entry(password_frame, textvariable=self.password_var, show="*")
        self.password_entry.grid(row=0, column=0, sticky=tk.EW)
        ttk.Button(password_frame, text="Показать", command=self._toggle_password).grid(row=0, column=1, padx=(6, 0))
        ttk.Button(password_frame, text="Сгенерировать", command=self._generate).grid(row=0, column=2, padx=(6, 0))
        ttk.Button(password_frame, text="Копировать", command=self._copy_password).grid(row=0, column=3, padx=(6, 0))
        ttk.Label(right, text="Заметка:").grid(row=3, column=0, sticky=tk.NW, pady=5)
        self.note_text = tk.Text(right, height=8, width=40, wrap=tk.WORD)
        self.note_text.grid(row=3, column=1, sticky=tk.NSEW, pady=5)
        right.rowconfigure(3, weight=1)
        ttk.Button(right, text="Сохранить запись", command=self._save_entry).grid(row=4, column=1, sticky=tk.E, pady=(10, 0))
        ttk.Label(root, textvariable=self.status_var, foreground="#555555").pack(anchor=tk.W, pady=(10, 0))

    def _clear_form(self) -> None:
        self.selected_id = None
        self.title_var.set("")
        self.username_var.set("")
        self.password_var.set("")
        self.note_text.delete("1.0", tk.END)
        self.status_var.set("Готова новая запись")

    def _refresh_list(self) -> None:
        try:
            self.entries = self.storage.search(self.search_var.get())
        except VaultError as error:
            messagebox.showerror("Ошибка хранилища", str(error))
            return
        self.entry_list.delete(0, tk.END)
        for entry in self.entries:
            self.entry_list.insert(tk.END, entry.title)

    def _select_entry(self, _event: object) -> None:
        selection = self.entry_list.curselection()
        if not selection:
            return
        entry = self.entries[selection[0]]
        self.selected_id = entry.id
        self.title_var.set(entry.title)
        self.username_var.set(entry.username)
        self.password_var.set(entry.password)
        self.note_text.delete("1.0", tk.END)
        self.note_text.insert("1.0", entry.note)
        self.status_var.set(f"Выбрана запись: {entry.title}")

    def _save_entry(self) -> None:
        entry = VaultEntry(
            id=self.selected_id or str(uuid.uuid4()),
            title=self.title_var.get().strip(),
            username=self.username_var.get().strip(),
            password=self.password_var.get(),
            note=self.note_text.get("1.0", tk.END).strip(),
        )
        try:
            self.storage.upsert(entry)
        except VaultError as error:
            messagebox.showerror("Ошибка сохранения", str(error))
            return
        self.selected_id = entry.id
        self._refresh_list()
        self.status_var.set("Запись сохранена в зашифрованное хранилище")

    def _delete_entry(self) -> None:
        if not self.selected_id:
            messagebox.showwarning("Запись не выбрана", "Выберите запись в списке")
            return
        try:
            self.storage.delete(self.selected_id)
        except VaultError as error:
            messagebox.showerror("Ошибка удаления", str(error))
            return
        self._clear_form()
        self._refresh_list()
        self.status_var.set("Запись удалена")

    def _generate(self) -> None:
        try:
            self.password_var.set(generate_password(GenerationOptions()))
            self.status_var.set("Новый пароль сгенерирован")
        except PasswordGenerationError as error:
            messagebox.showerror("Ошибка генерации", str(error))

    def _toggle_password(self) -> None:
        self.password_entry.configure(show="" if self.password_entry.cget("show") else "*")

    def _copy_password(self) -> None:
        if not self.password_var.get():
            messagebox.showwarning("Нет пароля", "Сначала выберите запись или сгенерируйте пароль")
            return
        self.clipboard_clear()
        self.clipboard_append(self.password_var.get())
        self.status_var.set("Пароль скопирован в буфер обмена")


def main() -> None:
    root = tk.Tk()
    root.withdraw()
    master_password = simpledialog.askstring("Открытие хранилища", "Введите мастер-пароль:", show="*")
    root.destroy()
    if not master_password:
        return
    app = PasswordManagerApp(master_password)
    app.mainloop()


if __name__ == "__main__":
    main()
