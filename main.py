import json
import os
from datetime import datetime

from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window 
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label 
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import escape_markup

Window.clearcolor = (0, 0, 0, 1)
GREY = (0.1, 0.1, 0.1, 1)


def btn(text, **kw):
    return Button(text=text, background_normal="", background_color=GREY,
                  color=(0.85, 0.85, 0.85, 1), **kw)
                  
                  
class Journal(App):
    def build(self):
        self.file = os.path.join(self.user_data_dir, "journal.json")
        try:
            with open(self.file, encoding="utf-8") as f:
                self.items = json.load(f)
        except Exception:
            self.items = []
        self.tag = "Thought"
        root = BoxLayout(orientation="vertical", padding=12, spacing=10)
        self.inp = TextInput(hint_text="Write a thought or dream...", size_hint_y=0.3,
                             background_color=GREY, foreground_color=(1, 1, 1, 1),
                             hint_text_color=(0.4, 0.4, 0.4, 1), cursor_color=(1, 1, 1, 1),
                             padding=(14, 14))
        row = BoxLayout(size_hint_y=None, height=100, spacing=10)
        self.tagbtn = btn("Thought")
        self.tagbtn.bind(on_release=self.flip)
        save = btn("Save")
        save.bind(on_release=self.add)
        copy = btn("Copy all")
        copy.bind(on_release=self.copy)
        for w in (self.tagbtn, save, copy):
            row.add_widget(w)
        self.box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=14)
        self.box.bind(minimum_height=self.box.setter("height"))
        sv = ScrollView()
        sv.add_widget(self.box)
        for w in (self.inp, row, sv):
            root.add_widget(w)
        self.render()
        return root
        
    def on_pause(self):
        return True
        
    def flip(self, *_):
        self.tag = "Dream" if self.tag == "Thought" else "Thought"
        self.tagbtn.text = self.tag
        
    def add(self, *_):
        text = self.inp.text.strip()
        if not text:
            return 
        self.items.insert(0, {"t": text, "tag": self.tag,
                              "d": datetime.now().strftime("%d %b %Y  %H:%M")})
        self.inp.text = ""
        self.save()
        self.render()
        
    def copy(self, *_):
        Clipboard.copy("\n\n".join("%s - %s\n%s" % (e["tag"], e["d"], e["t"]) for e in self.items))
        
    def save(self):
        with open(self.file, "w", encoding="utf-8") as f:
            json.dump(self.items, f, ensure_ascii=False)
            
    def delete(self, btn_, i):
        if btn_.text == "x":
            btn_.text = "del?"
            return 
        self.items.pop(i)
        self.save()
        self.render()
        
    def render(self):
        self.box.clear_widgets()
        for i, e in enumerate(self.items):
            col = "9a7bff" if e["tag"] == "Dream" else "6fa8ff"
            lab = Label(text="[color=%s]%s[/color]  [color=666666]%s[/color]\n%s"
                        % (col, e["tag"], e["d"], escape_markup(e["t"])),
                        markup=True, halign="left", valign="top", size_hint_y=None,
                        color=(0.92, 0.92, 0.92, 1))
            lab.bind(width=lambda w, v: setattr(w, "text_size", (v, None)),
                     texture_size=lambda w, v: setattr(w, "height", v[1] + 10))
            x = btn("x", size_hint=(None, None), size=(90, 60), pos_hint={"top": 1})
            x.bind(on_release=lambda b, i=i: self.delete(b, i))
            row = BoxLayout(size_hint_y=None, spacing=8)
            lab.bind(height=row.setter("height"))
            row.add_widget(lab)
            row.add_widget(x)
            self.box.add_widget(row)
            
            
Journal().run()

    
    
