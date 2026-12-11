import json, os, threading
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.network.urlrequest import UrlRequest
from kivy.storage.jsonstore import JsonStore
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen

KV = """
<Canais>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        spacing: dp(8)
        Label:
            text: "VILA DE CANAIS"
            font_size: "20sp"
            size_hint_y: None
            height: dp(40)
        ScrollView:
            BoxLayout:
                id: lista
                orientation: "vertical"
                spacing: dp(8)
                size_hint_y: None
                height: self.minimum_height
        Button:
            text: "ATUALIZAR"
            size_hint_y: None
            height: dp(46)
            on_release: root.carregar()
        BoxLayout:
            size_hint_y: None
            height: dp(40)
            Button:
                text: "FILA"
                on_release: app.root.current = "fila"
            Button:
                text: "APROVACOES"
                on_release: app.root.current = "aprovacoes"
            Button:
                text: "CONFIG"
                on_release: app.root.current = "config"

<Fila>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(12)
        Label:
            id: topo
            text: ""
            size_hint_y: None
            height: dp(28)
            font_size: "11sp"
        Label:
            text: "FILA"
            font_size: "17sp"
            size_hint_y: None
            height: dp(30)
        ScrollView:
            Label:
                id: txt
                text: ""
                font_size: "11sp"
                halign: "left"
                valign: "top"
                size_hint_y: None
                text_size: self.width, None
                height: self.texture_size[1]
        Button:
            text: "ATUALIZAR"
            size_hint_y: None
            height: dp(46)
            on_release: root.puxar()
        Button:
            text: "VOLTAR"
            size_hint_y: None
            height: dp(40)
            on_release: app.root.current = "canais"

<Aprovacoes>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(10)
        Label:
            text: "APROVACOES"
            font_size: "17sp"
            size_hint_y: None
            height: dp(34)
        ScrollView:
            BoxLayout:
                id: lista
                orientation: "vertical"
                spacing: dp(6)
                size_hint_y: None
                height: self.minimum_height
        Button:
            text: "VOLTAR"
            size_hint_y: None
            height: dp(40)
            on_release: app.root.current = "canais"

<Config>:
    BoxLayout:
        orientation: "vertical"
        padding: dp(16)
        spacing: dp(10)
        Label:
            text: "BACKEND"
            font_size: "18sp"
            size_hint_y: None
            height: dp(36)
        TextInput:
            id: api
            hint_text: "http://127.0.0.1:8000"
            multiline: False
            size_hint_y: None
            height: dp(44)
        TextInput:
            id: key
            hint_text: "API key"
            password: True
            multiline: False
            size_hint_y: None
            height: dp(44)
        Button:
            text: "SALVAR"
            size_hint_y: None
            height: dp(46)
            on_release: root.salvar()
        Button:
            text: "ABRIR PAINEL"
            size_hint_y: None
            height: dp(46)
            on_release: app.root.current = "canais"
        Label:
            id: msg
            text: ""
            size_hint_y: None
            height: dp(60)
        Widget:
"""

class Base(Screen):
    @property
    def store(self):
        return JsonStore(os.path.join(App.get_running_app().user_data_dir, "cfg.json"))

    @property
    def api(self):
        return self.store.get("cfg")["api"] if self.store.exists("cfg") else ""

    @property
    def key(self):
        return self.store.get("cfg")["key"] if self.store.exists("cfg") else ""

    def call(self, path, ok=None, body=None, method="GET"):
        UrlRequest(f"{self.api}{path}",
                   req_body=json.dumps(body) if body else None,
                   req_headers={"X-Api-Key": self.key, "Content-Type": "application/json"},
                   method=method, timeout=25,
                   on_success=ok or (lambda *a: None),
                   on_error=lambda *a: None, on_failure=lambda *a: None)

class Canais(Base):
    def on_pre_enter(self, *a):
        self.carregar()

    def carregar(self):
        self.call("/channels", self._pinta)

    def _pinta(self, req, res):
        box = self.ids.lista
        box.clear_widgets()
        for ch in res:
            w = BoxLayout(orientation="vertical", size_hint_y=None, height=96, padding=8)
            w.add_widget(Label(text=ch["name"], bold=True))
            w.add_widget(Label(text=ch["niche"], font_size="11sp"))
            b = Button(text="PRODUZIR", size_hint_y=None, height=36)
            b.bind(on_release=lambda *_, c=ch["id"]: self.call(
                "/jobs", lambda *a: None, {"channel_id": c}, "POST"))
            w.add_widget(b)
            box.add_widget(w)

class Fila(Base):
    def on_pre_enter(self, *a):
        self.puxar()

    def puxar(self):
        self.call("/logs", self._ok)
        self.call("/ritmo", self._ritmo)

    def _ritmo(self, req, r):
        self.ids.topo.text = (f"pausa: {r['restante_min']} min" if r["restante_min"] > 0
                              else r["estado"])

    def _ok(self, req, res):
        self.ids.txt.text = "\n".join(f"[{l['job_id'][:5]}] {l['msg']}" for l in res[:80])

class Aprovacoes(Base):
    def on_pre_enter(self, *a):
        self.carregar()

    def carregar(self):
        self.call("/approvals", self._pinta)

    def _pinta(self, req, res):
        box = self.ids.lista
        box.clear_widgets()
        if not res:
            box.add_widget(Label(text="nada pendente.", size_hint_y=None, height=36))
        for a in res:
            w = BoxLayout(orientation="vertical", size_hint_y=None, height=110, padding=8)
            w.add_widget(Label(text=a["kind"].upper(), bold=True))
            linha = BoxLayout(size_hint_y=None, height=40, spacing=8)
            for txt, ok in (("APROVAR", True), ("REPROVAR", False)):
                b = Button(text=txt)
                b.bind(on_release=lambda *_, i=a["id"], o=ok: self.call(
                    f"/approvals/{i}/decision?approve={str(o).lower()}",
                    lambda *x: self.carregar(), method="POST"))
                linha.add_widget(b)
            w.add_widget(linha)
            box.add_widget(w)

class Config(Base):
    def on_pre_enter(self, *a):
        self.ids.api.text = self.api
        self.ids.key.text = self.key

    def salvar(self):
        self.store.put("cfg", api=self.ids.api.text.rstrip("/"), key=self.ids.key.text)
        self.ids.msg.text = "salvo."

class Root(ScreenManager):
    pass

class DarkFarm(App):
    def build(self):
        Builder.load_string(KV)
        sm = Root()
        for nome, cls in (("canais", Canais), ("fila", Fila),
                          ("aprovacoes", Aprovacoes), ("config", Config)):
            sm.add_widget(cls(name=nome))
        sm.current = "config"
        return sm

DarkFarm().run()
