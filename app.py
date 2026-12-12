import asyncio
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

APP_TITLE = "TikTok Top 3"
BG = "#11121a"
PANEL = "#1b1d29"
PURPLE = "#7655e8"
GOLD = "#ffd34e"
WHITE = "#f4f4f7"
MUTED = "#a6a8b8"

class TikTokTop3:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("440x520")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.events = queue.Queue()
        self.scores = {}
        self.locked = False
        self.frozen = False
        self.remaining = 60
        self.timer_running = False
        self.client = None
        self.client_thread = None
        self.connected = False
        self.overlay = None
        self.overlay_rows = []

        self._build_main()
        self.root.after(150, self._process_events)
        self.root.after(250, self._tick)

    def _build_main(self):
        tk.Label(self.root, text="TIKTOK TOP 3", bg=BG, fg=WHITE,
                 font=("Segoe UI", 22, "bold")).pack(pady=(22, 4))
        tk.Label(self.root, text="Classement des cadeaux en direct",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(pady=(0, 20))

        card = tk.Frame(self.root, bg=PANEL, padx=16, pady=16)
        card.pack(fill="x", padx=22)
        tk.Label(card, text="Pseudo du créateur (sans @)", bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.username = tk.Entry(card, font=("Segoe UI", 12), relief="flat",
                                 bg="#292c3b", fg=WHITE, insertbackground=WHITE)
        self.username.pack(fill="x", pady=(8, 12), ipady=8)
        self.username.insert(0, "")
        self.connect_btn = tk.Button(card, text="CONNECTER AU LIVE",
            command=self.connect_live, bg=PURPLE, fg="white",
            activebackground="#6242cf", relief="flat",
            font=("Segoe UI", 10, "bold"), cursor="hand2")
        self.connect_btn.pack(fill="x", ipady=8)
        self.status = tk.Label(card, text="● Déconnecté", bg=PANEL, fg="#ff7777",
                               font=("Segoe UI", 9))
        self.status.pack(anchor="w", pady=(10, 0))

        controls = tk.Frame(self.root, bg=BG)
        controls.pack(fill="x", padx=22, pady=18)
        tk.Label(controls, text="DURÉE (secondes)", bg=BG, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky="w")
        self.duration = tk.Spinbox(controls, from_=5, to=3600, width=8,
                                   font=("Segoe UI", 11), bg=PANEL, fg=WHITE,
                                   buttonbackground=PANEL, relief="flat")
        self.duration.delete(0, "end")
        self.duration.insert(0, "60")
        self.duration.grid(row=1, column=0, sticky="w", pady=6)

        self.timer_label = tk.Label(controls, text="01:00", bg=BG, fg=GOLD,
                                    font=("Segoe UI", 20, "bold"))
        self.timer_label.grid(row=1, column=1, padx=18)
        buttons = tk.Frame(self.root, bg=BG)
        buttons.pack(fill="x", padx=22)
        self._btn(buttons, "OUVRIR OVERLAY", self.open_overlay, PURPLE).pack(fill="x", pady=4)
        row = tk.Frame(buttons, bg=BG)
        row.pack(fill="x", pady=4)
        self._btn(row, "TIMER", self.start_timer, "#34384b").pack(side="left", expand=True, fill="x", padx=(0,4))
        self._btn(row, "FREEZE", self.toggle_freeze, "#34384b").pack(side="left", expand=True, fill="x", padx=4)
        self._btn(row, "LOCK", self.toggle_lock, "#34384b").pack(side="left", expand=True, fill="x", padx=(4,0))
        self._btn(buttons, "RESET CLASSEMENT", self.reset_scores, "#922f49").pack(fill="x", pady=4)

        tk.Label(self.root,
            text="Astuce : connecte le pseudo du compte qui diffuse le LIVE.",
            bg=BG, fg=MUTED, wraplength=390, justify="center",
            font=("Segoe UI", 9)).pack(side="bottom", pady=18)

    def _btn(self, parent, label, command, color):
        return tk.Button(parent, text=label, command=command, bg=color, fg="white",
                         activebackground=color, relief="flat", cursor="hand2",
                         font=("Segoe UI", 9, "bold"), padx=8, pady=10)

    def connect_live(self):
        username = self.username.get().strip().lstrip("@")
        if not username:
            messagebox.showwarning(APP_TITLE, "Entre le pseudo TikTok du créateur.")
            return
        if self.client_thread and self.client_thread.is_alive():
            messagebox.showinfo(APP_TITLE, "Une connexion est déjà en cours.")
            return
        self.connect_btn.config(state="disabled", text="CONNEXION…")
        self.status.config(text="● Connexion…", fg=GOLD)
        self.client_thread = threading.Thread(target=self._run_tiktok, args=(username,), daemon=True)
        self.client_thread.start()

    def _run_tiktok(self, username):
        try:
            from TikTokLive import TikTokLiveClient
            from TikTokLive.events import ConnectEvent, DisconnectEvent, GiftEvent

            client = TikTokLiveClient(unique_id=username)
            self.client = client

            @client.on(ConnectEvent)
            async def on_connect(event):
                self.events.put(("status", f"Connecté à @{username}", True))

            @client.on(DisconnectEvent)
            async def on_disconnect(event):
                self.events.put(("status", "LIVE déconnecté", False))

            @client.on(GiftEvent)
            async def on_gift(event):
                gift = getattr(event, "gift", None)
                user = getattr(event, "user", None)
                if gift is None or user is None:
                    return

                # Les séries de cadeaux sont comptées une seule fois à la fin.
                gift_type = getattr(gift, "type", None)
                streaking = getattr(event, "streaking", False)
                if gift_type == 1 and streaking:
                    return

                count = max(1, int(getattr(event, "repeat_count", 1) or 1))
                # Selon la version du protocole, le champ peut ne pas être fourni.
                unit_value = getattr(gift, "diamond_count", None)
                if unit_value is None:
                    unit_value = getattr(gift, "coin_count", None)
                if unit_value is None:
                    self.events.put(("notice", "Cadeau reçu, mais sa valeur en pièces n'est pas fournie par TikTok."))
                    return

                value = int(unit_value) * count
                nickname = getattr(user, "nickname", None) or getattr(user, "unique_id", "Utilisateur")
                unique_id = getattr(user, "unique_id", nickname)
                avatar = None
                avatar_obj = getattr(user, "avatar_thumb", None)
                if avatar_obj is not None:
                    urls = getattr(avatar_obj, "url_list", None)
                    if urls:
                        avatar = urls[0]
                self.events.put(("gift", str(unique_id), str(nickname), value, avatar))

            self.events.put(("notice", "Connexion au LIVE en cours…"))
            client.run(fetch_gift_info=True)
        except Exception as exc:
            self.events.put(("status", f"Erreur : {exc}", False))

    def _process_events(self):
        try:
            while True:
                item = self.events.get_nowait()
                kind = item[0]
                if kind == "status":
                    _, message, ok = item
                    self.status.config(text=("● " if ok else "● ") + message,
                                       fg="#73e0a1" if ok else "#ff7777")
                    self.connect_btn.config(state="normal", text="CONNECTER AU LIVE")
                    self.connected = ok
                elif kind == "gift":
                    _, uid, nickname, value, avatar = item
                    if not self.locked:
                        data = self.scores.setdefault(uid, {"name": nickname, "score": 0, "avatar": avatar})
                        data["name"] = nickname
                        data["score"] += value
                        if avatar:
                            data["avatar"] = avatar
                        self.refresh_overlay()
                elif kind == "notice":
                    self.status.config(text="● " + item[1], fg=GOLD)
        except queue.Empty:
            pass
        self.root.after(150, self._process_events)

    def ranked(self):
        return sorted(self.scores.values(), key=lambda x: x["score"], reverse=True)[:3]

    def open_overlay(self):
        if self.overlay and self.overlay.winfo_exists():
            self.overlay.deiconify()
            self.overlay.lift()
            return
        self.overlay = tk.Toplevel(self.root)
        self.overlay.title("TikTok Top 3 - Overlay")
        self.overlay.geometry("390x300+900+120")
        self.overlay.configure(bg="#10111a")
        self.overlay.attributes("-topmost", True)
        self.overlay.resizable(False, False)
        tk.Label(self.overlay, text="TOP 3 GIFTERS", bg="#10111a", fg="white",
                 font=("Segoe UI", 17, "bold")).pack(pady=(14, 8))
        self.overlay_rows = []
        for rank in range(3):
            frame = tk.Frame(self.overlay, bg="#202231", padx=10, pady=8)
            frame.pack(fill="x", padx=12, pady=5)
            medal = tk.Label(frame, text=str(rank+1), bg="#202231",
                             fg=["#ffd34e", "#c9d0dc", "#d99b66"][rank],
                             font=("Segoe UI", 15, "bold"), width=2)
            medal.pack(side="left")
            avatar = tk.Label(frame, text="?", bg="#41465b", fg="white",
                              font=("Segoe UI", 11, "bold"), width=3, height=2)
            avatar.pack(side="left", padx=8)
            name = tk.Label(frame, text="En attente…", bg="#202231", fg="white",
                            font=("Segoe UI", 11, "bold"), anchor="w")
            name.pack(side="left", fill="x", expand=True)
            score = tk.Label(frame, text="0", bg="#202231", fg=GOLD,
                             font=("Segoe UI", 12, "bold"))
            score.pack(side="right")
            self.overlay_rows.append((avatar, name, score))
        self.refresh_overlay()

    def refresh_overlay(self):
        if not self.overlay or not self.overlay.winfo_exists():
            return
        ranked = self.ranked()
        for i, row in enumerate(self.overlay_rows):
            avatar, name, score = row
            if i < len(ranked):
                person = ranked[i]
                name.config(text=person["name"][:20])
                score.config(text=f'{person["score"]:,}'.replace(",", " ") + " pièces*")
                avatar.config(text=person["name"][:1].upper())
            else:
                name.config(text="En attente…")
                score.config(text="0")
                avatar.config(text="?")

    def start_timer(self):
        try:
            self.remaining = max(1, int(self.duration.get()))
        except ValueError:
            self.remaining = 60
        self.frozen = False
        self.timer_running = True
        self._show_timer()

    def toggle_freeze(self):
        self.frozen = not self.frozen
        if self.frozen:
            self.timer_running = False
        else:
            self.timer_running = True

    def toggle_lock(self):
        self.locked = not self.locked
        self.status.config(text="● Classement verrouillé" if self.locked else "● Classement déverrouillé",
                           fg="#ffb36b" if self.locked else "#73e0a1")

    def reset_scores(self):
        self.scores.clear()
        self.refresh_overlay()

    def _tick(self):
        if self.timer_running and not self.frozen and self.remaining > 0:
            self.remaining -= 1
            self._show_timer()
            if self.remaining == 0:
                self.timer_running = False
        self.root.after(1000, self._tick)

    def _show_timer(self):
        self.timer_label.config(text=f"{self.remaining//60:02d}:{self.remaining%60:02d}")

if __name__ == "__main__":
    root = tk.Tk()
    app = TikTokTop3(root)
    root.mainloop()
